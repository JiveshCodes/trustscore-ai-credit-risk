from typing import List, Optional, Dict, Any
import logging
import csv
import io
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks, UploadFile, File, Response
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import Customer, LoanApplication, User
from app.schemas import schemas
from app.api.auth import get_current_user
from app.ml_model.predictor import predict_risk, simulate_risk, get_active_model_version
from app.ml_model.counterfactual import generate_counterfactual_recommendations

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/predictions", tags=["Credit Risk Prediction"])

@router.post("/evaluate", response_model=schemas.LoanApplicationResponse, status_code=status.HTTP_201_CREATED)
def evaluate_loan_risk(
    payload: schemas.LoanApplicationCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Evaluate credit risk score and generate SHAP explainability breakdown in the background."""
    # Find customer
    customer = db.query(Customer).filter(Customer.id == payload.customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found. Please register customer profile first."
        )
        
    # Save application initially as Pending
    app_record = LoanApplication(
        customer_id=payload.customer_id,
        loan_amount=payload.loan_amount,
        loan_duration_months=payload.loan_duration_months,
        loan_purpose=payload.loan_purpose,
        prediction="Pending",
        probability_low=0.0,
        probability_medium=0.0,
        probability_high=0.0,
        shap_explanation=None,
        additional_features=payload.additional_features,
        created_by_id=current_user.id
    )
    
    db.add(app_record)
    db.commit()
    db.refresh(app_record)
    
    # Define background prediction task
    def run_async_prediction(app_id: int):
        from app.db.session import SessionLocal
        db_session = SessionLocal()
        try:
            app = db_session.query(LoanApplication).filter(LoanApplication.id == app_id).first()
            if not app:
                return
            cust = db_session.query(Customer).filter(Customer.id == app.customer_id).first()
            if not cust:
                return
                
            cust_data = {
                "age": cust.age,
                "gender": cust.gender,
                "annual_income": cust.annual_income,
                "employment_type": cust.employment_type,
                "years_of_employment": cust.years_of_employment,
                "credit_score": cust.credit_score,
                "existing_loans": cust.existing_loans,
                "debt_to_income_ratio": cust.debt_to_income_ratio,
                "additional_features": cust.additional_features
            }
            
            ln_data = {
                "loan_amount": app.loan_amount,
                "loan_duration_months": app.loan_duration_months,
                "loan_purpose": app.loan_purpose,
                "additional_features": app.additional_features
            }
            
            res = predict_risk(cust_data, ln_data)
            
            # Serialize shap_explanation to plain Python dict (converts any numpy types to JSON-safe)
            import json as _json
            shap_exp = res.get("shap_explanation")
            if shap_exp is not None:
                try:
                    shap_exp = _json.loads(_json.dumps(shap_exp, default=str))
                except Exception:
                    shap_exp = None
            
            # Update application record
            app.prediction = res["prediction"]
            app.probability_low = float(res["probability_low"])
            app.probability_medium = float(res["probability_medium"])
            app.probability_high = float(res["probability_high"])
            app.shap_explanation = shap_exp
            
            db_session.commit()
            logger.info(f"Async evaluation complete for app {app_id}: {res['prediction']}")
        except Exception as e:
            logger.error(f"Async evaluation failed for app {app_id}: {e}")
            try:
                if 'app' in locals() and app:
                    app.prediction = "Failed"
                    db_session.commit()
            except Exception as inner_e:
                logger.error(f"Failed to update status to Failed: {inner_e}")
        finally:
            db_session.close()
            
    background_tasks.add_task(run_async_prediction, app_record.id)
    return app_record

@router.get("/history", response_model=List[schemas.LoanApplicationResponse])
def get_prediction_history(
    risk_category: Optional[str] = Query(None, description="Filter by risk classification: Low Risk, Medium Risk, High Risk"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve history of evaluated applications with optional risk classification filtering."""
    query = db.query(LoanApplication)
    
    if risk_category:
        query = query.filter(LoanApplication.prediction == risk_category)
        
    return query.order_by(LoanApplication.created_at.desc()).limit(limit).offset(offset).all()

@router.get("/{application_id}/status")
def get_prediction_status(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Lightweight polling endpoint to check if async evaluation has completed."""
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    if not application:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    return {
        "id": application.id,
        "status": "completed" if application.prediction != "Pending" else "pending",
        "prediction": application.prediction,
        "probability_low": application.probability_low,
        "probability_medium": application.probability_medium,
        "probability_high": application.probability_high,
        "updated_at": application.updated_at,
    }

@router.get("/{application_id}", response_model=schemas.LoanApplicationResponse)
def get_loan_application_details(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve individual prediction evaluation details and SHAP analysis by ID."""
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan application not found"
        )
    # Dynamically ensure counterfactual recommendations exist on the returned object
    res_dict = schemas.LoanApplicationResponse.model_validate(application).model_dump()
    if not res_dict.get("counterfactual_recommendations"):
        cust = application.customer
        if cust:
            feat = {
                "age": cust.age,
                "gender": cust.gender,
                "annual_income": cust.annual_income,
                "employment_type": cust.employment_type,
                "years_of_employment": cust.years_of_employment,
                "credit_score": cust.credit_score,
                "existing_loans": cust.existing_loans,
                "debt_to_income_ratio": cust.debt_to_income_ratio,
                "loan_amount": application.loan_amount,
                "loan_duration_months": application.loan_duration_months,
                "loan_purpose": application.loan_purpose
            }
            res_dict["counterfactual_recommendations"] = generate_counterfactual_recommendations(feat, simulate_risk)
    return res_dict

@router.post("/simulate", response_model=schemas.SimulationResponse)
def simulate_loan_scenario(
    payload: schemas.SimulationRequest,
    current_user: User = Depends(get_current_user)
):
    """Run real-time stateless risk simulation for slider adjustments with instant Counterfactuals & SHAP."""
    features = payload.model_dump()
    res = simulate_risk(features)
    return res

@router.get("/batch-sample-csv")
def download_sample_batch_csv(
    current_user: User = Depends(get_current_user)
):
    """Download a formatted sample CSV file for testing batch scoring upload."""
    sample_rows = [
        "applicant_id,name,age,gender,annual_income,employment_type,years_of_employment,credit_score,existing_loans,debt_to_income_ratio,loan_amount,loan_duration_months,loan_purpose",
        "APP-001,Alice Johnson,34,Female,85000,Full-time,6,740,1,0.25,25000,24,Debt Consolidation",
        "APP-002,Bob Smith,41,Male,48000,Self-employed,3,610,3,0.52,35000,36,Business",
        "APP-003,Clara Gomez,28,Female,92000,Full-time,4,780,0,0.18,15000,12,Home Improvement",
        "APP-004,David Chen,52,Male,62000,Full-time,12,670,2,0.38,20000,24,Auto",
        "APP-005,Eva Martinez,24,Female,38000,Part-time,1,580,2,0.60,18000,36,Other"
    ]
    content = "\r\n".join(sample_rows)
    return Response(
        content=content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=sample_batch_credit_applicants.csv"}
    )

@router.post("/batch-upload", response_model=schemas.BatchScoringSummary)
async def process_batch_scoring_upload(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """Upload a CSV of credit applicants and score all rows instantly."""
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed.")
    
    contents = await file.read()
    decoded = contents.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(decoded))
    
    rows = []
    low_cnt = 0
    med_cnt = 0
    high_cnt = 0
    
    for row in reader:
        app_id = row.get("applicant_id", "N/A")
        name = row.get("name", "Applicant")
        try:
            feat = {
                "age": int(row.get("age", 35)),
                "gender": row.get("gender", "Male"),
                "annual_income": float(row.get("annual_income", 50000)),
                "employment_type": row.get("employment_type", "Full-time"),
                "years_of_employment": int(row.get("years_of_employment", 5)),
                "credit_score": int(row.get("credit_score", 650)),
                "existing_loans": int(row.get("existing_loans", 1)),
                "debt_to_income_ratio": float(row.get("debt_to_income_ratio", 0.35)),
                "loan_amount": float(row.get("loan_amount", 20000)),
                "loan_duration_months": int(row.get("loan_duration_months", 24)),
                "loan_purpose": row.get("loan_purpose", "Debt Consolidation")
            }
            res = simulate_risk(feat)
            pred = res.get("prediction", "Medium Risk")
            if pred == "Low Risk":
                low_cnt += 1
            elif pred == "Medium Risk":
                med_cnt += 1
            else:
                high_cnt += 1
                
            top_driver = "Debt-to-Income Ratio"
            shap_exp = res.get("shap_explanation")
            if shap_exp and shap_exp.get("positive_factors"):
                top_driver = shap_exp["positive_factors"][0].get("display_name", top_driver)
                
            rows.append(schemas.BatchScorerRow(
                applicant_id=str(app_id),
                name=str(name),
                loan_amount=float(feat["loan_amount"]),
                prediction=str(pred),
                probability_low=float(res.get("probability_low", 0.0)),
                probability_medium=float(res.get("probability_medium", 0.0)),
                probability_high=float(res.get("probability_high", 0.0)),
                top_driver=str(top_driver)
            ))
        except Exception as e:
            logger.warning(f"Skipping malformed row in batch CSV: {row} ({e})")
            continue
            
    total = len(rows)
    app_rate = round((low_cnt / total) * 100, 1) if total > 0 else 0.0
    return schemas.BatchScoringSummary(
        total_processed=total,
        approval_count=low_cnt,
        approval_rate=app_rate,
        low_risk_count=low_cnt,
        medium_risk_count=med_cnt,
        high_risk_count=high_cnt,
        rows=rows
    )

@router.get("/audit-logs", response_model=List[schemas.AuditLogResponse])
def get_regulatory_audit_logs(
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve regulatory audit trail combining DB evaluations with model signatures."""
    apps = db.query(LoanApplication).order_by(LoanApplication.created_at.desc()).limit(limit).all()
    active_version = get_active_model_version()
    logs = []
    for app in apps:
        cust_name = app.customer.name if app.customer else f"Customer #{app.customer_id}"
        actor_email = app.created_by.email if app.created_by else "system@bank.com"
        actor_role = app.created_by.role if app.created_by else "Loan Officer"
        logs.append(schemas.AuditLogResponse(
            id=app.id,
            timestamp=app.created_at.isoformat(),
            actor_email=actor_email,
            actor_role=actor_role,
            action_type="CREDIT_EVALUATION",
            model_version=active_version,
            details={
                "customer_name": cust_name,
                "loan_amount": app.loan_amount,
                "prediction": app.prediction,
                "probability_low": app.probability_low,
                "probability_high": app.probability_high
            }
        ))
    return logs

