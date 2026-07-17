# TrustScore AI: Enterprise Credit Risk Scoring & Loan Decision Platform

<p align="center">
  <img src="https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi" alt="FastAPI" />
  <img src="https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB" alt="React" />
  <img src="https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white" alt="Tailwind CSS" />
  <img src="https://img.shields.io/badge/XGBoost-EB8C00?style=for-the-badge&logo=python&logoColor=white" alt="XGBoost" />
  <img src="https://img.shields.io/badge/SHAP_Explainable_AI-1E88E5?style=for-the-badge&logo=scikit-learn&logoColor=white" alt="SHAP" />
  <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker" />
</p>

---

## 📌 Executive Overview

**TrustScore AI** is a production-ready, full-stack enterprise AI application engineered for automated credit risk evaluation and loan decisioning. Combining **multiclass Machine Learning (Logistic Regression, Random Forest, XGBoost)** with high-resolution **Explainable AI (SHAP)**, the platform classifies applicant loan requests into **Low Risk**, **Medium Risk**, or **High Risk** categories while delivering transparent, mathematical feature attributions for every verdict.

Built with a **FastAPI** asynchronous backend, **SQLAlchemy** relational persistence, **ReportLab** dynamic PDF generation, and a **React + Tailwind CSS glassmorphism dashboard**, TrustScore AI bridges cutting-edge predictive modeling with enterprise banking workflows.

---

## 🎨 Visual Showcase & Application Exploration

### 1. Glassmorphism Banking & Analytics Dashboard (Dark Mode)
The primary command center provides real-time KPIs (Total Applications, Approval Rates, Average Credit Scores), interactive Recharts distribution charts, and recent prediction streams.
![Dark Mode Dashboard](Screenshots/Dark_dashboard.jpeg)

### 2. Clean Banking Dashboard (Light Mode)
Full theme flexibility supporting high-contrast, clean light mode aesthetics for daytime office environments.
![Light Mode Dashboard](Screenshots/Light_dashboard.jpeg)

### 3. Interactive Loan Application & Real-Time Risk Assessment
Loan officers submit comprehensive financial, demographic, and loan profiles to receive instant risk classifications, probability breakdowns, and an embedded SHAP feature attribution waterfall.
![Real-Time Loan Calculation](Screenshots/Loan_amount_and_risk_calculate.png)

### 4. Role-Based Login Portal with Enterprise Security
Secure authentication powered by JWT tokens (`python-jose`) and `bcrypt` password hashing, featuring quick-access credentials for evaluation.
![Login Portal](Screenshots/Credential-login_page.png)

### 5. Customer Directory & CRUD Management
Admin-guarded customer database with full search, filtering, modal editing, and record management.
![Customer Directory](Screenshots/Customer_directory.png)

### 6. Prediction History & Audit Log
A complete, paginated historical audit log tracking past predictions, confidence metrics, and one-click downloadable PDF report generation.
![Prediction History](Screenshots/Logd.png)

### 7. Localization & System Preferences
Multilingual support and personalized account settings allowing officers and administrators to tailor their workflow.
![Localization & Preferences](Screenshots/Language_change.jpeg)

---

## 🧠 Machine Learning & Explainable AI (XAI) Deep-Dive

### 📂 Dataset & Preprocessing Architecture
The automated ML pipeline (`ml/pipeline.py`) operates on a synthetic banking dataset (`credit_data.csv`, ~5,000+ records) capturing 14 distinct numerical and categorical attributes:
- **Numerical Features**: `annual_income`, `loan_amount`, `credit_score`, `years_of_employment`, `debt_to_income_ratio`, `existing_loans`, `loan_duration_months`, `age`.
- **Categorical Features**: `employment_type` (Full-time, Part-time, Self-employed, Unemployed), `loan_purpose` (Home Improvement, Debt Consolidation, Business, Education, Auto, Other), `gender`.

Preprocessing applies **`StandardScaler`** to continuous variables and **`OneHotEncoder`** to categorical variables within a scikit-learn `ColumnTransformer` (`preprocessor.joblib`), followed by stratified train/test splitting ($80/20$).

---

### 🏁 Model Evaluation & Comparison Metrics

During pipeline execution, three distinct classification algorithms undergo **GridSearchCV** cross-validation tuning. Model performance across the test set (`model_comparison.json`) is summarized below:

