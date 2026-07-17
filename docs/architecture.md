# System Architecture & Technical Specifications

This document outlines the software architecture, database design (ERD), UML relationships, and Machine Learning pipeline flow for the Credit Risk Scoring platform.

---

## 1. System Architecture Diagram

```mermaid
graph TD
    subgraph Client ["Frontend Client (React / Vite)"]
        UI["Web Dashboard UI"]
        AuthCtx["Auth Context (JWT State)"]
        Charts["Analytical Charts (Recharts)"]
    end

    subgraph API ["Backend API Gateway (FastAPI)"]
        Router["REST Router (CORS Middleware)"]
        Security["Auth & JWT Guard"]
        PDFGen["ReportLab PDF Generator"]
    end

    subgraph CoreML ["Machine Learning Layer (Scikit-Learn / XGBoost)"]
        Predictor["Inference Controller"]
        Pipeline["ML Pipeline Preprocessor"]
        SHAP["Local SHAP Explainer Engine"]
        Artifacts["Saved Models (.joblib)"]
    end

    subgraph Storage ["Database Layer (PostgreSQL / SQLite)"]
        SQL["SQLAlchemy ORM Engine"]
        DB[(SQL database)]
    end

    UI -->|HTTPS Request + JWT| Router
    Router --> Security
    Security --> SQL
    SQL --> DB
    
    Router -->|Feature Vector| Predictor
    Predictor --> Pipeline
    Pipeline --> Artifacts
    Artifacts --> SHAP
    SHAP -->|SHAP Values + Prediction| Predictor
    Predictor -->|JSON Response| Router
    
    Router --> PDFGen
    PDFGen -->|Compiled PDF Stream| UI
```

---

## 2. Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    USERS {
        int id PK
        string email UK
        string name
        string hashed_password
        string role
        boolean is_active
        datetime created_at
    }

    CUSTOMERS {
        int id PK
        string name
        int age
        string gender
        float annual_income
        string employment_type
        int years_of_employment
        int credit_score
        int existing_loans
        float debt_to_income_ratio
        datetime created_at
    }

    LOAN_APPLICATIONS {
        int id PK
        int customer_id FK
        float loan_amount
        int loan_duration_months
        string loan_purpose
        string prediction
        float probability_low
        float probability_medium
        float probability_high
        json shap_explanation
        int created_by_id FK
        datetime created_at
    }

    USERS ||--o{ LOAN_APPLICATIONS : "evaluates"
    CUSTOMERS ||--o{ LOAN_APPLICATIONS : "applies"
```

---

## 3. Machine Learning Pipeline Flow

```mermaid
graph TD
    Data[Raw CSV Credit Data] --> Clean[Data Cleaning & Imputation]
    Clean --> Split[Train-Test Stratified Split]
    
    subgraph Preprocessing ["Feature Engineering Pipeline"]
        Scale[StandardScaler for Numerical]
        OneHot[OneHotEncoder for Categorical]
    end
    
    Split --> Preprocessing
    
    subgraph Training ["Multi-Model Benchmarking"]
        LogReg[Logistic Regression]
        RF[Random Forest + GridSearchCV]
        XGB[XGBoost + GridSearchCV]
    end
    
    Preprocessing --> Training
    
    Training --> Eval[Benchmarking: Accuracy, F1, AUC]
    Eval --> Select[Select Best Model Pipeline]
    
    subgraph Export ["Artifact Serialization"]
        SaveModel[Save Best Model Pipeline]
        SaveSHAP[Save SHAP Explainer & Background]
        SaveMetrics[Save Performance JSON]
    end
    
    Select --> Export
```

---

## 4. REST API Documentation

### Authentication Router (`/api/v1/auth`)
* `POST /register`: Registers a new platform user. Takes `UserCreate` model.
* `POST /login`: Log in to retrieve JWT access tokens. Returns `Token` schema.
* `GET /me`: Returns details of the currently authenticated user session.

### Customer Router (`/api/v1/customers`)
* `GET /`: Lists all registered customer risk profiles. Supports searching by name.
* `POST /`: Registers a new customer financial profile.
* `GET /{id}`: Fetches details of a specific customer.
* `PUT /{id}`: Modifies an existing customer profile.
* `DELETE /{id}`: Deletes a customer. Restricted to user role: `Admin`.

### Prediction Router (`/api/v1/predictions`)
* `POST /evaluate`: Executes the credit risk model and SHAP calculation. Saves result to database.
* `GET /history`: Lists previous loan evaluations and predictions.
* `GET /{id}`: Retrieves specific loan application metrics.

### Analytics Router (`/api/v1/analytics`)
* `GET /dashboard`: Compiles high-level statistical counts, monthly trends, global SHAP feature importances, and model metrics comparison.

### Reports Router (`/api/v1/reports`)
* `GET /{id}/pdf`: Streams down a compiled PDF report with tabular metrics, badges, and SHAP factors.
