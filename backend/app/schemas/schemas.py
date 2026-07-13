from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict

# Token schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
    role: Optional[str] = None

# User schemas
class UserBase(BaseModel):
    email: EmailStr
    name: str

class UserCreate(UserBase):
    password: str
    role: str = Field(default="Loan Officer", description="Role: Admin or Loan Officer")

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(UserBase):
    id: int
    role: str
    is_active: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# Customer schemas
class CustomerBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    age: int = Field(..., ge=18, le=100)
    gender: str = Field(..., pattern="^(Male|Female|Other)$")
    annual_income: float = Field(..., ge=0)
    employment_type: str = Field(..., pattern="^(Full-time|Part-time|Self-employed|Unemployed)$")
    years_of_employment: int = Field(..., ge=0)
    credit_score: int = Field(..., ge=300, le=850)
    existing_loans: int = Field(default=0, ge=0)
    debt_to_income_ratio: float = Field(..., ge=0.0, le=1.0)
    additional_features: Optional[Dict[str, Any]] = Field(default=None, description="Dynamic metadata key-value store")

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    annual_income: Optional[float] = None
    employment_type: Optional[str] = None
    years_of_employment: Optional[int] = None
    credit_score: Optional[int] = None
    existing_loans: Optional[int] = None
    debt_to_income_ratio: Optional[float] = None
    additional_features: Optional[Dict[str, Any]] = None

class CustomerResponse(CustomerBase):
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# Loan Application schemas
class LoanApplicationBase(BaseModel):
    loan_amount: float = Field(..., ge=1000)
    loan_duration_months: int = Field(..., ge=6, le=360)
    loan_purpose: str = Field(..., pattern="^(Debt Consolidation|Home Improvement|Education|Auto|Business|Other)$")
    additional_features: Optional[Dict[str, Any]] = Field(default=None, description="Dynamic loan attributes")

class LoanApplicationCreate(LoanApplicationBase):
    customer_id: int

class SHAPFactor(BaseModel):
    feature: str
    display_name: str
    shap_value: float
    feature_value: Any

class SHAPExplanation(BaseModel):
    base_value: float
    prediction_value: float
    positive_factors: List[SHAPFactor]
    negative_factors: List[SHAPFactor]

class CounterfactualRecommendation(BaseModel):
    title: str
    description: str
    action_type: str
    target_feature: str
    current_value: float
    recommended_value: float
    new_prediction: str
    new_probability_low: float
    impact_score: float

class LoanApplicationResponse(LoanApplicationBase):
    id: int
    customer_id: int
    prediction: str
    probability_low: float
    probability_medium: float
    probability_high: float
    shap_explanation: Optional[SHAPExplanation] = None
    counterfactual_recommendations: Optional[List[Dict[str, Any]]] = None
    created_by_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # Nested customer summary
    customer: Optional[CustomerResponse] = None
    
    model_config = ConfigDict(from_attributes=True)

# Dashboard & Analytics schemas
class MetricCard(BaseModel):
    title: str
    value: float
    change: Optional[float] = None
    type: str = "number" # "number", "percentage", "currency"

class RiskDistribution(BaseModel):
    low_risk: int
    medium_risk: int
    high_risk: int

class MonthlyTrend(BaseModel):
    month: str
    total: int
    approved: int
    rejected: int

class ModelMetric(BaseModel):
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: float
    confusion_matrix: List[List[int]]

class ModelComparison(BaseModel):
    best_model: str
    metrics: Dict[str, ModelMetric]

class DashboardAnalytics(BaseModel):
    total_applications: int
    total_customers: int = 0
    approval_rate: float
    low_risk_count: int
    medium_risk_count: int
    high_risk_count: int
    monthly_trends: List[MonthlyTrend]
    global_importance: Dict[str, float]
    model_comparison: Optional[ModelComparison] = None

class SimulationRequest(BaseModel):
    customer_id: Optional[int] = None
    loan_amount: float
    loan_duration_months: int
    loan_purpose: str = "Debt Consolidation"
    age: Optional[int] = 35
    annual_income: Optional[float] = 60000.0
    credit_score: Optional[int] = 680
    debt_to_income_ratio: Optional[float] = 0.30
    existing_loans: Optional[int] = 1
    employment_type: Optional[str] = "Full-time"
    years_of_employment: Optional[int] = 5

class SimulationResponse(BaseModel):
    prediction: str
    probability_low: float
    probability_medium: float
    probability_high: float
    shap_explanation: Optional[SHAPExplanation] = None
    counterfactual_recommendations: Optional[List[Dict[str, Any]]] = None

class BatchScorerRow(BaseModel):
    applicant_id: str
    name: str
    loan_amount: float
    prediction: str
    probability_low: float
    probability_medium: float
    probability_high: float
    top_driver: str

class BatchScoringSummary(BaseModel):
    total_processed: int
    approval_count: int
    approval_rate: float
    low_risk_count: int
    medium_risk_count: int
    high_risk_count: int
    rows: List[BatchScorerRow]

class AuditLogResponse(BaseModel):
    id: int
    timestamp: str
    actor_email: str
    actor_role: str
    action_type: str
    model_version: str
    details: Dict[str, Any]

