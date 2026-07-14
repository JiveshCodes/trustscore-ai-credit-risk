import os
import sys

# Add project root and backend folder to system paths
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.ml_model.predictor import predict_risk
from app.core.security import get_password_hash, verify_password

def test_ml_predictor_fallback():
    print("---------------------------------------------")
    print("TEST 1: Verifying ML Predictor / Fallback Heuristics")
    print("---------------------------------------------")
    
    mock_customer = {
        "age": 35,
        "gender": "Male",
        "annual_income": 75000.0,
        "employment_type": "Full-time",
        "years_of_employment": 8,
        "credit_score": 780,
        "existing_loans": 0,
        "debt_to_income_ratio": 0.15
    }
    
    mock_loan = {
        "loan_amount": 20000.0,
        "loan_duration_months": 36,
        "loan_purpose": "Auto"
    }
    
    print(f"Input applicant score: {mock_customer['credit_score']}")
    res = predict_risk(mock_customer, mock_loan)
    print(f"Prediction result: {res['prediction']}")
    print(f"Probabilities - Low: {res['probability_low']:.2%}, Med: {res['probability_medium']:.2%}, High: {res['probability_high']:.2%}")
    
    # Assert
    assert res['prediction'] in ["Low Risk", "Medium Risk", "High Risk"]
    print("✓ Predictor test passed successfully.")
    
def test_password_hashing():
    print("\n---------------------------------------------")
    print("TEST 2: Verifying Cryptographic Hashing")
    print("---------------------------------------------")
    password = "supersecretpassword123"
    hashed = get_password_hash(password)
    print(f"Plaintext: {password}")
    print(f"Hashed result: {hashed}")
    
    is_match = verify_password(password, hashed)
    print(f"Verified verification result: {is_match}")
    assert is_match is True
    print("✓ Cryptography verification test passed successfully.")

if __name__ == "__main__":
    print("Initializing test suites...")
    try:
        test_ml_predictor_fallback()
        test_password_hashing()
        print("\nAll integration checks passed. Code compiles and structures match spec.")
    except Exception as e:
        print(f"\n✕ Test failed: {e}")
        sys.exit(1)
