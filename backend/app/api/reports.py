from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import LoanApplication, Customer, User
from app.api.auth import get_current_user
from app.utils.pdf import generate_credit_report_pdf

router = APIRouter(prefix="/reports", tags=["Reports & Exports"])

@router.get("/{application_id}/pdf")
def download_loan_report_pdf(
    application_id: int,
    lender_name: str = Query("TrustScore AI Bank", description="Lending institution name"),
    lender_type: str = Query("Retail Bank", description="Lending institution classification"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Compile and download a professional PDF evaluation report for a given loan application."""
    # Find application
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan application not found"
        )
        
    # Find customer
    customer = db.query(Customer).filter(Customer.id == application.customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Associated customer not found"
        )
        
    # Generate PDF
    pdf_buffer = generate_credit_report_pdf(
        application, 
        customer, 
        current_user.name, 
        lender_name=lender_name, 
        lender_type=lender_type
    )
    
    # Return as stream
    filename = f"credit_report_app_{application_id}.pdf"
    headers = {
        'Content-Disposition': f'attachment; filename="{filename}"'
    }
    
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers=headers
    )
