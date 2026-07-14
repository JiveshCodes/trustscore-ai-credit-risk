import io
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_credit_report_pdf(
    application, 
    customer, 
    user_name: str, 
    lender_name: str = "TrustScore AI Bank", 
    lender_type: str = "Retail Bank"
) -> io.BytesIO:
    """Generate a premium-style credit risk evaluation PDF report using ReportLab."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    
    styles = getSampleStyleSheet()
    
    # Custom Styles for Premium Appearance
    title_style = ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=24,
        leading=28,
        textColor=colors.HexColor("#0F172A"), # Dark Slate
        alignment=0, # Left-aligned
        spaceAfter=15
    )
    
    h1_style = ParagraphStyle(
        name="SectionHeader",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#1E293B"),
        spaceBefore=10,
        spaceAfter=10,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        name="ReportBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#334155")
    )
    
    bold_body_style = ParagraphStyle(
        name="ReportBodyBold",
        parent=body_style,
        fontName="Helvetica-Bold"
    )
    
    # Define colors based on risk prediction
    prediction_display = application.prediction if application.prediction else "Unknown"
    risk_color = "#10B981"  # Emerald Green for Low Risk
    if prediction_display == "Pending":
        risk_color = "#94A3B8"  # Slate Gray for Pending
    elif prediction_display == "Medium Risk":
        risk_color = "#F59E0B"  # Amber Yellow
    elif prediction_display == "High Risk":
        risk_color = "#EF4444"  # Rose Red
        
    risk_badge_style = ParagraphStyle(
        name="RiskBadge",
        parent=bold_body_style,
        fontName="Helvetica-Bold",
        fontSize=11,
        textColor=colors.HexColor(risk_color)
    )

    story = []
    
    # 1. Header Banner
    story.append(Paragraph(f"<font size='11' color='#64748B'><b>{lender_name.upper()} ({lender_type.upper()})</b></font>", h1_style))
    story.append(Paragraph("AI-POWERED CREDIT RISK EVALUATION SHEET", title_style))
    story.append(Paragraph(f"Generated on: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')} | Underwriter: {user_name}", body_style))
    story.append(Spacer(1, 10))
    
    # Divider line
    divider = Table([[""]], colWidths=[530], rowHeights=[1.5])
    divider.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(divider)
    story.append(Spacer(1, 15))
    
    # 2. Risk Assessment Summary Panel (Badge Card)
    summary_data = [
        [
            Paragraph("APPLICATION RISK RATING", bold_body_style),
            Paragraph("CONFIDENCE PROBABILITIES", bold_body_style)
        ],
        [
            Paragraph(f"<font size='18' color='{risk_color}'><b>{prediction_display.upper()}</b></font>", risk_badge_style),
            Paragraph(
                f"Low Risk: {(application.probability_low or 0.0):.1%}<br/>"
                f"Medium Risk: {(application.probability_medium or 0.0):.1%}<br/>"
                f"High Risk: {(application.probability_high or 0.0):.1%}"
                if prediction_display != "Pending"
                else "<i>Evaluation still in progress. Check back shortly.</i>",
                body_style
            )
        ]
    ]
    summary_table = Table(summary_data, colWidths=[265, 265])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F8FAFC")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#E2E8F0")),
        ('PADDING', (0,0), (-1,-1), 12),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (1,0), 4),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 20))
    
    # 3. Applicant Demographics & Financial Profile
    story.append(Paragraph("Applicant Demographics & Financial Profile", h1_style))
    
    applicant_details = [
        [Paragraph("Full Name", bold_body_style), Paragraph(customer.name, body_style), 
         Paragraph("Age / Gender", bold_body_style), Paragraph(f"{customer.age} / {customer.gender}", body_style)],
        
        [Paragraph("Annual Income", bold_body_style), Paragraph(f"${(customer.annual_income or 0.0):,.2f}", body_style), 
         Paragraph("Employment Type", bold_body_style), Paragraph(customer.employment_type or "Unknown", body_style)],
        
        [Paragraph("Years Employed", bold_body_style), Paragraph(f"{customer.years_of_employment or 0} years", body_style), 
         Paragraph("Credit Score", bold_body_style), Paragraph(str(customer.credit_score or 0), body_style)],
        
        [Paragraph("Existing Loans", bold_body_style), Paragraph(str(customer.existing_loans or 0), body_style), 
         Paragraph("Debt-to-Income (DTI)", bold_body_style), Paragraph(f"{(customer.debt_to_income_ratio or 0.0):.1%}", body_style)],
    ]
    
    details_table = Table(applicant_details, colWidths=[120, 145, 120, 145])
    details_table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.white, colors.HexColor("#F8FAFC")]),
        ('PADDING', (0,0), (-1,-1), 6),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(details_table)
    story.append(Spacer(1, 20))
    
    # 4. Loan Details Requested
    story.append(Paragraph("Loan Application details", h1_style))
    loan_details = [
        [Paragraph("Loan Request Amount", bold_body_style), Paragraph(f"${(application.loan_amount or 0.0):,.2f}", body_style)],
        [Paragraph("Loan Term / Duration", bold_body_style), Paragraph(f"{application.loan_duration_months or 0} Months", body_style)],
        [Paragraph("Stated Loan Purpose", bold_body_style), Paragraph(application.loan_purpose or "General", body_style)],
    ]
    loan_table = Table(loan_details, colWidths=[170, 360])
    loan_table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.white, colors.HexColor("#F8FAFC")]),
        ('PADDING', (0,0), (-1,-1), 6),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(loan_table)
    story.append(Spacer(1, 20))
    
    # 5. Explainable AI - SHAP Contribution Factors
    story.append(Paragraph("Explainable AI (XAI) Attribution analysis", h1_style))
    story.append(Paragraph(
        "Below are the primary factors loaded from SHAP (SHapley Additive exPlanations). "
        "These elements indicate which features pushed the model's prediction score towards or away from the risk profile.",
        body_style
    ))
    story.append(Spacer(1, 10))
    
    # Extract factors from shap_explanation
    shap_exp = application.shap_explanation
    
    if shap_exp and ("positive_factors" in shap_exp or "negative_factors" in shap_exp):
        pos_list = shap_exp.get("positive_factors", [])
        neg_list = shap_exp.get("negative_factors", [])
        
        # We will build a table showing the factors
        factor_rows = [[
            Paragraph("Factor / Feature Name", bold_body_style),
            Paragraph("Impact Direction", bold_body_style),
            Paragraph("Feature Value", bold_body_style),
            Paragraph("SHAP Weight", bold_body_style)
        ]]
        
        # Add top positive factors
        for f in pos_list[:3]:
            factor_rows.append([
                Paragraph(f.get("display_name", f.get("feature", "Factor")), body_style),
                Paragraph("<font color='#EF4444'><b>Pushes Risk Up</b></font>", body_style),
                Paragraph(str(f.get("feature_value", "")), body_style),
                Paragraph(f"{(f.get('shap_value') or 0.0):.4f}", body_style)
            ])
            
        # Add top negative factors
        for f in neg_list[:3]:
            factor_rows.append([
                Paragraph(f.get("display_name", f.get("feature", "Factor")), body_style),
                Paragraph("<font color='#10B981'><b>Pushes Risk Down</b></font>", body_style),
                Paragraph(str(f.get("feature_value", "")), body_style),
                Paragraph(f"{(f.get('shap_value') or 0.0):.4f}", body_style)
            ])
            
        factors_table = Table(factor_rows, colWidths=[170, 140, 110, 110])
        factors_table.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#F1F5F9")),
            ('PADDING', (0,0), (-1,-1), 6),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        story.append(factors_table)
    else:
        story.append(Paragraph("<i>SHAP Attribution breakdown not available for this record.</i>", body_style))
        
    story.append(Spacer(1, 35))
    
    # 6. Signatures and Disclaimers
    story.append(Paragraph("Sign-off & Decision", h1_style))
    story.append(Spacer(1, 10))
    
    sig_data = [
        [
            Paragraph("_____________________________<br/><b>Loan Officer Signature</b>", body_style),
            Paragraph("_____________________________<br/><b>Risk Auditor Signature</b>", body_style)
        ],
        [
            Paragraph("Date: ________________________", body_style),
            Paragraph("Date: ________________________", body_style)
        ]
    ]
    sig_table = Table(sig_data, colWidths=[265, 265])
    sig_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 15),
    ]))
    story.append(sig_table)
    
    doc.build(story)
    buffer.seek(0)
    return buffer
