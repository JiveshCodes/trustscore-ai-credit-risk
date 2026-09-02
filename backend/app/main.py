# Main FastAPI Entrypoint
import sys
import os

# Ensure 'backend/' is in the Python path so 'from app.xxx' imports resolve
# whether uvicorn is run from the project root or from within backend/
_backend_dir = os.path.join(os.path.dirname(__file__), '..', '..')
_backend_dir = os.path.abspath(_backend_dir)
_backend_app_dir = os.path.join(_backend_dir, 'backend')
if _backend_app_dir not in sys.path:
    sys.path.insert(0, _backend_app_dir)

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.session import engine, Base
from app.api import auth, customers, predictions, analytics, reports, schema, chat
from app.db.models import User
from app.core.security import get_password_hash

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Create tables if they do not exist (useful for immediate SQLite execution)
try:
    logger.info("Initializing database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized.")
    
    # Auto-migration safeguard: Add additional_features column if missing (for SQLite dev DB)
    from sqlalchemy import text
    with engine.connect() as conn:
        # Check customers table
        try:
            conn.execute(text("SELECT additional_features FROM customers LIMIT 1"))
        except Exception:
            logger.info("Auto-migration: adding additional_features column to customers table...")
            conn.execute(text("ALTER TABLE customers ADD COLUMN additional_features JSON"))
            conn.commit()
            
        # Check loan_applications table columns
        try:
            conn.execute(text("SELECT additional_features FROM loan_applications LIMIT 1"))
        except Exception:
            logger.info("Auto-migration: adding additional_features column to loan_applications table...")
            conn.execute(text("ALTER TABLE loan_applications ADD COLUMN additional_features JSON"))
            conn.commit()

        try:
            conn.execute(text("SELECT updated_at FROM loan_applications LIMIT 1"))
        except Exception:
            logger.info("Auto-migration: adding updated_at column to loan_applications table...")
            conn.execute(text("ALTER TABLE loan_applications ADD COLUMN updated_at DATETIME"))
            conn.commit()
            
except Exception as e:
    logger.error(f"Error creating database tables: {e}")

# Pre-populate or reset default users (Admin & Loan Officer for testing)
from app.db.session import SessionLocal
db = SessionLocal()
try:
    admin_user = db.query(User).filter(User.email == "admin@bank.com").first()
    if not admin_user:
        logger.info("Creating default admin account admin@bank.com...")
        default_admin = User(
            email="admin@bank.com",
            name="System Admin",
            hashed_password=get_password_hash("admin123"),
            role="Admin",
            is_active=True
        )
        db.add(default_admin)
    else:
        # Ensure password matches admin123 even if an older database file exists
        admin_user.hashed_password = get_password_hash("admin123")
        admin_user.is_active = True
        
    officer_user = db.query(User).filter(User.email == "officer@bank.com").first()
    if not officer_user:
        logger.info("Creating default loan officer account officer@bank.com...")
        default_officer = User(
            email="officer@bank.com",
            name="Sarah Jenkins",
            hashed_password=get_password_hash("officer123"),
            role="Loan Officer",
            is_active=True
        )
        db.add(default_officer)
    else:
        officer_user.hashed_password = get_password_hash("officer123")
        officer_user.is_active = True

    jivesh_user = db.query(User).filter(User.email == "jiveshg625@gmail.com").first()
    if not jivesh_user:
        logger.info("Creating default admin account jiveshg625@gmail.com...")
        default_jivesh = User(
            email="jiveshg625@gmail.com",
            name="Jivesh Admin",
            hashed_password=get_password_hash("admin123"),
            role="Admin",
            is_active=True
        )
        db.add(default_jivesh)
    else:
        jivesh_user.hashed_password = get_password_hash("admin123")
        jivesh_user.is_active = True
        
    db.commit()
except Exception as e:
    logger.error(f"Error creating/updating seed accounts: {e}")
    db.rollback()
finally:
    db.close()

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Full-stack AI credit scoring and loan risk evaluation platform with Explainable AI (SHAP)",
    version="1.0.0"
)

# CORS configurations
# Allowing React Vite default port and wildcard/production origins
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost",
    "http://localhost:80",
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount sub-routers under api/v1 prefix
app.include_router(auth.router, prefix="/api/v1")
app.include_router(customers.router, prefix="/api/v1")
app.include_router(predictions.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(schema.router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": settings.PROJECT_NAME,
        "api_docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
