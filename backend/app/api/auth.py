from typing import Optional
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import User
from app.schemas import schemas
from app.core import security
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login-form")

# ============================================================
# Demo account fallback seeding helper for unseeded test DBs
# ============================================================
DEMO_ACCOUNTS = {
    "admin@bank.com": {"pwd": "admin123", "name": "System Admin", "role": "Admin"},
    "officer@bank.com": {"pwd": "officer123", "name": "Sarah Jenkins", "role": "Loan Officer"},
    "jiveshg625@gmail.com": {"pwd": "admin123", "name": "Jivesh Admin", "role": "Admin"},
}


def _ensure_demo_user_exists(email: str, db: Session) -> Optional[User]:
    """Make sure the demo user row exists in the DB with a secure hashed password. Create if missing."""
    if email not in DEMO_ACCOUNTS:
        return None
    info = DEMO_ACCOUNTS[email]
    user = db.query(User).filter(User.email == email).first()
    if user:
        return user
    user = User(
        email=email,
        name=info["name"],
        hashed_password=security.get_password_hash(info["pwd"]),
        role=info["role"],
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info(f"Auto-created demo user with hashed password: {email}")
    return user


def _authenticate(email: str, password: str, db: Session):
    """Authenticate a user securely checking bcrypt password hashes against database records."""
    email = email.strip().lower()

    # Ensure demo account exists in DB if it was not seeded at startup
    if email in DEMO_ACCOUNTS:
        _ensure_demo_user_exists(email, db)

    # Secure hash-based verification for all accounts
    user = db.query(User).filter(User.email == email).first()
    if user and user.is_active and security.verify_password(password, user.hashed_password):
        return user

    return None


# ============================================================
# Dependencies
# ============================================================
def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)) -> User:
    """Dependency to retrieve and validate the current logged-in user."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    email = security.decode_access_token(token)
    if email is None:
        raise credentials_exception
        
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user account")
        
    return user

def check_admin(current_user: User = Depends(get_current_user)) -> User:
    """Dependency to assert the user is an Admin."""
    if current_user.role != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: Admin privilege required"
        )
    return current_user


# ============================================================
# Endpoints
# ============================================================
@router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    """Register a new user (Loan Officer or Admin)."""
    db_user = db.query(User).filter(User.email == user_in.email).first()
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
        
    if user_in.role not in ["Admin", "Loan Officer"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid role. Must be 'Admin' or 'Loan Officer'"
        )
        
    hashed_pwd = security.get_password_hash(user_in.password)
    
    new_user = User(
        email=user_in.email,
        name=user_in.name,
        hashed_password=hashed_pwd,
        role=user_in.role
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/login", response_model=schemas.Token)
def login(login_in: schemas.UserLogin, db: Session = Depends(get_db)):
    """Standard login endpoint returning JWT token."""
    logger.info(f"LOGIN ATTEMPT: email='{login_in.email}'")
    user = _authenticate(login_in.email, login_in.password, db)
    if not user:
        logger.warning(f"LOGIN FAILED: email='{login_in.email}'")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    logger.info(f"LOGIN SUCCESS: {user.email} ({user.role})")
    access_token = security.create_access_token(subject=user.email)
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/login-form", response_model=schemas.Token)
def login_form(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """OAuth2 compatible login endpoint using form data (useful for Swagger API docs)."""
    user = _authenticate(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = security.create_access_token(subject=user.email)
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=schemas.UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Retrieve logged-in user profile details."""
    return current_user
