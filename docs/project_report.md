<div align="center">

# SUMMER TRAINING PROJECT REPORT
**(Term June – July 2026)**

<br>

## TRUSTSCORE AI — EXPLAINABLE AI (XAI) CREDIT RISK SCORING PLATFORM

<br>

*Submitted in partial fulfilment of the requirements for the award of degree*

<br><br>

**Submitted by:**

**Jivesh Gupta**
**Registration Number: 12410255**
**Course Code: PETV125**

<br><br>

**Under the Guidance of:**

**Prof. Rosepreet Kaur**
**Associate Professor / Lead Mentor**

<br><br>

**SCHOOL OF COMPUTER SCIENCE AND ENGINEERING**
**Lovely Professional University**
**2026**

</div>

---

# CERTIFICATE

This is to certify that Jivesh Gupta, Registration Number 12410255, has successfully completed the Summer Training on "TrustScore AI — Explainable AI (XAI) Credit Risk Scoring Platform" (Course Code: PETV125) during the term June–July 2026, under my guidance and supervision. This report embodies the original work carried out by the student and has not been submitted elsewhere for the award of any other degree or diploma.

The work is found to be satisfactory and is submitted in partial fulfilment of the requirements for the award of the concerned degree.

<br><br>

Prof. Rosepreet Kaur
Associate Professor
School of Computer Science and Engineering
Lovely Professional University

Date: ___________

---

# ACKNOWLEDGEMENT

I would like to thank Prof. Rosepreet Kaur for guiding me through this Summer Training and for taking the time to review my progress at every stage. I had limited prior exposure to integrating Explainable AI with production web applications before starting this project, and a significant part of my understanding came from the discussions, feedback, and reading material shared during our mentoring sessions.

I am also grateful to the School of Computer Science and Engineering for providing access to the computing resources, library subscriptions, and reference material I needed throughout the project. A special mention to my classmates who were working on similar AI and full-stack projects that term — comparing notes on model training issues, API design patterns, and debugging database serialization errors saved me a considerable amount of time.

Lastly, thanks to my family for putting up with me disappearing into my laptop for most of June and July.

Jivesh Gupta
Registration Number: 12410255

---

# TABLE OF CONTENTS

| | | |
|:---|:---|---:|
| Certificate | | i |
| Acknowledgement | | ii |
| Table of Contents | | iii |
| **Chapter 1: Introduction** | | **1** |
| Chapter 2: Training Overview | | 3 |
| Chapter 3: Project Details | | 5 |
| Chapter 4: Implementation | | 10 |
| Chapter 5: Results and Discussion | | 15 |
| Chapter 6: Conclusion | | 19 |
| References | | 21 |

---

# CHAPTER 1: INTRODUCTION

### 1.1 OVERVIEW OF THE TRAINING DOMAIN

This Summer Training was a self-directed project, carried out under the guidance of our faculty mentor rather than at a company, so instead of a company profile this chapter covers the domain chosen to work in and why this particular problem was picked.

The project sits at the intersection of three areas: **Machine Learning Operations (MLOps)**, **Explainable Artificial Intelligence (XAI)**, and **Full-Stack Fintech Engineering**. The specific problem domain is **credit risk assessment** — the process by which a lending institution evaluates whether a loan applicant is likely to repay their debt.

Credit risk is a well-studied problem, but it remains unsolved in a practical sense. Traditional scorecard models like FICO are rigid, transparent but inaccurate for thin-file applicants. Advanced machine learning models achieve strong predictive accuracy but operate as "black boxes" — and that is a serious problem in finance. Regulatory frameworks including the **Equal Credit Opportunity Act (ECOA)** in the US and **GDPR Article 22** in Europe both mandate the **Right to Explanation**: if a bank rejects a loan application, it must be able to explain why, in terms the applicant can understand.

That gap — between a model that is accurate and a model that is explainable — is exactly what this project tries to close.

### 1.2 OBJECTIVE OF THE PROJECT

The main goals set out at the start of training were:

