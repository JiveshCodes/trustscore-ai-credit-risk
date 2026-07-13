import os
import json
import logging
import joblib
import pandas as pd
import numpy as np
import shap
from app.core.config import settings
from app.ml_model.counterfactual import generate_counterfactual_recommendations

logger = logging.getLogger(__name__)

# Cache models inside the module
_model = None
_preprocessor = None
_explainer = None
_feature_names = None
_schema = None

def load_schema():
    """Dynamically load central schema configuration."""
    current = os.path.dirname(os.path.abspath(__file__))
    for _ in range(5):
        candidate = os.path.join(current, "ml", "schema.json")
        if os.path.exists(candidate):
            try:
                with open(candidate, "r") as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error reading schema in predictor: {e}")
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
    return None

# Nice display names for SHAP factors in the UI
FEATURE_DISPLAY_NAMES = {
    "age": "Age",
    "annual_income": "Annual Income",
    "years_of_employment": "Years of Employment",
    "credit_score": "Credit Score",
    "existing_loans": "Existing Loans",
    "debt_to_income_ratio": "Debt-to-Income Ratio",
    "loan_amount": "Loan Amount",
    "loan_duration_months": "Loan Duration",
    "gender_Male": "Gender: Male",
    "gender_Female": "Gender: Female",
    "gender_Other": "Gender: Other",
    "employment_type_Full-time": "Employment: Full-time",
    "employment_type_Part-time": "Employment: Part-time",
    "employment_type_Self-employed": "Employment: Self-employed",
    "employment_type_Unemployed": "Employment: Unemployed",
    "loan_purpose_Debt Consolidation": "Purpose: Debt Consolidation",
    "loan_purpose_Home Improvement": "Purpose: Home Improvement",
    "loan_purpose_Education": "Purpose: Education",
    "loan_purpose_Auto": "Purpose: Auto",
    "loan_purpose_Business": "Purpose: Business",
    "loan_purpose_Other": "Purpose: Other",
}

def _clean_val(val):
    """Recursively convert numpy integers, floats, arrays, and non-serializable objects to pure Python primitives."""
    if val is None:
        return None
    if hasattr(val, "item"):
        return val.item()
    if isinstance(val, (np.integer, np.floating)):
        return float(val) if isinstance(val, np.floating) else int(val)
    if isinstance(val, (list, tuple, set)):
        return [_clean_val(x) for x in val]
    if isinstance(val, dict):
        return {str(k): _clean_val(v) for k, v in val.items()}
    return val

def check_extreme_risk_guard(features_dict: dict) -> dict:
    """Overriding prediction to High Risk if the loan size is mathematically impossible to repay."""
    income = max(1.0, float(features_dict.get("annual_income", 1.0)))
    loan_amt = float(features_dict.get("loan_amount", 0.0))
    lti = loan_amt / income
    
    if lti > 8.0:
        logger.warning(f"Extreme risk guard triggered: Loan-to-Income (LTI) ratio is {lti:.2f} (> 8.0). Overriding to High Risk.")
        return _clean_val({
            "prediction": "High Risk",
            "probability_low": 0.0,
            "probability_medium": 0.02,
            "probability_high": 0.98,
            "shap_explanation": {
                "base_value": 0.33,
                "prediction_value": 0.98,
                "positive_factors": [
                    {
                        "feature": "loan_amount",
                        "display_name": "Loan Amount (Extremely High)",
                        "shap_value": 0.65,
                        "feature_value": loan_amt
                    },
                    {
                        "feature": "annual_income",
                        "display_name": "Annual Income (Insufficient)",
                        "shap_value": 0.25,
                        "feature_value": income
                    }
                ],
                "negative_factors": []
            }
        })
    return None

