import os
import random
import logging
import pandas as pd
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

_current_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_current_dir)
DEFAULT_OUTPUT = os.path.join(_project_root, "ml", "credit_data.csv")

def generate_synthetic_data(num_records=5000, output_path=DEFAULT_OUTPUT):
    logger.info(f"Generating {num_records} synthetic credit records...")
    
    # Ensure target folder exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Lists for random choice
    first_names = ["John", "Emma", "Michael", "Sophia", "David", "Olivia", "James", "Ava", "William", "Isabella", 
                   "Robert", "Mia", "Joseph", "Charlotte", "Daniel", "Amelia", "Richard", "Harper", "Thomas", "Evelyn"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", 
                  "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin"]
    
    genders = ["Male", "Female", "Other"]
    employment_types = ["Full-time", "Part-time", "Self-employed", "Unemployed"]
    loan_purposes = ["Debt Consolidation", "Home Improvement", "Education", "Auto", "Business", "Other"]
    
    records = []
    
    np.random.seed(42)
    random.seed(42)
    
    for i in range(num_records):
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        age = int(np.clip(np.random.normal(40, 12), 18, 75))
        gender = random.choice(genders)
        
        # Employment
        emp_type = np.random.choice(employment_types, p=[0.70, 0.15, 0.10, 0.05])
        if emp_type == "Unemployed":
            years_employed = 0
            income = float(np.random.uniform(5000, 20000))
        else:
            max_years = max(0, age - 18)
            years_employed = int(np.clip(np.random.exponential(scale=6), 0, max_years))
            income = float(np.clip(np.random.lognormal(mean=10.8, sigma=0.5), 15000, 300000))
            
        # Credit Score (300 to 850)
        # Shift mean credit score based on employment and income
        base_credit = 580
        if emp_type == "Full-time":
            base_credit += 50
        if income > 100000:
            base_credit += 60
        elif income < 30000:
            base_credit -= 40
            
        credit_score = int(np.clip(np.random.normal(base_credit, 80), 300, 850))
        
        # Existing Loans
        existing_loans = int(np.random.poisson(lam=1.2))
        existing_loans = min(existing_loans, 5)
        
        # Debt-to-Income (DTI) Ratio (0.05 to 0.85)
        dti = float(np.clip(np.random.beta(a=2, b=5) + (existing_loans * 0.08), 0.05, 0.90))
        
        # Loan details
        loan_amount = float(np.clip(np.random.lognormal(mean=9.8, sigma=0.7) * (income / 50000), 5000, 500000))
        loan_duration = int(np.random.choice([12, 24, 36, 48, 60, 120, 180, 240, 360]))
        loan_purpose = random.choice(loan_purposes)
        
        # Calculate Risk Score (0 to 100) logically
        # Lower credit score increases risk
        risk_score = (850 - credit_score) * 0.12
        # Higher DTI increases risk
        risk_score += dti * 30
        # Existing loans increases risk
        risk_score += existing_loans * 4
        # Higher loan-to-income ratio increases risk
        loan_to_income = loan_amount / max(10000, income)
        risk_score += min(loan_to_income * 8, 25)
        # Unemployed or short employment increases risk
        if emp_type == "Unemployed":
            risk_score += 15
        elif years_employed < 2:
            risk_score += 6
        
        # Add random noise
        risk_score += np.random.normal(0, 5)
        risk_score = np.clip(risk_score, 0, 100)
        
        # Classify risk category
        if risk_score < 38:
            risk_category = "Low Risk"
        elif risk_score < 62:
            risk_category = "Medium Risk"
        else:
            risk_category = "High Risk"
            
        records.append({
            "name": name,
            "age": age,
            "gender": gender,
            "annual_income": round(income, 2),
            "employment_type": emp_type,
            "years_of_employment": years_employed,
            "credit_score": credit_score,
            "existing_loans": existing_loans,
            "debt_to_income_ratio": round(dti, 4),
            "loan_amount": round(loan_amount, 2),
            "loan_duration_months": loan_duration,
            "loan_purpose": loan_purpose,
            "risk_score": round(risk_score, 2),
            "risk_category": risk_category
        })
        
    df = pd.DataFrame(records)
    df.to_csv(output_path, index=False)
    logger.info(f"Synthetic dataset saved successfully to {output_path}")
    return df

if __name__ == "__main__":
    generate_synthetic_data()