| Model Architecture | Accuracy | Precision (Macro) | Recall (Macro) | F1-Score (Macro) | ROC-AUC (Macro OVR) | Champion Selection |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression** *(Baseline)* | 79.1% | 0.8128 | 0.7910 | 0.7917 | 0.9246 | — |
| **Random Forest Classifier** *(Bagging)* | 79.2% | 0.8010 | 0.7920 | 0.7930 | 0.9101 | — |
| **XGBoost Classifier** *(Boosting)* | **81.3%** | **0.8271** | **0.8130** | **0.8139** | **0.9312** | 🏆 **Active Model** |

---

### 🔬 Why Each Model Was Evaluated & Why XGBoost Won

#### 1. Logistic Regression (Linear Baseline)
- **Why Evaluated**: Serves as the benchmark model due to its speed, simplicity, and linear interpretability via log-odds coefficients.
- **Limitations & Performance (`79.17%` F1 / `0.9246` ROC-AUC)**: While strong on linearly separable features (`credit_score`), it struggles to capture non-linear threshold effects (e.g., when high `debt_to_income_ratio` compounds exponentially with low `years_of_employment`).

#### 2. Random Forest Classifier (Bagging Ensemble)
- **Why Evaluated**: A robust ensemble of decision trees (`n_estimators=100-200`) designed to reduce variance through bootstrap aggregation and feature subsampling.
- **Limitations & Performance (`79.30%` F1 / `0.9101` ROC-AUC)**: Although it handles categorical splits without assumption of linearity, standard decision trees can over-partition tabular financial boundaries, yielding slightly lower macro precision on border cases between Medium Risk and High Risk.

#### 3. XGBoost Classifier (Extreme Gradient Boosting — Champion Model)
- **Why Evaluated & Why It Outperformed All Models (`81.39%` F1 / `0.9312` ROC-AUC)**:
  1. **High-Order Feature Interactions**: Gradient boosting sequentially constructs trees where subsequent learners correct residuals from prior iterations. This enables XGBoost to precisely capture subtle interaction terms between `debt_to_income_ratio`, `credit_score`, and `existing_loans`.
  2. **Regularization ($L_1/L_2$)**: Built-in tree complexity penalties prevent overfitting on noisy credit application profiles.
  3. **Optimal Decision Boundaries**: XGBoost achieved the highest Macro F1-Score (`0.8139`) and highest multi-class ROC-AUC (`0.9312`), making it the automated champion selected and serialized as `best_model.joblib` for real-time API inference.

#### Confusion Matrix (Champion XGBoost — Test Set $N=1,000$)
```text
                  Predicted Low Risk    Predicted Medium Risk    Predicted High Risk
Actual Low Risk           171                    28                      0
Actual Medium Risk         65                   434                     72
Actual High Risk            0                    22                    208
```

---

### 🌟 Explainable AI with SHAP (SHapley Additive exPlanations)

To eliminate black-box decisioning, TrustScore AI integrates a fitted **SHAP `TreeExplainer`** (`shap_explainer.joblib`). By calculating exact Shapley values rooted in cooperative game theory, the engine guarantees both local and global transparency:

1. **Global Feature Importance (`global_importance.json`)**:
   Represents the mean absolute SHAP impact ($|\phi_i|$) across the entire population:
   - 🥇 **Credit Score**: `17.89%` contribution (Primary driver across all risk tiers).
   - 🥈 **Existing Open Loans**: `9.42%` contribution.
   - 🥉 **Debt-to-Income Ratio**: `9.13%` contribution.
   - 🏅 **Years of Employment**: `4.64%` contribution.
   - 🏅 **Loan Amount & Annual Income**: `2.86%` & `2.14%` contribution respectively.

2. **Local Feature Attribution (Real-Time Inference)**:
   For every individual prediction, the API computes exact positive ($+\phi$) and negative ($-\phi$) contributions pushing the risk score away from the base value $E[f(x)]$. These values are surfaced instantly in the dashboard waterfall chart and embedded into downloadable PDF reports.

---

## 🏗️ System Architecture & Technology Stack