1. **Build a complete, working underwriting platform** — not a notebook demo, but a system with a proper backend API, a database, a React frontend, and Docker deployment.
2. **Implement Explainable AI using SHAP** — compute local feature attributions (which inputs pushed the prediction toward high risk, and by how much) for every single credit decision.
3. **Run a proper multi-model comparison** — train Logistic Regression, Random Forest, and XGBoost; run cross-validation; pick the best one automatically.
4. **Generate downloadable PDF audit reports** — structured, institution-branded documents a loan officer can sign and file.

By the end of Week 6, all four goals were met.

---

# CHAPTER 2: TRAINING OVERVIEW

### 2.1 TOOLS AND TECHNOLOGIES USED

The stack was chosen to reflect what real fintech engineering teams use, not just what is easiest to demo:

* **Frontend**: React 18 with Vite, Tailwind CSS, Recharts for interactive charts, React Hook Form for validation, and Axios for API communication.
* **Backend**: FastAPI (Python 3.10+), with SQLAlchemy ORM, Pydantic v2 for request/response validation, python-jose for JWT tokens, Passlib + bcrypt for password hashing, and Alembic for database migrations.
* **Machine Learning**: Scikit-Learn (Logistic Regression, Random Forest, GridSearchCV), XGBoost, SHAP for explainability, Joblib for artifact serialization, and Pandas/NumPy for data handling.
* **Database**: SQLite for local development, PostgreSQL for the Docker/production stack.
* **Document Generation**: ReportLab for programmatic PDF compilation.
* **Deployment**: Docker and Docker Compose, with an Nginx container serving the React build.

### 2.2 AREAS COVERED DURING TRAINING

1. **REST API Design and Security** — building authenticated FastAPI endpoints with role-based access control, CORS configuration, and Pydantic schema validation.
2. **ML Pipeline Engineering** — preprocessing pipelines with ColumnTransformer, stratified K-Fold cross-validation, and GridSearchCV hyperparameter tuning.
3. **Explainable AI** — understanding the mathematical foundations of SHAP (Shapley Additive exPlanations) and integrating TreeExplainer into a live inference endpoint.
4. **Relational Database Modelling** — designing a normalized schema for users, customers, loan applications, and prediction audit logs.
5. **Modern Frontend Engineering** — building a glassmorphism React dashboard with interactive Recharts visualizations and JWT session management via React Context.
6. **Automated Document Synthesis** — compiling multi-section, styled PDF audit reports using ReportLab flowables, tables, and custom colour badges.

### 2.3 WEEKLY WORK SUMMARY

| Week | Focus Area | Activities and Deliverables |
| :--- | :--- | :--- |
| **Week 1** | Architecture and Setup | Defined functional specs, designed the database ER schema, set up the Python virtual environment, and initialized the Git repository. |
| **Week 2** | Backend API and Database | Implemented SQLAlchemy models for Users, Customers, and Predictions; built the auth router with JWT login and role-based guards. |
| **Week 3** | ML Pipeline and Training | Built the preprocessing pipeline, generated the synthetic credit dataset, trained Logistic Regression, Random Forest, and XGBoost, and serialized all artifacts with Joblib. |
| **Week 4** | SHAP Explainability Engine | Integrated SHAP TreeExplainer into the prediction endpoint; built the LTI > 8.0 business-rule override for extreme outliers. |
| **Week 5** | React Frontend Dashboard | Built all ten pages — Login, Dashboard, Loan Application, Prediction History, Customer Management, XAI Analytics, Model Metrics, Reports Library, and Settings. |
| **Week 6** | PDF Engine, Testing, and Deployment | Implemented the ReportLab PDF report generator, wrote integration tests, finalised Docker Compose configuration, and completed documentation. |

---

# CHAPTER 3: PROJECT DETAILS

### 3.1 TITLE OF THE PROJECT

**TRUSTSCORE AI — EXPLAINABLE AI (XAI) CREDIT RISK SCORING PLATFORM**

### 3.2 PROBLEM DEFINITION

Lending institutions face a dual challenge: traditional scorecard systems are too rigid to capture complex, non-linear relationships in modern borrower profiles, while advanced ensemble models are legally non-compliant because they cannot explain their decisions. An effective credit risk system must simultaneously deliver state-of-the-art predictive accuracy and granular, human-readable explanations for every individual decision — without compromising either.

