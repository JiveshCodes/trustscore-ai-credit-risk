import os
import json
import logging
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_recall_fscore_support, roc_auc_score, confusion_matrix
)
from xgboost import XGBClassifier
import shap

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

import sys
_current_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_current_dir)
if _current_dir not in sys.path:
    sys.path.insert(0, _current_dir)

# Constants (Anchored to absolute paths)
DATA_PATH = os.path.join(_project_root, "ml", "credit_data.csv")
ARTIFACTS_DIR = os.path.join(_project_root, "ml", "artifacts")
METRICS_PATH = os.path.join(_project_root, "ml", "artifacts", "model_comparison.json")

def load_data():
    """Load credit dataset or generate if not found."""
    if not os.path.exists(DATA_PATH):
        logger.info(f"Dataset {DATA_PATH} not found. Triggering generator...")
        from generate_data import generate_synthetic_data
        generate_synthetic_data(num_records=5000, output_path=DATA_PATH)
    
    df = pd.read_csv(DATA_PATH)
    logger.info(f"Loaded dataset containing {df.shape[0]} rows and {df.shape[1]} columns.")
    return df

def build_preprocessor(numerical_cols, categorical_cols):
    """Build column transformer for scaling and encoding."""
    num_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])
    
    cat_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    ])
    
    preprocessor = ColumnTransformer(transformers=[
        ("num", num_transformer, numerical_cols),
        ("cat", cat_transformer, categorical_cols)
    ])
    
    return preprocessor

def evaluate_model(model, X_train, X_test, y_train, y_test, label_mapping):
    """Evaluate model and return performance metrics."""
    # Predictions
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)
    
    # Simple metrics
    acc = accuracy_score(y_test, y_pred)
    
    # Multiclass metrics (average='weighted')
    precision, recall, f1, _ = precision_recall_fscore_support(y_test, y_pred, average="weighted")
    
    # ROC AUC
    try:
        roc_auc = roc_auc_score(y_test, y_prob, multi_class="ovr", average="weighted")
    except Exception as e:
        logger.warning(f"Could not compute ROC-AUC: {e}")
        roc_auc = 0.0
        
    # Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    # Convert CM to list for JSON serialization
    cm_list = cm.tolist()
    
    return {
        "accuracy": float(acc),
        "precision": float(precision),
        "recall": float(recall),
        "f1_score": float(f1),
        "roc_auc": float(roc_auc),
        "confusion_matrix": cm_list
    }

def load_schema():
    """Load the features schema configuration."""
    schema_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.json")
    with open(schema_path, "r") as f:
        return json.load(f)