```text
+-----------------------------------------------------------------------------------+
|                            FRONTEND LAYER (React + Vite)                          |
|   +-------------------+    +----------------------+    +----------------------+   |
|   | Dashboard & KPIs  |    | Loan Assessment Form |    | XAI Analytics Center |   |
|   +-------------------+    +----------------------+    +----------------------+   |
|             |                         |                           |               |
|             +-------------------------+---------------------------+               |
|                                       | (Axios REST / JSON + Bearer JWT)          |
+---------------------------------------|-------------------------------------------+
                                        v
+-----------------------------------------------------------------------------------+
|                            BACKEND LAYER (FastAPI Engine)                         |
|   +-------------------+    +----------------------+    +----------------------+   |
|   |   Auth Router     |    |  Predictions Router  |    |    Reports Router    |   |
|   |  (JWT / Passlib)  |    |  (Inference + SHAP)  |    |  (ReportLab PDF Gen) |   |
|   +-------------------+    +----------------------+    +----------------------+   |
|             |                         |                           |               |
+-------------|-------------------------|---------------------------|---------------+
              v                         v                           v
+-----------------------+   +-----------------------+   +---------------------------+
|  SQLAlchemy Database  |   | Joblib ML Inference   |   |   ReportLab PDF Engine    |
| (PostgreSQL / SQLite) |   | (XGBoost + SHAP Expl) |   | (Binary Stream Generator) |
+-----------------------+   +-----------------------+   +---------------------------+
```

### Core Technologies
- **Frontend**: React 18, Vite, Tailwind CSS, React Router v6, Recharts, React Hook Form, Axios, Lucide Icons.
- **Backend Engine**: Python 3.11, FastAPI, Pydantic v2, uvicorn.
- **Database & ORM**: SQLAlchemy 2.0, Alembic Migrations, SQLite (local dev), PostgreSQL 15 (production Docker).
- **Security**: JWT (`python-jose`), BCrypt password hashing (`passlib`), CORS protection, Role-Based Access Control (RBAC).
- **Machine Learning**: Scikit-Learn, XGBoost, SHAP (`shap.TreeExplainer`), Joblib, Pandas, NumPy.
- **Reporting & Document Generation**: ReportLab (vector-based PDF layout engine with dynamic styling and SHAP tables).
- **DevOps**: Multi-stage Docker files, Docker Compose, Nginx reverse proxy.

---

## ⚡ REST API & Role-Based Authorization

The backend exposes fully documented REST endpoints secured by OAuth2 Bearer JWT headers.

| Endpoint Path | HTTP Method | Protected Role | Description |
| :--- | :---: | :---: | :--- |
| `/api/auth/login` | `POST` | Public | Authenticates credentials and issues access JWT token. |
| `/api/auth/register` | `POST` | **Admin Only** | Creates new staff accounts with assigned roles. |
| `/api/auth/refresh` | `POST` | Authenticated | Refreshes active JWT session token. |
| `/api/predictions/` | `POST` | Loan Officer / Admin | Evaluates loan profile, runs XGBoost + SHAP, and saves record. |
| `/api/predictions/` | `GET` | Loan Officer / Admin | Returns paginated, filterable history of past credit evaluations. |
| `/api/predictions/{id}` | `GET` | Loan Officer / Admin | Retrieves deep-dive prediction metadata and local SHAP arrays. |
| `/api/customers/` | `GET` / `POST` | Loan Officer / Admin | List or register borrower profile details. |
| `/api/customers/{id}` | `PUT` / `DELETE` | **Admin Only (Delete)** | Update or remove borrower records from system. |
| `/api/analytics/dashboard`| `GET` | Loan Officer / Admin | Aggregates system-wide KPI metrics, approval rates, and trends. |
| `/api/reports/{id}/pdf` | `GET` | Loan Officer / Admin | Streams dynamic, styled PDF credit evaluation report binary. |

---

## 📁 Repository Directory Layout