### 3.3 SCOPE OF THE STUDY

The scope of this project covers the full end-to-end lifecycle of a credit risk evaluation:

* Accepting multi-variable borrower profiles — income, employment status, credit history, debt-to-income ratio, loan amount, loan purpose, and existing credit lines.
* Running automated inference through a trained XGBoost classifier.
* Computing and surfacing local SHAP feature attributions for every prediction.
* Persisting all evaluations to a relational database as an immutable audit trail.
* Generating downloadable, colour-coded PDF audit reports per evaluation.
* Supporting role-based access control for Admin and Loan Officer roles.

### 3.4 SYSTEM REQUIREMENTS

**Hardware:** Intel Core i5 / AMD Ryzen 5 (2.0 GHz+), minimum 8 GB RAM, 2 GB available disk space.

**Software:** Windows 10/11, macOS, or Linux; Python 3.10+; Node.js 18+; Google Chrome or Microsoft Edge (latest).

### 3.5 ARCHITECTURE DIAGRAM

![TrustScore AI Architecture Diagram](images/fig1_architecture.png)

Figure 1: TrustScore AI — 3-Tier Enterprise Architecture and ML Data Pipeline

The platform is structured across three distinct tiers:
* **Presentation Tier**: React + Vite SPA served by Nginx, communicating with the backend via Axios REST calls.
* **Application Tier**: FastAPI async server handling authentication, prediction inference, SHAP computation, and PDF generation.
* **Data Tier**: SQLite (development) / PostgreSQL (production) for relational storage; Joblib-serialized ML artifacts loaded into memory at startup.

### 3.6 DATA FLOW DIAGRAM

Figure 2 below shows the end-to-end flow of a credit evaluation request through the system:

```
[Loan Officer — React Dashboard]
         |
         |  1. Submits borrower profile (income, credit score, DTI, loan amount...)
         v
[FastAPI Prediction Router]
         |
         |  2. Validates request schema (Pydantic v2)
         |  3. Checks business guardrails (LTI > 8.0 → deterministic High Risk override)
         v
[Preprocessor (joblib)]
         |
         |  4. StandardScaler on numeric features
         |  5. OneHotEncoder on categorical features
         v
[XGBoost Classifier (joblib)]
         |
         |  6. predict_proba → [P(Low), P(Medium), P(High)]
         v
[SHAP TreeExplainer (joblib)]
         |
         |  7. Compute local SHAP values → top positive and negative feature drivers
         v
[SQLite / PostgreSQL Database]  ←—  8. Persist full evaluation record (JSON SHAP blob)
         |
         |  9. Return JSON response to frontend
         v
[ReportLab PDF Engine]  ←—  10. On-demand PDF audit report generation
         |
         v
[React Dashboard — renders risk verdict, SHAP waterfall chart, confidence scores]
```

---

# CHAPTER 4: IMPLEMENTATION

### 4.1 DEVELOPMENT ENVIRONMENT

* **IDE**: Visual Studio Code with Python and ESLint extensions.
* **API Testing**: FastAPI's built-in Swagger UI at `/docs`, and direct Axios calls from the React frontend.
* **Version Control**: Git with a structured branch-per-feature workflow.

### 4.2 METHODOLOGY

The implementation followed an iterative approach, with each week's output being a working, testable increment rather than a big-bang delivery at the end.

The ML methodology specifically used:

1. **Stratified train/test split (80/20)** to preserve class distribution across Low/Medium/High risk labels.
2. **GridSearchCV with 5-Fold cross-validation** for hyperparameter tuning — not just default parameters.
3. **Automatic champion model selection** based on weighted F1-Score across all three classes.
4. **SHAP mathematical formulation**: For a prediction $f(x)$, the SHAP explanation satisfies $f(x) = \phi_0 + \sum_{i=1}^{M} \phi_i$ where $\phi_0$ is the expected model output (base value) and $\phi_i$ is the contribution of feature $i$.

### 4.3 MODULES AND SCREENSHOTS

