import os
import sys
import pytest
from fastapi.testclient import TestClient

# Add project root and backend folder to system paths
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
from app.ml_model.predictor import predict_risk, simulate_risk, get_active_model_version
from app.ml_model.counterfactual import generate_counterfactual_recommendations

client = TestClient(app)

def test_counterfactual_recommendations():
    print("\n[TEST] Testing Counterfactual AI Recommendation Engine...")
    high_risk_features = {
        "age": 30,
        "gender": "Male",
        "annual_income": 45000.0,
        "employment_type": "Full-time",
        "years_of_employment": 3,
        "credit_score": 590,
        "existing_loans": 3,
        "debt_to_income_ratio": 0.55,
        "loan_amount": 35000.0,
        "loan_duration_months": 12,
        "loan_purpose": "Debt Consolidation"
    }
    recs = generate_counterfactual_recommendations(high_risk_features, simulate_risk)
    assert isinstance(recs, list)
    assert len(recs) > 0
    print(f"Generated {len(recs)} counterfactual recommendations successfully.")
    for rec in recs:
        print(" -> Actionable rec:", rec["title"], "-", rec["description"])

def test_simulate_endpoint():
    print("\n[TEST] Testing /api/v1/predictions/simulate endpoint...")
    payload = {
        "loan_amount": 25000.0,
        "loan_duration_months": 24,
        "loan_purpose": "Debt Consolidation",
        "age": 35,
        "annual_income": 80000.0,
        "credit_score": 720,
        "debt_to_income_ratio": 0.22,
        "existing_loans": 1,
        "employment_type": "Full-time",
        "years_of_employment": 6
    }
    response = client.post("/api/v1/predictions/simulate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "prediction" in data
    assert "probability_low" in data
    assert "shap_explanation" in data
    assert "counterfactual_recommendations" in data
    print("✓ Simulation endpoint returned:", data["prediction"])

def test_batch_sample_csv_download():
    print("\n[TEST] Testing /api/v1/predictions/batch-sample-csv download...")
    response = client.get("/api/v1/predictions/batch-sample-csv")
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/csv; charset=utf-8" or "text/csv" in response.headers["content-type"]
    lines = response.text.strip().split("\r\n") if "\r\n" in response.text else response.text.strip().split("\n")
    assert len(lines) >= 3
    print("✓ Sample CSV downloaded successfully with lines:", len(lines))

def test_batch_scoring_upload():
    print("\n[TEST] Testing /api/v1/predictions/batch-upload endpoint...")
    sample_csv = (
        "applicant_id,name,age,gender,annual_income,employment_type,years_of_employment,credit_score,existing_loans,debt_to_income_ratio,loan_amount,loan_duration_months,loan_purpose\n"
        "APP-101,Alice Test,35,Female,85000,Full-time,5,750,1,0.20,20000,24,Debt Consolidation\n"
        "APP-102,Bob Test,40,Male,40000,Self-employed,2,600,3,0.55,30000,36,Business\n"
    )
    files = {"file": ("test_applicants.csv", sample_csv, "text/csv")}
    response = client.post("/api/v1/predictions/batch-upload", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["total_processed"] == 2
    assert len(data["rows"]) == 2
    print(f"✓ Batch scored {data['total_processed']} applicants. Approval rate: {data['approval_rate']}%")

def test_audit_logs_endpoint():
    print("\n[TEST] Testing /api/v1/predictions/audit-logs endpoint...")
    response = client.get("/api/v1/predictions/audit-logs")
    assert response.status_code == 200
    logs = response.json()
    assert isinstance(logs, list)
    print("✓ Audit logs retrieved successfully. Count:", len(logs))

def test_extreme_lti_guard_edge_case():
    print("\n[TEST] Testing Extreme Loan-to-Income (LTI > 8.0) Edge Case Guard...")
    extreme_features = {
        "age": 28,
        "gender": "Male",
        "annual_income": 30000.0,
        "employment_type": "Full-time",
        "years_of_employment": 2,
        "credit_score": 700,
        "existing_loans": 0,
        "debt_to_income_ratio": 0.20,
        "loan_amount": 300000.0,  # LTI = 10.0 (> 8.0 trigger)
        "loan_duration_months": 36,
        "loan_purpose": "Home Improvement"
    }
    res = simulate_risk(extreme_features)
    assert res["prediction"] == "High Risk"
    assert res["probability_high"] >= 0.90
    print("✓ Extreme LTI guard correctly overridden prediction to High Risk.")

def test_missing_features_edge_case():
    print("\n[TEST] Testing Missing Features Graceful Handling...")
    sparse_features = {
        "credit_score": 750,
        "annual_income": 80000.0,
        "loan_amount": 15000.0
    }
    res = simulate_risk(sparse_features)
    assert res["prediction"] in ["Low Risk", "Medium Risk", "High Risk"]
    print("✓ Missing features gracefully defaulted and evaluated:", res["prediction"])

if __name__ == "__main__":
    test_counterfactual_recommendations()
    test_simulate_endpoint()
    test_batch_sample_csv_download()
    test_batch_scoring_upload()
    test_audit_logs_endpoint()
    test_extreme_lti_guard_edge_case()
    test_missing_features_edge_case()
    print("\n[SUCCESS] All enterprise AI tests & edge-case guards passed perfectly!")

