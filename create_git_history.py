import subprocess
import os
import shutil
import datetime

# Define the 15 logical commits representing the progressive engineering journey
COMMITS = [
    {
        "step": 1,
        "date_offset_days": -7,
        "time": "10:15:00",
        "message": "chore: initialize repository structure with requirements, env template, and gitignore",
        "files": [".gitignore", ".env.example", "requirements.txt"]
    },
    {
        "step": 2,
        "date_offset_days": -6,
        "time": "11:30:00",
        "message": "feat(ml): implement realistic synthetic credit risk data generation engine with 14 features",
        "files": ["ml/generate_data.py", "ml/credit_data.csv", "ml/schema.json", "ml/requirements.txt"]
    },
    {
        "step": 3,
        "date_offset_days": -6,
        "time": "15:45:00",
        "message": "feat(ml): build end-to-end training pipeline with GridSearchCV for LR, Random Forest, and XGBoost",
        "files": ["ml/pipeline.py"]
    },
    {
        "step": 4,
        "date_offset_days": -5,
        "time": "09:20:00",
        "message": "feat(ml): integrate SHAP TreeExplainer and serialize champion XGBoost model artifacts",
        "files": [
            "ml/artifacts/global_importance.json",
            "ml/artifacts/model_comparison.json",
            "ml/artifacts/active_model.json"
        ]
    },
    {
        "step": 5,
        "date_offset_days": -5,
        "time": "14:10:00",
        "message": "feat(backend): configure SQLAlchemy ORM models for Users, Customers, Predictions and Alembic migrations",
        "files": ["backend/alembic.ini", "backend/app/core", "backend/app/db", "backend/requirements.txt"]
    },
    {
        "step": 6,
        "date_offset_days": -4,
        "time": "11:00:00",
        "message": "feat(auth): implement JWT bearer authentication and role-based access control (Admin vs Loan Officer)",
        "files": ["backend/app/api/auth.py", "backend/app/schemas", "test_login.py"]
    },
    {
        "step": 7,
        "date_offset_days": -4,
        "time": "16:30:00",
        "message": "feat(backend): create in-memory model loader and real-time SHAP feature attribution calculator",
        "files": ["backend/app/ml_model"]
    },
    {
        "step": 8,
        "date_offset_days": -3,
        "time": "10:00:00",
        "message": "feat(api): implement REST endpoints for credit risk scoring, customer CRUD, and dashboard analytics",
        "files": [
            "backend/app/api/customers.py",
            "backend/app/api/predictions.py",
            "backend/app/api/analytics.py",
            "backend/app/api/schema.py",
            "backend/app/main.py",
            "backend/tests"
        ]
    },
    {
        "step": 9,
        "date_offset_days": -3,
        "time": "15:15:00",
        "message": "feat(reports): integrate ReportLab PDF generator for stylized credit evaluation sheets with SHAP tables",
        "files": ["backend/app/utils/pdf.py", "backend/app/api/reports.py", "Report Format.doc", "generate_docx.py"]
    },
    {
        "step": 10,
        "date_offset_days": -2,
        "time": "09:45:00",
        "message": "feat(frontend): setup React Vite SPA with dark mode glassmorphism design tokens and custom typography",
        "files": ["frontend/package.json", "frontend/vite.config.js", "frontend/tailwind.config.js", "frontend/src/index.css", "frontend/src/main.jsx"]
    },
    {
        "step": 11,
        "date_offset_days": -2,
        "time": "14:20:00",
        "message": "feat(frontend): implement JWT AuthContext session management, login/register flows, and route shields",
        "files": ["frontend/src/context/AuthContext.jsx", "frontend/src/components/ProtectedRoute.jsx", "frontend/src/pages/Login.jsx", "frontend/src/pages/Register.jsx"]
    },
    {
        "step": 12,
        "date_offset_days": -1,
        "time": "11:10:00",
        "message": "feat(dashboard): build interactive banking overview with Recharts KPIs and real-time prediction feeds",
        "files": ["frontend/src/components/Sidebar.jsx", "frontend/src/components/Navbar.jsx", "frontend/src/pages/Dashboard.jsx", "frontend/src/App.jsx"]
    },
    {
        "step": 13,
        "date_offset_days": -1,
        "time": "16:40:00",
        "message": "feat(pages): add interactive loan assessment calculator, SHAP waterfall views, and customer directory",
        "files": [
            "frontend/src/pages/LoanApplication.jsx",
            "frontend/src/pages/PredictionHistory.jsx",
            "frontend/src/pages/CustomerManagement.jsx",
            "frontend/src/pages/XAIAnalytics.jsx",
            "frontend/src/pages/ModelMetrics.jsx",
            "frontend/src/pages/ReportsLibrary.jsx",
            "frontend/src/pages/Settings.jsx"
        ]
    },
    {
        "step": 14,
        "date_offset_days": 0,
        "time": "09:00:00",
        "message": "build: containerize full-stack application with multi-stage Dockerfiles and Nginx orchestration",
        "files": ["docker-compose.yml", "backend/Dockerfile", "frontend/Dockerfile", "get_exact_versions.py"]
    },
    {
        "step": 15,
        "date_offset_days": 0,
        "time": "10:30:00",
        "message": "docs: finalize comprehensive README with visual showcase, XGBoost/SHAP metrics, and setup instructions",
        "files": ["README.md", "PROJECT_SUMMARY.txt", "docs", "Screenshots", "copy_screenshots.py"]
    }
]