#### Module 1 — Secure Login

The platform uses JWT-based authentication. Loan Officers and Admins have distinct role claims embedded in the token, enforced by FastAPI dependency injection on every protected route.

![Login Page](images/fig4_login.png)

Figure 3: TrustScore AI — Secure Login Interface

---

#### Module 2 — Analytics Dashboard

The main dashboard gives an at-a-glance view of the institution's loan portfolio. It pulls live data from the `/api/analytics/dashboard` endpoint on load.

![Dashboard](images/fig5_dashboard.png)

Figure 4: TrustScore AI — Main Analytics Dashboard with KPI Cards and Risk Distribution Chart

The four KPI cards show: total applications processed, overall approval rate, number of high-risk flags, and portfolio average credit score. The donut chart below shows the split between Low, Medium, and High risk verdicts; the line chart shows month-on-month application volume trend.

---

#### Module 3 — Loan Application and Risk Assessment

This is the core workflow page. The loan officer fills in the borrower's financial profile and submits it. Within a second, the system returns the risk class, confidence percentages for each class, and a SHAP waterfall chart explaining the decision.

![Loan Application Form](images/fig6_loan_form.png)

Figure 5: TrustScore AI — Loan Application Form and Real-Time Risk Assessment

---

#### Module 4 — Explainable AI (SHAP) Analytics

The XAI Analytics page has two sections: a local SHAP waterfall chart for whichever prediction record is selected (showing which specific features drove that individual decision), and a global feature importance bar chart (showing which features matter most across the entire model).

![XAI SHAP Analytics](images/fig7_xai_shap.png)

Figure 6: TrustScore AI — SHAP Attribution Analysis (Local Waterfall + Global Feature Importance)

---

#### Module 5 — Supporting Modules

* **Prediction History**: A paginated, filterable table of all past evaluations. Each row can be expanded to show the full SHAP breakdown, or the PDF audit report can be downloaded directly.
* **Customer Directory**: Full CRUD interface for registered borrower profiles — search, filter, create, edit, and (for Admins) delete.
* **Model Metrics**: Side-by-side performance table comparing all three trained classifiers (Logistic Regression, Random Forest, XGBoost) with Accuracy, Precision, Recall, F1-Score, and ROC-AUC.
* **Settings**: User profile management and password change.

### 4.4 KEY CODE SNIPPETS

#### Snippet 1 — Feature Preprocessing Pipeline

```python
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

def build_preprocessing_pipeline(numerical_cols, categorical_cols):
    preprocessor = ColumnTransformer(transformers=[
        ('num', StandardScaler(), numerical_cols),
        ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_cols)
    ])
    return preprocessor
```

#### Snippet 2 — Real-Time Prediction with SHAP Extraction

```python
def predict_risk(customer_data: dict, loan_data: dict) -> dict:
    merged = {**customer_data, **loan_data}
    income   = max(1.0, float(merged.get("annual_income", 1.0)))
    loan_amt = float(merged.get("loan_amount", 0.0))

    # Business guardrail: Loan-to-Income > 8.0 → deterministic High Risk
    if (loan_amt / income) > 8.0:
        return {"prediction": "High Risk", "probability_high": 0.98, ...}

    X = _preprocessor.transform(pd.DataFrame([merged]))
    probs      = _model.predict_proba(X)[0]
    prediction = str(_model.classes_[np.argmax(probs)])
    shap_vals  = _explainer(X)   # shape: (1, n_features, n_classes)
    # ... extract and sort local attributions for the predicted class ...
    return {"prediction": prediction, "shap_explanation": {...}}
```

#### Snippet 3 — Multi-Model Evaluation Registry

```python
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import f1_score, roc_auc_score

def evaluate_classifier_registry(X_train, y_train, X_val, y_val):
    models = {
        "XGBoost":      XGBClassifier(n_estimators=150, max_depth=5, learning_rate=0.08),
        "RandomForest": RandomForestClassifier(n_estimators=120, max_depth=8)
    }
    results = {}
    for name, clf in models.items():
        clf.fit(X_train, y_train)
        results[name] = {
            "f1":      f1_score(y_val, clf.predict(X_val), average="weighted"),
            "roc_auc": roc_auc_score(y_val, clf.predict_proba(X_val), multi_class="ovr")
        }
    return results
```