def load_ml_resources():
    """Load model, preprocessor, and explainer from disk."""
    global _model, _preprocessor, _explainer, _feature_names, _schema
    
    _schema = load_schema()
    
    # Check paths
    model_path = settings.MODEL_PATH
    preprocessor_path = settings.SCALER_PATH
    base_dir = os.path.dirname(model_path)
    
    # MLOps active version lookup
    active_config_path = os.path.join(base_dir, "active_model.json")
    active_version = None
    if os.path.exists(active_config_path):
        try:
            with open(active_config_path, "r") as f:
                active_cfg = json.load(f)
                active_version = active_cfg.get("active_version")
                logger.info(f"Registry catalog: active model pointer set to '{active_version}'")
        except Exception as e:
            logger.error(f"Error reading active_model catalog: {e}")
            
    if active_version:
        version_dir = os.path.join(base_dir, active_version)
        model_path = os.path.join(version_dir, "best_model.joblib")
        prep_path = os.path.join(version_dir, "preprocessor.joblib")
        feat_path = os.path.join(version_dir, "feature_names.joblib")
        explainer_path = os.path.join(version_dir, "shap_explainer.joblib")
    else:
        prep_path = os.path.join(base_dir, "preprocessor.joblib")
        feat_path = os.path.join(base_dir, "feature_names.joblib")
        explainer_path = settings.EXPLAINER_PATH
    
    try:
        if os.path.exists(model_path) and os.path.exists(prep_path):
            logger.info(f"Loading ML resources from: {os.path.dirname(model_path)}")
            _model = joblib.load(model_path)
            _preprocessor = joblib.load(prep_path)
            if os.path.exists(feat_path):
                _feature_names = joblib.load(feat_path)
            else:
                _feature_names = None
                
            if os.path.exists(explainer_path):
                _explainer = joblib.load(explainer_path)
            else:
                _explainer = None
            logger.info("ML Resources loaded successfully.")
        else:
            logger.warning("ML model files not found. Using Rule-Based Fallback Predictor.")
            _model = None
            _preprocessor = None
            _explainer = None
            _feature_names = None
    except Exception as e:
        logger.error(f"Error loading ML resources: {e}. Falling back to Rule-Based Mode.")
        _model = None
        _preprocessor = None
        _explainer = None
        _feature_names = None

# Initialize resources
load_ml_resources()

