"""Quick script to test login API and diagnose auth issues."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from backend.app.core.security import get_password_hash, verify_password

print("=== Password Hash/Verify Test ===")
test_pwd = "admin123"
hashed = get_password_hash(test_pwd)
print(f"Hash of '{test_pwd}': {hashed}")
result = verify_password(test_pwd, hashed)
print(f"Verify '{test_pwd}' against fresh hash: {result}")

# Check what's in the DB
from backend.app.db.session import SessionLocal
from backend.app.db.models import User

db = SessionLocal()
admin = db.query(User).filter(User.email == "admin@bank.com").first()
if admin:
    print(f"\n=== DB Admin User ===")
    print(f"Email: {admin.email}")
    print(f"Role: {admin.role}")
    print(f"Active: {admin.is_active}")
    print(f"Stored hash: {admin.hashed_password}")
    print(f"Verify 'admin123' vs stored hash: {verify_password('admin123', admin.hashed_password)}")
    
    # Try direct bcrypt
    try:
        import bcrypt
        direct = bcrypt.checkpw(b"admin123", admin.hashed_password.encode('utf-8'))
        print(f"Direct bcrypt check: {direct}")
    except Exception as e:
        print(f"Direct bcrypt error: {e}")
else:
    print("\nNo admin@bank.com user found in DB!")

officer = db.query(User).filter(User.email == "officer@bank.com").first()
if officer:
    print(f"\n=== DB Officer User ===")
    print(f"Email: {officer.email}")
    print(f"Active: {officer.is_active}")
    print(f"Verify 'officer123' vs stored hash: {verify_password('officer123', officer.hashed_password)}")
else:
    print("\nNo officer@bank.com user found in DB!")

db.close()

# Now test the actual HTTP endpoint
try:
    import requests
    r = requests.post('http://localhost:8000/api/v1/auth/login', json={'email':'admin@bank.com','password':'admin123'})
    print(f"\n=== HTTP Login Test ===")
    print(f"Status: {r.status_code}")
    print(f"Response: {r.text}")
except Exception as e:
    print(f"\nHTTP test error: {e}")