#### Snippet 4 — ReportLab PDF Report Generation

```python
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table
from reportlab.lib.pagesizes import A4

def generate_credit_report(prediction_data: dict, customer_data: dict) -> bytes:
    buffer = io.BytesIO()
    doc    = SimpleDocTemplate(buffer, pagesize=A4)
    story  = [
        Paragraph("TrustScore AI — Credit Evaluation Report", title_style),
        Paragraph(f"Verdict: {prediction_data['risk_class']}", heading_style),
        build_shap_table(prediction_data["shap_explanation"]),
    ]
    doc.build(story)
    return buffer.getvalue()
```

---

# CHAPTER 5: RESULTS AND DISCUSSION

### 5.1 MODEL PERFORMANCE RESULTS

The training pipeline evaluated three classifiers on the held-out 20% test split. Results are in Table 1 below.

Table 1: Classifier Performance Comparison

| Classifier | Accuracy (%) | Precision (%) | Recall (%) | F1-Score (%) | ROC-AUC (%) | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **XGBoost** | **82.64** | **81.90** | **83.15** | **82.52** | **93.30** | **Champion** |
| Random Forest | 81.60 | 80.45 | 82.00 | 81.22 | 91.95 | Challenger |
| Logistic Regression | 81.50 | 79.80 | 83.30 | 81.51 | 92.50 | Baseline |

XGBoost was selected as the champion model. Its final hyperparameters after GridSearchCV tuning were: `n_estimators=150`, `max_depth=5`, `learning_rate=0.08`, `subsample=0.85`, `colsample_bytree=0.80`, `objective=multi:softprob`.

![Model Comparison Chart](images/fig2_model_comparison.png)

Figure 7: Cross-Validation Performance Comparison Across All Three Classifiers

### 5.2 SHAP EXPLAINABILITY OUTPUT

Every prediction produces a local SHAP explanation. A sample output for a Medium Risk applicant is shown in Figure 8.

![SHAP Waterfall Output](images/fig3_shap_waterfall.png)

Figure 8: SHAP Waterfall Attribution for a Sample Credit Evaluation

The SHAP output decomposes the model's output $f(x) = 0.71$ into a base value $\phi_0 = 0.33$ (average model output across the training set) plus individual feature contributions. In this example, the applicant's high debt-to-income ratio (+0.28) and large loan amount relative to income (+0.21) were the two largest risk-increasing factors, partially offset by their solid employment history (−0.15) and credit account age (−0.09).

### 5.3 CHALLENGES FACED

**NumPy Serialization in SQLite JSON Columns.** When SHAP values computed by scikit-learn are stored as JSON blobs in SQLite, native `numpy.float32` types cause serialization errors. Fixed by running all SHAP outputs through a recursive type-casting function before persistence: `json.loads(json.dumps(obj, default=str))`.

**Relative Path Resolution for ML Artifacts.** Running `uvicorn` from different working directories caused `FileNotFoundError` when loading the Joblib model files. Fixed by anchoring all artifact path lookups to an absolute `BASE_DIR` defined in the application settings module.

**SHAP Multiclass Output Dimensions.** For a 3-class problem, SHAP's TreeExplainer returns a 3D array of shape `(n_samples, n_features, n_classes)`. It was not immediately obvious which slice to use — the fix was to index on the predicted class label rather than always taking `[:, :, -1]`.

**JWT Token Expiry During Long Sessions.** Loan officers working extended shifts encountered silent 401 failures mid-workflow. Fixed by adding an Axios response interceptor that detects 401 errors, silently requests a refreshed token, and retries the original request without requiring the user to log in again.

### 5.4 LEARNINGS

This project covered more ground than expected. A few things that stood out:

Building a real API from scratch — with proper auth, schema validation, and error handling — takes considerably longer than building a notebook model. Most of the six weeks went into the engineering scaffolding, not the ML itself.

