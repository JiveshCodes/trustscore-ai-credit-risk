import copy
import logging
from typing import Dict, Any, List, Callable

logger = logging.getLogger(__name__)

def generate_counterfactual_recommendations(
    features_dict: Dict[str, Any],
    evaluate_fn: Callable[[Dict[str, Any]], Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Explore actionable feature perturbations to discover minimal changes required
    to upgrade an applicant to 'Low Risk' or significantly boost Low Risk probability.
    """
    recommendations = []
    
    try:
        current_res = evaluate_fn(features_dict)
        current_prob_low = float(current_res.get("probability_low", 0.0))
        current_pred = current_res.get("prediction", "Medium Risk")
    except Exception as e:
        logger.error(f"Error evaluating baseline for counterfactuals: {e}")
        return []

    # 1. Check Debt-to-Income (DTI) optimization
    current_dti = float(features_dict.get("debt_to_income_ratio", 0.35))
    if current_dti > 0.15:
        best_dti_rec = None
        # Try progressive DTI reductions
        for step in [0.05, 0.10, 0.15, 0.20, 0.25]:
            candidate_dti = max(0.08, round(current_dti - step, 2))
            if candidate_dti >= current_dti:
                continue
            modified = copy.deepcopy(features_dict)
            modified["debt_to_income_ratio"] = candidate_dti
            res = evaluate_fn(modified)
            prob_low = float(res.get("probability_low", 0.0))
            
            # If it improves prediction class or boosts probability significantly (> +10%)
            if (res.get("prediction") == "Low Risk" and current_pred != "Low Risk") or (prob_low - current_prob_low >= 0.10):
                best_dti_rec = {
                    "title": "Lower Debt-to-Income (DTI) Ratio",
                    "description": f"Reducing DTI from {current_dti*100:.0f}% to {candidate_dti*100:.0f}% (e.g. by settling existing obligations) shifts risk classification to {res.get('prediction')} ({prob_low*100:.0f}% Low Risk confidence).",
                    "action_type": "debt_reduction",
                    "target_feature": "debt_to_income_ratio",
                    "current_value": current_dti,
                    "recommended_value": candidate_dti,
                    "new_prediction": res.get("prediction"),
                    "new_probability_low": prob_low,
                    "impact_score": round(prob_low - current_prob_low, 3)
                }
                break
        if best_dti_rec:
            recommendations.append(best_dti_rec)

    # 2. Check Loan Amount Right-Sizing
    current_amount = float(features_dict.get("loan_amount", 20000.0))
    if current_amount > 2000:
        best_amount_rec = None
        for pct_reduction in [0.10, 0.20, 0.30]:
            candidate_amount = round(current_amount * (1.0 - pct_reduction), 0)
            modified = copy.deepcopy(features_dict)
            modified["loan_amount"] = candidate_amount
            res = evaluate_fn(modified)
            prob_low = float(res.get("probability_low", 0.0))
            
            if (res.get("prediction") == "Low Risk" and current_pred != "Low Risk") or (prob_low - current_prob_low >= 0.08):
                best_amount_rec = {
                    "title": "Adjust Facility Request Size",
                    "description": f"Right-sizing loan request from ${current_amount:,.0f} to ${candidate_amount:,.0f} (-{int(pct_reduction*100)}%) shifts outcome to {res.get('prediction')} ({prob_low*100:.0f}% Low Risk confidence).",
                    "action_type": "loan_amount",
                    "target_feature": "loan_amount",
                    "current_value": current_amount,
                    "recommended_value": candidate_amount,
                    "new_prediction": res.get("prediction"),
                    "new_probability_low": prob_low,
                    "impact_score": round(prob_low - current_prob_low, 3)
                }
                break
        if best_amount_rec:
            recommendations.append(best_amount_rec)

    # 3. Check Loan Duration Extension (lower monthly installment burden)
    current_duration = int(features_dict.get("loan_duration_months", 12))
    if current_duration < 60:
        best_dur_rec = None
        for extend_months in [12, 24, 36]:
            candidate_duration = min(60, current_duration + extend_months)
            if candidate_duration <= current_duration:
                continue
            modified = copy.deepcopy(features_dict)
            modified["loan_duration_months"] = candidate_duration
            res = evaluate_fn(modified)
            prob_low = float(res.get("probability_low", 0.0))
            
            if (res.get("prediction") == "Low Risk" and current_pred != "Low Risk") or (prob_low - current_prob_low >= 0.06):
                best_dur_rec = {
                    "title": "Extend Repayment Schedule",
                    "description": f"Extending repayment term from {current_duration} to {candidate_duration} months reduces monthly cash-flow pressure, shifting prediction to {res.get('prediction')} ({prob_low*100:.0f}% Low Risk confidence).",
                    "action_type": "duration",
                    "target_feature": "loan_duration_months",
                    "current_value": current_duration,
                    "recommended_value": candidate_duration,
                    "new_prediction": res.get("prediction"),
                    "new_probability_low": prob_low,
                    "impact_score": round(prob_low - current_prob_low, 3)
                }
                break
        if best_dur_rec:
            recommendations.append(best_dur_rec)

    # 4. Check Existing Loans Consolidation
    current_loans = int(features_dict.get("existing_loans", 1))
    if current_loans > 0:
        modified = copy.deepcopy(features_dict)
        candidate_loans = max(0, current_loans - 1)
        modified["existing_loans"] = candidate_loans
        res = evaluate_fn(modified)
        prob_low = float(res.get("probability_low", 0.0))
        if prob_low - current_prob_low >= 0.05 or (res.get("prediction") == "Low Risk" and current_pred != "Low Risk"):
            recommendations.append({
                "title": "Consolidate Open Credit Facilities",
                "description": f"Closing 1 existing credit line (from {current_loans} to {candidate_loans}) improves Low Risk probability to {prob_low*100:.0f}%.",
                "action_type": "existing_loans",
                "target_feature": "existing_loans",
                "current_value": current_loans,
                "recommended_value": candidate_loans,
                "new_prediction": res.get("prediction"),
                "new_probability_low": prob_low,
                "impact_score": round(prob_low - current_prob_low, 3)
            })

    # Sort recommendations by impact score descending
    recommendations.sort(key=lambda x: x.get("impact_score", 0.0), reverse=True)
    return recommendations
