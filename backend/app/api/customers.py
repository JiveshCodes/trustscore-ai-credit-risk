from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import Customer, User
from app.schemas import schemas
from app.api.auth import get_current_user, check_admin

router = APIRouter(prefix="/customers", tags=["Customer Management"])

@router.get("/", response_model=List[schemas.CustomerResponse])
def list_customers(
    search: Optional[str] = Query(None, description="Search by customer name"),
    credit_score_min: Optional[int] = Query(None, ge=300, le=850),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve lists of customers with search and credit score filtering."""
    query = db.query(Customer)
    
    if search:
        query = query.filter(Customer.name.ilike(f"%{search}%"))
        
    if credit_score_min is not None:
        query = query.filter(Customer.credit_score >= credit_score_min)
        
    return query.order_by(Customer.created_at.desc()).all()

@router.post("/", response_model=schemas.CustomerResponse, status_code=status.HTTP_201_CREATED)
def create_customer(
    customer_in: schemas.CustomerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Register a new customer profile."""
    # Ensure customer with exact name/details is not duplicated if required,
    # but in a bank multiple customers might have same name. Let's create.
    new_customer = Customer(
        name=customer_in.name,
        age=customer_in.age,
        gender=customer_in.gender,
        annual_income=customer_in.annual_income,
        employment_type=customer_in.employment_type,
        years_of_employment=customer_in.years_of_employment,
        credit_score=customer_in.credit_score,
        existing_loans=customer_in.existing_loans,
        debt_to_income_ratio=customer_in.debt_to_income_ratio,
        additional_features=customer_in.additional_features
    )
    
    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)
    return new_customer

@router.get("/{customer_id}", response_model=schemas.CustomerResponse)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve detailed customer profile by ID."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    return customer

@router.put("/{customer_id}", response_model=schemas.CustomerResponse)
def update_customer(
    customer_id: int,
    customer_in: schemas.CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update customer profile information."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
        
    # Update fields dynamically
    update_data = customer_in.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(customer, field, val)
        
    db.commit()
    db.refresh(customer)
    return customer

@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    admin_user: User = Depends(check_admin)
):
    """Delete a customer profile. Restricted to Admin role only."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
        
    db.delete(customer)
    db.commit()
    return None