def get_fallback_prediction(features_dict: dict) -> dict:
    """Predict risk using a realistic heuristic model when ML model isn't trained yet."""
    # Run extreme risk guards first
    override = check_extreme_risk_guard(features_dict)
    if override is not None:
        return override

    credit = features_dict.get("credit_score", 600)
    dti = features_dict.get("debt_to_income_ratio", 0.4)
    income = features_dict.get("annual_income", 50000)
    loan_amt = features_dict.get("loan_amount", 20000)
    existing = features_dict.get("existing_loans", 1)
    emp_type = features_dict.get("employment_type", "Full-time")
    years_employed = features_dict.get("years_of_employment", 5)
    
    # Calculate deterministic risk score (0 to 100)
    risk_score = (850 - credit) * 0.12
    risk_score += dti * 30
    risk_score += existing * 4
    loan_to_income = loan_amt / max(10000, income)
    risk_score += min(loan_to_income * 8, 25)
    
    if emp_type == "Unemployed":
        risk_score += 15
    elif years_employed < 2:
        risk_score += 6
        
    risk_score = np.clip(risk_score, 0, 100)
    
    # Map to classes
    # 0 = Low Risk, 1 = Medium Risk, 2 = High Risk
    if risk_score < 38:
        pred_idx = 0
        prediction = "Low Risk"
        probs = [0.80 - (risk_score * 0.005), 0.15 + (risk_score * 0.003), 0.05 + (risk_score * 0.002)]
    elif risk_score < 62:
        pred_idx = 1
        prediction = "Medium Risk"
        probs = [0.15, 0.70, 0.15]
    else:
        pred_idx = 2
        prediction = "High Risk"
        # Scale probabilities based on risk severity
        high_prob = min(0.95, 0.60 + (risk_score - 62) * 0.008)
        probs = [0.05, 1.0 - high_prob - 0.05, high_prob]
        
    # Standardize probabilities to sum to 1
    probs = [max(0, p) for p in probs]
    total_p = sum(probs)
    probs = [p / total_p for p in probs]
    
    # Generate mock SHAP factors based on feature contributions
    base_val = 0.33
    factors = []
    
    # Credit Score contribution
    cred_contrib = (650 - credit) * 0.0015
    factors.append({"feature": "credit_score", "display_name": "Credit Score", "shap_value": cred_contrib, "feature_value": credit})
    
    # DTI contribution
    dti_contrib = (dti - 0.35) * 0.5
    factors.append({"feature": "debt_to_income_ratio", "display_name": "Debt-to-Income Ratio", "shap_value": dti_contrib, "feature_value": dti})
    
    # Income contribution
    inc_contrib = (60000 - income) * 0.000002
    factors.append({"feature": "annual_income", "display_name": "Annual Income", "shap_value": inc_contrib, "feature_value": income})
    
    # Loan amount
    loan_contrib = (loan_amt - 30000) * 0.000001
    factors.append({"feature": "loan_amount", "display_name": "Loan Amount", "shap_value": loan_contrib, "feature_value": loan_amt})
    
    # Employment
    emp_contrib = 0.15 if emp_type == "Unemployed" else (-0.05 if emp_type == "Full-time" else 0.0)
    factors.append({"feature": "employment_type", "display_name": f"Employment: {emp_type}", "shap_value": emp_contrib, "feature_value": emp_type})
    
    # Existing loans
    loans_contrib = (existing - 1) * 0.04
    factors.append({"feature": "existing_loans", "display_name": "Existing Loans", "shap_value": loans_contrib, "feature_value": existing})
    
    # Filter and categorize factors for the predicted class
    # For predicted class:
    # If pred_idx is 0 (Low), we invert the positive/negative signs of risk factors
    # because higher credit score decreases RISK, which pushes LOW RISK probability UP.
    multiplier = 1.0 if pred_idx == 2 else (-1.0 if pred_idx == 0 else 0.5)
    
    shap_factors = []
    for f in factors:
        val = f["shap_value"] * multiplier
        shap_factors.append({
            "feature": f["feature"],
            "display_name": f["display_name"],
            "shap_value": float(val),
            "feature_value": f["feature_value"]
        })
        
    # Split positive/negative
    pos_factors = [f for f in shap_factors if f["shap_value"] > 0]
    neg_factors = [f for f in shap_factors if f["shap_value"] <= 0]
    
    # Sort
    pos_factors = sorted(pos_factors, key=lambda x: abs(x["shap_value"]), reverse=True)
    neg_factors = sorted(neg_factors, key=lambda x: abs(x["shap_value"]), reverse=True)
    
    return _clean_val({
        "prediction": prediction,
        "probability_low": probs[0],
        "probability_medium": probs[1],
        "probability_high": probs[2],
        "shap_explanation": {
            "base_value": base_val,
            "prediction_value": probs[pred_idx],
            "positive_factors": pos_factors[:4],
            "negative_factors": neg_factors[:4]
        }
    })

def get_features_display_name(feature_raw: str) -> str:
    """Map raw preprocessed feature name back to user friendly label."""
    schema = _schema
    if schema:
        # Check exact match in numerical features
        for f in schema["features"]["numerical"]:
            if f["name"] == feature_raw:
                return f["label"]
        # Check exact match in categorical features or options
        for f in schema["features"]["categorical"]:
            if f["name"] == feature_raw:
                return f["label"]
            for opt in f.get("options", []):
                if feature_raw == f"{f['name']}_{opt}":
                    return f"{f['label']}: {opt}"
    return FEATURE_DISPLAY_NAMES.get(feature_raw, feature_raw)

