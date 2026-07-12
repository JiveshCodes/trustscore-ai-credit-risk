from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.db.session import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="Loan Officer", nullable=False) # "Admin" or "Loan Officer"
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    applications = relationship("LoanApplication", back_populates="created_by")

class Customer(Base):
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    age = Column(Integer, nullable=False)
    gender = Column(String, nullable=False)
    annual_income = Column(Float, nullable=False)
    employment_type = Column(String, nullable=False)
    years_of_employment = Column(Integer, nullable=False)
    credit_score = Column(Integer, nullable=False, index=True)
    existing_loans = Column(Integer, default=0, nullable=False)
    debt_to_income_ratio = Column(Float, nullable=False)
    additional_features = Column(JSON, nullable=True) # Dynamic key-value store for extensible schema variables
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    applications = relationship("LoanApplication", back_populates="customer", cascade="all, delete-orphan")

class LoanApplication(Base):
    __tablename__ = "loan_applications"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    loan_amount = Column(Float, nullable=False)
    loan_duration_months = Column(Integer, nullable=False)
    loan_purpose = Column(String, nullable=False)
    
    # Prediction metrics
    prediction = Column(String, nullable=False) # "Low Risk", "Medium Risk", "High Risk"
    probability_low = Column(Float, nullable=False)
    probability_medium = Column(Float, nullable=False)
    probability_high = Column(Float, nullable=False)
    
    # Explanations (JSON storing top positive/negative features, base value, and raw SHAP values)
    shap_explanation = Column(JSON, nullable=True)
    additional_features = Column(JSON, nullable=True) # Dynamic key-value store for evaluation properties
    
    # Metadata
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=True)
    
    # Relationships
    customer = relationship("Customer", back_populates="applications")
    created_by = relationship("User", back_populates="applications")
