import os
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Credit Risk Scoring Platform"
    ENV: str = "development"
    
    # DB
    DATABASE_URL: str = Field(default="sqlite:///./credit_risk.db")
    
    # JWT
    JWT_SECRET: str = Field(default="428df13b28b7a69bc92ff7b55fca9b19e2ee1e9124adff0a6245f782356c12d4")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # ML paths
    MODEL_DIR: str = "ml/artifacts"
    MODEL_PATH: str = "ml/artifacts/best_model.joblib"
    SCALER_PATH: str = "ml/artifacts/preprocessor.joblib"
    ENCODER_PATH: str = "ml/artifacts/feature_names.joblib"
    EXPLAINER_PATH: str = "ml/artifacts/shap_explainer.joblib"
    BACKGROUND_DATA_PATH: str = "ml/artifacts/shap_background.joblib"

    class Config:
        # Load from .env file at the workspace root
        env_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".env")
        env_file_encoding = 'utf-8'

settings = Settings()
