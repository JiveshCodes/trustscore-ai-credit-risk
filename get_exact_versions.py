import importlib.metadata
import sys

dependencies = [
    # Machine Learning & Data
    "pandas",
    "numpy",
    "scikit-learn",
    "xgboost",
    "shap",
    "joblib",
    
    # Backend & API
    "fastapi",
    "uvicorn",
    "python-multipart",
    
    # Database
    "SQLAlchemy",
    "alembic",
    "psycopg2-binary",
    
    # Security & Auth
    "python-jose",
    "passlib",
    "bcrypt",
    
    # Visualization & PDF
    "reportlab"
]

print("Detecting exact package versions in active environment...")
print("-" * 50)

output_lines = []
for dep in dependencies:
    try:
        version = importlib.metadata.version(dep)
        print(f"{dep}=={version}")
        output_lines.append(f"{dep}=={version}")
    except importlib.metadata.PackageNotFoundError:
        # Try import fallback for some packages with different names
        fallback_name = None
        if dep == "scikit-learn":
            fallback_name = "sklearn"
        elif dep == "python-jose":
            fallback_name = "jose"
        elif dep == "python-multipart":
            fallback_name = "multipart"
            
        if fallback_name:
            try:
                version = importlib.metadata.version(fallback_name)
                print(f"{dep}=={version}")
                output_lines.append(f"{dep}=={version}")
                continue
            except importlib.metadata.PackageNotFoundError:
                pass
        print(f"{dep}: NOT INSTALLED")

# Write to file
with open("detected_versions.txt", "w") as f:
    f.write("\n".join(output_lines) + "\n")

print("-" * 50)
print("Saved exact versions to detected_versions.txt")