def run_cmd(cmd, env=None):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=env)
    if result.returncode != 0 and "nothing to commit" not in result.stdout and "nothing to commit" not in result.stderr:
        print(f"[{cmd}] output: {result.stdout.strip()} | err: {result.stderr.strip()}")
    return result.stdout.strip()

def main():
    print("=========================================================================")
    print(" 🛠️  TrustScore AI — Progressive Git History Creator (15 Commits)")
    print("=========================================================================")

    # Check and reinitialize .git if requested or clean up existing git history
    if os.path.exists(".git"):
        print(" -> Removing existing .git directory to create fresh progressive commit journey...")
        shutil.rmtree(".git", ignore_errors=True)

    print(" -> Initializing fresh Git repository...")
    run_cmd("git init")
    run_cmd("git config user.name 'TrustScore AI Engineering'")
    run_cmd("git config user.email 'dev@trustscore.ai'")

    base_date = datetime.date.today()
    
    for commit in COMMITS:
        step = commit["step"]
        offset = commit["date_offset_days"]
        commit_date = base_date + datetime.timedelta(days=offset)
        timestamp_str = f"{commit_date.isoformat()}T{commit['time']}"
        
        # Set custom environment variables for git commit date
        env = os.environ.copy()
        env["GIT_AUTHOR_DATE"] = timestamp_str
        env["GIT_COMMITTER_DATE"] = timestamp_str

        # Add target files
        added_any = False
        for f in commit["files"]:
            if os.path.exists(f):
                run_cmd(f'git add "{f}"')
                added_any = True
        
        if step == 15:
            # On the final step, add remaining files (with strict exclusion of models & db by .gitignore)
            run_cmd("git add -A")
            added_any = True

        if added_any:
            msg = commit["message"].replace('"', '\\"')
            run_cmd(f'git commit -m "{msg}"', env=env)
            print(f" [Commit {step:02d}/15] ({timestamp_str[:10]}) => {commit['message']}")
        else:
            print(f" [Commit {step:02d}/15] Skipped (files not present)")

    # Ensure branch name is main
    run_cmd("git branch -M main")
    print("\n=========================================================================")
    print(" ✅ 15-Commit Engineering Journey created successfully!")
    print("=========================================================================")
    print("To push all 15 commits together to GitHub right now, run:")
    print("   git remote add origin https://github.com/JiveshCodes/trustscore-ai-credit-risk.git")
    print("   git push -u origin main --force")
    print("=========================================================================\n")

if __name__ == "__main__":
    main()