def predict_risk(customer_data: dict, loan_data: dict) -> dict:
    """Run prediction using ML model or fallback rule-engine."""
    schema = _schema
    merged = {**customer_data, **loan_data}
    
    # Build features dictionary dynamically based on schema specification
    features_dict = {}
    if schema:
        for f in schema["features"]["numerical"]:
            name = f["name"]
            # Look up top level key or inside additional_features JSON
            val = merged.get(name)
            if val is None:
                cust_meta = customer_data.get("additional_features") or {}
                loan_meta = loan_data.get("additional_features") or {}
                val = cust_meta.get(name) if cust_meta.get(name) is not None else loan_meta.get(name)
                
            if val is None:
                val = f.get("default", 0)
                
            if f.get("type") == "int":
                features_dict[name] = int(val)
            else:
                features_dict[name] = float(val)
                
        for f in schema["features"]["categorical"]:
            name = f["name"]
            val = merged.get(name)
            if val is None:
                cust_meta = customer_data.get("additional_features") or {}
                loan_meta = loan_data.get("additional_features") or {}
                val = cust_meta.get(name) if cust_meta.get(name) is not None else loan_meta.get(name)
                
            if val is None:
                val = f.get("default", "")
                
            features_dict[name] = str(val)
    else:
        # Legacy fallback
        features_dict = {
            "age": int(customer_data.get("age", 35)),
            "gender": customer_data.get("gender", "Male"),
            "annual_income": float(customer_data.get("annual_income", 50000.0)),
            "employment_type": customer_data.get("employment_type", "Full-time"),
            "years_of_employment": int(customer_data.get("years_of_employment", 5)),
            "credit_score": int(customer_data.get("credit_score", 650)),
            "existing_loans": int(customer_data.get("existing_loans", 0)),
            "debt_to_income_ratio": float(customer_data.get("debt_to_income_ratio", 0.3)),
            "loan_amount": float(loan_data.get("loan_amount", 20000.0)),
            "loan_duration_months": int(loan_data.get("loan_duration_months", 36)),
            "loan_purpose": loan_data.get("loan_purpose", "Debt Consolidation")
        }
    
    # Run extreme risk guards first
    override = check_extreme_risk_guard(features_dict)
    if override is not None:
        return override

    # If ML resources are not loaded, run fallback engine
    if _model is None or _preprocessor is None:
        return get_fallback_prediction(features_dict)
        
    try:
        # Preprocess features
        df_in = pd.DataFrame([features_dict])
        
        # Ensure column ordering matches training schema features
        if schema:
            cols = [f["name"] for f in schema["features"]["numerical"]] + [f["name"] for f in schema["features"]["categorical"]]
            df_in = df_in[cols]
            
        X_processed = _preprocessor.transform(df_in)
        
        # Predict probability using the processed feature matrix
        probs = _model.predict_proba(X_processed)[0]
        pred_idx = int(np.argmax(probs))
        
        # Mapping classes
        classes_map = {0: "Low Risk", 1: "Medium Risk", 2: "High Risk"}
        prediction = classes_map[pred_idx]
        
        # Explainer
        pos_factors = []
        neg_factors = []
        base_val = 0.33
        pred_val = float(probs[pred_idx])
        
        if _explainer is not None and _feature_names is not None:
            # SHAP expects processed feature matrix
            # Transformed array has features matching _feature_names
            # shap_values is an array of shape [classes, features] for 1 sample, or list of arrays
            shap_output = _explainer.shap_values(X_processed)
            
            # Extract SHAP array for predicted class
            if isinstance(shap_output, list):
                # Older SHAP version returns list for multiclass
                shap_vals_class = shap_output[pred_idx][0]
                exp_v = _explainer.expected_value
                base_val = float(exp_v[pred_idx] if isinstance(exp_v, (list, np.ndarray)) else exp_v)
            elif len(shap_output.shape) == 3:
                # Shape is (samples, features, classes)
                shap_vals_class = shap_output[0, :, pred_idx]
                exp_v = _explainer.expected_value
                base_val = float(exp_v[pred_idx] if isinstance(exp_v, (list, np.ndarray)) else exp_v)
            else:
                # Binary/regression output or 2D array (samples, features)
                if len(shap_output.shape) == 2 and shap_output.shape[0] == 1:
                    shap_vals_class = shap_output[0]
                else:
                    shap_vals_class = shap_output
                exp_v = getattr(_explainer, "expected_value", 0.5)
                if isinstance(exp_v, (list, np.ndarray)):
                    base_val = float(exp_v[pred_idx] if len(exp_v) > pred_idx else exp_v[0])
                else:
                    base_val = float(exp_v)
                
            # Zip features with names
            shap_zipped = []
            for name, val in zip(_feature_names, shap_vals_class):
                # Look up original value
                orig_val = None
                # Check if name starts with categorical prefix
                found_orig_feature = False
                for orig_f in features_dict.keys():
                    if name == orig_f:
                        orig_val = features_dict[orig_f]
                        found_orig_feature = True
                        break
                    elif name.startswith(orig_f + "_"):
                        orig_val = features_dict[orig_f]
                        found_orig_feature = True
                        break
                
                shap_zipped.append({
                    "feature": name,
                    "display_name": get_features_display_name(name),
                    "shap_value": float(val),
                    "feature_value": orig_val
                })
                
            # Filter positive / negative SHAP values
            pos_factors = [f for f in shap_zipped if f["shap_value"] > 0]
            neg_factors = [f for f in shap_zipped if f["shap_value"] <= 0]
            
            # Sort factors by importance
            pos_factors = sorted(pos_factors, key=lambda x: abs(x["shap_value"]), reverse=True)
            neg_factors = sorted(neg_factors, key=lambda x: abs(x["shap_value"]), reverse=True)
        else:
            # Mock SHAP inside ML model if explainer failed
            fallback = get_fallback_prediction(features_dict)
            recs = generate_counterfactual_recommendations(features_dict, get_fallback_prediction)
            return _clean_val({
                "prediction": prediction,
                "probability_low": float(probs[0]),
                "probability_medium": float(probs[1]),
                "probability_high": float(probs[2]),
                "shap_explanation": fallback["shap_explanation"],
                "counterfactual_recommendations": recs
            })
            
        result_dict = _clean_val({
            "prediction": prediction,
            "probability_low": float(probs[0]),
            "probability_medium": float(probs[1]),
            "probability_high": float(probs[2]),
            "shap_explanation": {
                "base_value": base_val,
                "prediction_value": pred_val,
                "positive_factors": pos_factors[:4],
                "negative_factors": neg_factors[:4]
            }
        })
        # Generate counterfactuals using quick evaluation
        recs = generate_counterfactual_recommendations(
            features_dict,
            lambda fd: get_fallback_prediction(fd) if _model is None else _quick_evaluate(fd)
        )
        result_dict["counterfactual_recommendations"] = _clean_val(recs)
        return result_dict
        
    except Exception as e:
        logger.error(f"Error during ML prediction: {e}. Falling back to Rule-Based.")
        fallback = get_fallback_prediction(features_dict)
        fallback["counterfactual_recommendations"] = generate_counterfactual_recommendations(features_dict, get_fallback_prediction)
        return _clean_val(fallback)