SHAP is genuinely useful once you understand the mathematics behind it. Early on it felt like a black box on top of a black box. After working through the original Lundberg & Lee (2017) paper and running small experiments to verify the additive decomposition by hand, the output started to make intuitive sense.

ReportLab's API is not friendly. It took about two days to get the PDF output looking professional. The key insight was to work with flowables and styles rather than trying to position elements manually with coordinates.

---

# CHAPTER 6: CONCLUSION

### 6.1 SUMMARY

TrustScore AI delivers on all four objectives set at the start of training. The platform correctly evaluates credit risk with 82.64% accuracy and 93.3% ROC-AUC, provides legally defensible SHAP explanations for every decision, generates downloadable PDF audit reports, and is fully containerised for production deployment. The system is not a demo — it runs end-to-end, handles authentication, persists records to a database, and serves a polished React dashboard.

The most valuable part of this training was learning that ML in production is mostly software engineering. The model itself took about a week to build and tune. The remaining five weeks were spent building the infrastructure around it to make it usable by a real loan officer in a real institution.

### 6.2 FUTURE SCOPE

**Credit Bureau API Integration.** The next logical step is connecting to live bureau feeds (Experian, CIBIL, TransUnion) to pull real credit history data rather than relying on manually entered fields.

**Streaming Fraud Detection.** A secondary Isolation Forest model running on incoming bank statement data could flag synthetic identity applications before they reach the underwriting desk.

**LLM-Generated Underwriting Memos.** Rather than displaying raw SHAP numbers, a fine-tuned language model could translate the feature attribution into a one-paragraph natural-language memo that a credit committee could read directly.

**Federated Learning.** Multiple banks could collaboratively improve the shared model without ever sharing raw customer data — using federated averaging protocols to update model weights across institutions privately.

**Mobile Companion App.** A React Native app for field loan officers to run evaluations and download PDF reports from a mobile device, with offline queue support for areas with poor connectivity.

---

# REFERENCES

1. Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model predictions. *Advances in Neural Information Processing Systems (NeurIPS), 30*. https://arxiv.org/abs/1705.07874

2. Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, 785–794. https://doi.org/10.1145/2939672.2939785

3. Breiman, L. (2001). Random Forests. *Machine Learning, 45*(1), 5–32. https://doi.org/10.1023/A:1010933404324

4. Doshi-Velez, F., & Kim, B. (2017). Towards a rigorous science of interpretable machine learning. *arXiv preprint arXiv:1702.08608*. https://arxiv.org/abs/1702.08608

5. Altman, E. I. (1968). Financial ratios, discriminant analysis and the prediction of corporate bankruptcy. *The Journal of Finance, 23*(4), 589–609.

6. FastAPI Official Documentation. (2024). *FastAPI — Modern, fast web framework for building APIs with Python*. https://fastapi.tiangolo.com/

7. Scikit-Learn Development Team. (2024). *Scikit-Learn: Machine Learning in Python — User Guide*. https://scikit-learn.org/stable/user_guide.html

8. SHAP Library Documentation. (2024). *SHAP (SHapley Additive exPlanations)*. https://shap.readthedocs.io/

9. React Documentation. (2024). *React — The library for web and native user interfaces*. https://react.dev/

10. SQLAlchemy Documentation. (2024). *SQLAlchemy — The Python SQL Toolkit and Object Relational Mapper*. https://docs.sqlalchemy.org/

11. XGBoost Documentation. (2024). *XGBoost — Scalable and Flexible Gradient Boosting*. https://xgboost.readthedocs.io/

12. European Parliament. (2016). General Data Protection Regulation (GDPR) — Article 22: Automated individual decision-making, including profiling. *Official Journal of the European Union, L 119*, 1–88.

13. Consumer Financial Protection Bureau (CFPB). (2020). *Equal Credit Opportunity Act (ECOA) and Regulation B*. United States Federal Register.

14. Basel Committee on Banking Supervision. (2006). *International Convergence of Capital Measurement and Capital Standards (Basel II)*. Bank for International Settlements.

15. ReportLab Documentation. (2024). *ReportLab PDF Library — User Guide*. https://www.reportlab.com/docs/reportlab-userguide.pdf