def train_and_compare():
    # 1. Load Data
    df = load_data()
    
    # Target and Features loaded dynamically from schema configuration
    schema = load_schema()
    numerical_cols = [f["name"] for f in schema["features"]["numerical"]]
    categorical_cols = [f["name"] for f in schema["features"]["categorical"]]
    features = numerical_cols + categorical_cols
    target = schema["target"]["name"]
    target_mapping = schema["target"]["mapping"]
    
    X = df[features]
    y = df[target]
    
    y_encoded = y.map(target_mapping)
    
    logger.info(f"Numerical columns: {numerical_cols}")
    logger.info(f"Categorical columns: {categorical_cols}")
    
    # 2. Train-Test Split
    X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded)
    
    # 3. Fit Preprocessor
    preprocessor = build_preprocessor(numerical_cols, categorical_cols)
    X_train_processed = preprocessor.fit_transform(X_train)
    X_test_processed = preprocessor.transform(X_test)
    
    # Extract feature names after encoding for SHAP explainer
    cat_encoder = preprocessor.named_transformers_["cat"].named_steps["encoder"]
    encoded_cat_cols = cat_encoder.get_feature_names_out(categorical_cols).tolist()
    all_feature_names = numerical_cols + encoded_cat_cols
    
    # Ensure artifacts directory exists
    os.makedirs(ARTIFACTS_DIR, exist_ok=True)
    
    # Save preprocessor
    joblib.dump(preprocessor, os.path.join(ARTIFACTS_DIR, "preprocessor.joblib"))
    # Save individual components too for direct reference if needed
    joblib.dump(all_feature_names, os.path.join(ARTIFACTS_DIR, "feature_names.joblib"))
    
    # 4. Initialize Models with class weight balancing
    models = {
        "Logistic Regression": Pipeline(steps=[
            ("clf", LogisticRegression(max_iter=1000, multi_class="multinomial", class_weight="balanced", random_state=42))
        ]),
        "Random Forest": Pipeline(steps=[
            ("clf", RandomForestClassifier(n_estimators=100, max_depth=10, class_weight="balanced", random_state=42, n_jobs=-1))
        ]),
        "XGBoost": Pipeline(steps=[
            ("clf", XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, eval_metric="mlogloss", random_state=42, n_jobs=-1))
        ])
    }
    
    # Compute sample weights to balance classes for models that benefit from it (like XGBoost)
    from sklearn.utils.class_weight import compute_sample_weight
    sample_weights = compute_sample_weight("balanced", y_train)
    
    # Hyperparameter tuning for Random Forest and XGBoost using GridSearchCV
    logger.info("Tuning models and training...")
    results = {}
    best_f1 = 0
    best_model_name = ""
    best_pipeline = None
    
    for name, model_pipeline in models.items():
        logger.info(f"Training {name}...")
        
        # We can extract the classifier step and train on processed data
        clf = model_pipeline.named_steps["clf"]
        
        if name == "Random Forest":
            param_grid = {
                "n_estimators": [100, 150],
                "max_depth": [8, 12]
            }
            grid = GridSearchCV(clf, param_grid, cv=3, scoring="f1_weighted", n_jobs=-1)
            grid.fit(X_train_processed, y_train, sample_weight=sample_weights)
            best_clf = grid.best_estimator_
            logger.info(f"Best parameters for RF: {grid.best_params_}")
        elif name == "XGBoost":
            param_grid = {
                "n_estimators": [100, 150],
                "max_depth": [4, 6],
                "learning_rate": [0.05, 0.1]
            }
            grid = GridSearchCV(clf, param_grid, cv=3, scoring="f1_weighted", n_jobs=-1)
            grid.fit(X_train_processed, y_train, sample_weight=sample_weights)
            best_clf = grid.best_estimator_
            logger.info(f"Best parameters for XGBoost: {grid.best_params_}")
        else:
            # Logistic Regression
            best_clf = clf
            best_clf.fit(X_train_processed, y_train, sample_weight=sample_weights)
            
        # Re-wrap in a Pipeline with fitted preprocessor
        full_pipeline = Pipeline(steps=[
            ("preprocessor", preprocessor),
            ("clf", best_clf)
        ])
        
        # Evaluate
        eval_metrics = evaluate_model(full_pipeline, X_train, X_test, y_train, y_test, target_mapping)
        logger.info(f"{name} Results: F1 = {eval_metrics['f1_score']:.4f}, Accuracy = {eval_metrics['accuracy']:.4f}")
        
        results[name] = eval_metrics
        
        # Track best model
        if eval_metrics["f1_score"] > best_f1:
            best_f1 = eval_metrics["f1_score"]
            best_model_name = name
            best_pipeline = full_pipeline
            
    logger.info(f"Auto-selected Best Model: {best_model_name} (F1 Score: {best_f1:.4f})")
    
    # 4.5. MLOps Model versioning registry setup
    import glob
    existing_dirs = glob.glob(os.path.join(ARTIFACTS_DIR, "v_*"))
    version_num = len(existing_dirs) + 1
    version_dir = os.path.join(ARTIFACTS_DIR, f"v_{version_num}")
    os.makedirs(version_dir, exist_ok=True)
    logger.info(f"Registering model version: v_{version_num} at {version_dir}")
    
    # Save comparison metrics
    with open(METRICS_PATH, "w") as f:
        json.dump({
            "metrics": results,
            "best_model": best_model_name,
            "version": f"v_{version_num}"
        }, f, indent=4)
        
    # Save active model configuration catalog pointer
    with open(os.path.join(ARTIFACTS_DIR, "active_model.json"), "w") as f:
        json.dump({
            "active_version": f"v_{version_num}",
            "best_model": best_model_name,
            "f1_score": float(best_f1)
        }, f, indent=4)
        
    # Save active version files
    joblib.dump(best_pipeline, os.path.join(version_dir, "best_model.joblib"))
    joblib.dump(preprocessor, os.path.join(version_dir, "preprocessor.joblib"))
    joblib.dump(all_feature_names, os.path.join(version_dir, "feature_names.joblib"))
    
    # Also save to base ARTIFACTS_DIR for backward compatibility
    joblib.dump(best_pipeline, os.path.join(ARTIFACTS_DIR, "best_model.joblib"))
    
    # 5. Explainable AI - SHAP setup
    logger.info("Initializing SHAP explainer for best model...")
    best_clf = best_pipeline.named_steps["clf"]
    
    # Create background sample (kmeans or simple random sampling of processed train features)
    # Using 100 random rows is a standard, efficient practice for local SHAP explanations
    background_indices = np.random.choice(X_train_processed.shape[0], size=min(100, X_train_processed.shape[0]), replace=False)
    background_data = X_train_processed[background_indices]
    
    # Initialize explainer
    try:
        if best_model_name in ["Random Forest", "XGBoost"]:
            logger.info("Trying TreeExplainer...")
            explainer = shap.TreeExplainer(best_clf)
        else:
            logger.info("Trying LinearExplainer...")
            explainer = shap.LinearExplainer(best_clf, background_data)
    except Exception as e:
        logger.warning(f"Standard explainer initialization failed: {e}. Falling back to model-agnostic KernelExplainer...")
        # KernelExplainer expects the prediction function and background dataset
        explainer = shap.KernelExplainer(best_clf.predict_proba, background_data)
        
    # Save explainer and background data (both versioned and backward compatible)
    joblib.dump(explainer, os.path.join(version_dir, "shap_explainer.joblib"))
    joblib.dump(background_data, os.path.join(version_dir, "shap_background.joblib"))
    
    joblib.dump(explainer, os.path.join(ARTIFACTS_DIR, "shap_explainer.joblib"))
    joblib.dump(background_data, os.path.join(ARTIFACTS_DIR, "shap_background.joblib"))
    
    # Compute global feature importances using the SHAP values on background data
    # Map it to names
    try:
        # If using model-agnostic KernelExplainer, reduce samples to 20 for quick calculation
        if isinstance(explainer, shap.KernelExplainer):
            logger.info("Computing global importances on a subset of 20 samples for speed...")
            subset_indices = np.random.choice(background_data.shape[0], size=min(20, background_data.shape[0]), replace=False)
            eval_data = background_data[subset_indices]
        else:
            eval_data = background_data

        if best_model_name in ["Random Forest", "XGBoost"]:
            shap_values = explainer.shap_values(eval_data)
            # shap_values is a list for multiclass (one array per class)
            # Global importance is the mean absolute SHAP value across all classes and samples
            if isinstance(shap_values, list):
                # Multiclass (older shap or KernelExplainer returns list)
                mean_shap = np.mean([np.abs(sv) for sv in shap_values], axis=0)
                global_importances = np.mean(mean_shap, axis=0)
            elif len(shap_values.shape) == 3:
                # Multiclass (newer shap returns 3D array [samples, features, classes])
                global_importances = np.mean(np.mean(np.abs(shap_values), axis=0), axis=1)
            else:
                global_importances = np.mean(np.abs(shap_values), axis=0)
        else:
            shap_values = explainer.shap_values(eval_data)
            global_importances = np.mean(np.abs(shap_values), axis=0)
            
        feature_importance_dict = {
            name: float(importance)
            for name, importance in zip(all_feature_names, global_importances)
        }
        # Sort desc
        feature_importance_dict = dict(sorted(feature_importance_dict.items(), key=lambda item: item[1], reverse=True))
        
        # Save to both version and base directory
        with open(os.path.join(version_dir, "global_importance.json"), "w") as f:
            json.dump(feature_importance_dict, f, indent=4)
        with open(os.path.join(ARTIFACTS_DIR, "global_importance.json"), "w") as f:
            json.dump(feature_importance_dict, f, indent=4)
        logger.info("Saved global SHAP feature importance successfully.")
    except Exception as e:
        logger.error(f"Error generating global feature importances: {e}")
        # Fallback to model feature importances
        if hasattr(best_clf, "feature_importances_"):
            importances = best_clf.feature_importances_
            feature_importance_dict = {name: float(imp) for name, imp in zip(all_feature_names, importances)}
            feature_importance_dict = dict(sorted(feature_importance_dict.items(), key=lambda item: item[1], reverse=True))
            with open(os.path.join(version_dir, "global_importance.json"), "w") as f:
                json.dump(feature_importance_dict, f, indent=4)
            with open(os.path.join(ARTIFACTS_DIR, "global_importance.json"), "w") as f:
                json.dump(feature_importance_dict, f, indent=4)
                
    logger.info("ML Training Pipeline complete.")

if __name__ == "__main__":
    train_and_compare()