```text
MAIN PROJECT CREDIT/
│
├── ml/                              # Machine Learning Pipeline
│   ├── artifacts/                   # Serialized Champion Models & Metadata
│   │   ├── best_model.joblib        # Trained XGBoost champion classifier
│   │   ├── preprocessor.joblib      # Fitted scikit-learn ColumnTransformer
│   │   ├── shap_explainer.joblib    # Fitted SHAP TreeExplainer object
│   │   ├── shap_background.joblib   # Background sample for SHAP initialization
│   │   ├── feature_names.joblib     # Ordered feature column names
│   │   ├── global_importance.json   # Mean absolute SHAP global rankings
│   │   ├── model_comparison.json    # Complete LR vs RF vs XGB evaluation metrics
│   │   └── active_model.json        # Active model registry indicator
│   ├── credit_data.csv              # Synthetic credit dataset (~5,000+ records)
│   ├── generate_data.py             # Synthetic data generator script
│   ├── pipeline.py                  # Full end-to-end ML training & tuning script
│   ├── schema.json                  # Data schema validation definitions
│   └── requirements.txt             # ML-specific dependencies
│
├── backend/                         # FastAPI REST API Engine
│   ├── app/
│   │   ├── api/                     # API Routers (auth, customers, predictions, reports)
│   │   ├── core/                    # Security configurations, JWT settings, CORS
│   │   ├── db/                      # SQLAlchemy models & Alembic migrations
│   │   ├── ml_model/                # Runtime inference wrapper & SHAP calculator
│   │   ├── schemas/                 # Pydantic v2 request/response validation schemas
│   │   ├── utils/                   # ReportLab PDF generation helper utility
│   │   └── main.py                  # FastAPI application entry point & DB seeder
│   ├── alembic.ini                  # Alembic database migration configuration
│   ├── Dockerfile                   # Backend Python container definition
│   └── requirements.txt             # Backend dependencies
│
├── frontend/                        # React Vite Single Page Application (SPA)
│   ├── src/
│   │   ├── pages/                   # Login, Dashboard, LoanApplication, History, Reports
│   │   ├── components/              # Navigation, Sidebar, ProtectedRoute guards
│   │   ├── context/                 # AuthContext session manager
│   │   ├── App.jsx                  # Route definitions
│   │   ├── index.css                # Glassmorphism design tokens & tailwind rules
│   │   └── main.jsx                 # React root render
│   ├── tailwind.config.js           # Custom brand color palette & dark mode settings
│   ├── package.json                 # Node package configuration
│   └── Dockerfile                   # Nginx production serving container
│
├── docs/                            # Architectural Diagrams & Specifications
│   └── architecture.md              # Mermaid ERD and system sequence charts
│
├── Screenshots/                     # UI Demonstration Screenshots & Visuals
├── docker-compose.yml               # Multi-container orchestration (DB, API, Client)
├── requirements.txt                 # Combined root Python dependencies
├── .env.example                     # Environment variables configuration template
├── .gitignore                       # Root Git exclusion rules
└── README.md                        # Project documentation
```

---

## 🚀 Quickstart Guide (Local Development & Docker)

### Prerequisites
- **Python 3.10+**
- **Node.js 18+ & npm**
- **Git**

### Option A: Local Terminal Setup

#### 1. Setup Python Environment & Dependencies
Open your terminal in the root directory:
```bash
# Create and activate virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# Install root dependencies
pip install -r requirements.txt
```

#### 2. Generate Dataset & Train ML Models
Ensure all serialized artifacts are fresh by executing the machine learning pipeline:
```bash
# Step 1: Generate realistic synthetic dataset (credit_data.csv)
python ml/generate_data.py

# Step 2: Run preprocessing, GridSearchCV tuning, model evaluation, and SHAP export
python ml/pipeline.py
```
*Expected Output: Confirms best model selection (`XGBoost` with F1 `0.8139`) and exports all `.joblib` / `.json` files inside `ml/artifacts/`.*

#### 3. Start FastAPI Backend Server
Create a local `.env` file (copying `.env.example`) or proceed with defaults (SQLite fallback):
```bash
# Launch Uvicorn development server
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```
- **REST API URL**: `http://localhost:8000`
- **Interactive Swagger Documentation**: `http://localhost:8000/docs`

#### 4. Start React Frontend Dashboard
Open a separate terminal window and start the Vite client:
```bash
cd frontend
npm install
npm run dev
```
- **Dashboard Application URL**: `http://localhost:5173`

---

### Option B: Full-Stack Docker Compose Deployment
To run PostgreSQL, the FastAPI Backend, and the Nginx React Client inside containerized environments:

```bash
# Build images and start orchestration
docker-compose up --build -d
```
- **React Frontend**: `http://localhost`
- **FastAPI Backend**: `http://localhost:8000`
- **PostgreSQL Database**: `localhost:5432`

---

## 🔑 Default Authentication Credentials

On startup (`main.py`), the database automatically seeds two enterprise roles for immediate exploration:

| Account Role | Email Address | Password | Permissions & Access Level |
| :--- | :--- | :--- | :--- |
| **System Administrator** | `admin@bank.com` | `admin123` | Full administrative access, user registration, customer deletion, complete analytics. |
| **Loan Officer** | `officer@bank.com` | `officer123` | Credit evaluation submissions, prediction history, customer CRUD (read/update), PDF report downloads. |

---

## 👥 Contributors & License
Developed as an advanced enterprise AI & full-stack project demonstrating explainable machine learning in financial risk decisioning.