def _quick_evaluate(features_dict: dict) -> dict:
    """Helper for fast counterfactual evaluations."""
    if _model is None or _preprocessor is None:
        return get_fallback_prediction(features_dict)
    df_in = pd.DataFrame([features_dict])
    if _schema:
        cols = [f["name"] for f in _schema["features"]["numerical"]] + [f["name"] for f in _schema["features"]["categorical"]]
        df_in = df_in[cols]
    X_processed = _preprocessor.transform(df_in)
    probs = _model.predict_proba(X_processed)[0]
    pred_idx = int(np.argmax(probs))
    classes_map = {0: "Low Risk", 1: "Medium Risk", 2: "High Risk"}
    return _clean_val({
        "prediction": classes_map[pred_idx],
        "probability_low": float(probs[0]),
        "probability_medium": float(probs[1]),
        "probability_high": float(probs[2])
    })

def simulate_risk(features_dict: dict) -> dict:
    """Run real-time risk simulation directly from raw slider features dictionary."""
    cust_data = {k: v for k, v in features_dict.items()}
    loan_data = {
        "loan_amount": float(features_dict.get("loan_amount", 20000.0)),
        "loan_duration_months": int(features_dict.get("loan_duration_months", 12)),
        "loan_purpose": features_dict.get("loan_purpose", "Debt Consolidation")
    }
    return predict_risk(cust_data, loan_data)

def get_active_model_version() -> str:
    """Return active model version identifier from catalog or default."""
    model_path = settings.MODEL_PATH
    base_dir = os.path.dirname(model_path)
    active_config_path = os.path.join(base_dir, "active_model.json")
    if os.path.exists(active_config_path):
        try:
            with open(active_config_path, "r") as f:
                active_cfg = json.load(f)
                return str(active_cfg.get("active_version", "v1.0.0"))
        except Exception:
            pass
    return "v1.0.0-prod"

