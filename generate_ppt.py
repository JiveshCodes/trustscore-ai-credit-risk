import sys
import os

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
except ImportError:
    print("matplotlib not found. Installing...")

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN
    from pptx.enum.shapes import MSO_SHAPE
except ImportError:
    print("python-pptx not found. Please make sure it is installed.")
    sys.exit(1)

def generate_graphs(output_dir):
    """Generate 4 high-resolution, professional PNG charts to embed in the PowerPoint presentation."""
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
    
    # Executive Color Palette
    NAVY = '#0F172A'
    SLATE = '#334155'
    EMERALD = '#059669'
    SAPPHIRE = '#2563EB'
    AMBER = '#D97706'
    
    # 1. Model Accuracy & F1-Score Comparison Bar Chart
    fig, ax = plt.subplots(figsize=(6.5, 4.2), dpi=300)
    models = ['Logistic\nRegression', 'Random\nForest', 'XGBoost\n(Champion)']
    accuracies = [79.1, 79.2, 81.3]
    f1_scores = [79.2, 79.3, 81.4]
    
    x = np.arange(len(models))
    width = 0.35

    rects1 = ax.bar(x - width/2, accuracies, width, label='Accuracy (%)', color=SAPPHIRE, edgecolor='white', linewidth=1.5)
    rects2 = ax.bar(x + width/2, f1_scores, width, label='F1-Score (%)', color=EMERALD, edgecolor='white', linewidth=1.5)

    ax.set_ylabel('Performance Score (%)', fontsize=11, fontweight='bold', color=NAVY)
    ax.set_title('Model Performance Benchmark (Real Metrics)', fontsize=13, fontweight='bold', color=NAVY, pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels(models, fontsize=10, fontweight='bold', color=NAVY)
    ax.set_ylim(70, 86)
    ax.legend(frameon=True, facecolor='white', edgecolor='#CBD5E1', fontsize=10)
    
    for rect in rects1 + rects2:
        height = rect.get_height()
        ax.annotate(f'{height:.1f}%',
                    xy=(rect.get_x() + rect.get_width() / 2, height),
                    xytext=(0, 4),
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=9, fontweight='bold', color=NAVY)

    plt.tight_layout()
    chart1_path = os.path.join(output_dir, "chart_models.png")
    fig.savefig(chart1_path, dpi=300, bbox_inches='tight', transparent=True)
    plt.close(fig)

    # 2. ROC-AUC Comparison Bar Chart
    fig, ax = plt.subplots(figsize=(6.0, 4.0), dpi=300)
    roc_aucs = [0.925, 0.910, 0.931]
    bars = ax.bar(models, roc_aucs, color=[SLATE, SLATE, SAPPHIRE], width=0.5, edgecolor='white', linewidth=1.5)
    
    ax.set_ylabel('ROC-AUC Score (out of 1.0)', fontsize=11, fontweight='bold', color=NAVY)
    ax.set_title('ROC-AUC Discrimination Power', fontsize=13, fontweight='bold', color=NAVY, pad=15)
    ax.set_ylim(0.80, 1.00)
    
    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'{height:.3f}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 4),
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=10, fontweight='bold', color=NAVY)

    plt.tight_layout()
    chart2_path = os.path.join(output_dir, "chart_roc.png")
    fig.savefig(chart2_path, dpi=300, bbox_inches='tight', transparent=True)
    plt.close(fig)

    # 3. SHAP Top Feature Importance Horizontal Bar Chart
    fig, ax = plt.subplots(figsize=(6.5, 4.2), dpi=300)
    features = [
        'Credit Score',
        'Existing Loans',
        'Debt-to-Income (DTI)',
        'Years Employed',
        'Loan Amount',
        'Annual Income'
    ]
    importance = [17.9, 9.4, 9.1, 4.6, 2.9, 2.1]
    features.reverse()
    importance.reverse()

    bars = ax.barh(features, importance, color=EMERALD, edgecolor='white', height=0.6, linewidth=1.2)
    bars[-1].set_color(SAPPHIRE) # Highlight Credit Score

    ax.set_xlabel('Mean Absolute SHAP Value Impact (%)', fontsize=11, fontweight='bold', color=NAVY)
    ax.set_title('Top Drivers of Credit Risk (Explainable AI)', fontsize=13, fontweight='bold', color=NAVY, pad=15)
    ax.set_xlim(0, 21)
    
    for bar in bars:
        width = bar.get_width()
        ax.annotate(f'+{width:.1f}%',
                    xy=(width, bar.get_y() + bar.get_height() / 2),
                    xytext=(6, 0),
                    textcoords="offset points",
                    ha='left', va='center', fontsize=9, fontweight='bold', color=NAVY)

    plt.tight_layout()
    chart3_path = os.path.join(output_dir, "chart_shap.png")
    fig.savefig(chart3_path, dpi=300, bbox_inches='tight', transparent=True)
    plt.close(fig)

    # 4. Risk Distribution Chart
    fig, ax = plt.subplots(figsize=(5.5, 4.0), dpi=300)
    labels = ['Low Risk\n(Approved)', 'Medium Risk\n(Review)', 'High Risk\n(Rejected)']
    sizes = [33.4, 45.2, 21.4]
    colors = ['#10B981', '#3B82F6', '#EF4444']
    
    wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%',
                                      startangle=140, colors=colors, 
                                      wedgeprops=dict(width=0.45, edgecolor='white', linewidth=2.5))
    
    for text in texts:
        text.set_fontsize(10)
        text.set_fontweight('bold')
        text.set_color(NAVY)
    for autotext in autotexts:
        autotext.set_fontsize(10)
        autotext.set_fontweight('bold')
        autotext.set_color('white')

    ax.set_title('Dataset Applicant Risk Segmentation', fontsize=13, fontweight='bold', color=NAVY, pad=15)
    plt.tight_layout()
    chart4_path = os.path.join(output_dir, "chart_risk.png")
    fig.savefig(chart4_path, dpi=300, bbox_inches='tight', transparent=True)
    plt.close(fig)

    return chart1_path, chart2_path, chart3_path, chart4_path

def create_presentation():
    output_dir = "g:\\Jivesh data transfer\\SEM 4.5 Summer PEP\\Evening\\MAIN PROJECT CREDIT"
    print("Generating 4 chart images...")
    chart1_path, chart2_path, chart3_path, chart4_path = generate_graphs(output_dir)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Executive Color Scheme Tokens
    NAVY = RGBColor(15, 23, 42)        # #0F172A Primary Dark Header & Backgrounds
    SLATE_DARK = RGBColor(30, 41, 59)  # #1E293B Card headers / Sub-dark
    SLATE_MID = RGBColor(100, 116, 139)# #64748B Subtitles & footers
    EMERALD = RGBColor(5, 150, 105)    # #059669 High-trust banking accent
    SAPPHIRE = RGBColor(37, 99, 235)   # #2563EB Tech precision blue
    WHITE = RGBColor(255, 255, 255)
    LIGHT_BG = RGBColor(248, 250, 252) # #F8FAFC Subtle background contrast
    CARD_BORDER = RGBColor(203, 213, 225)# #CBD5E1 Refined card border
    ACCENT_CARD = RGBColor(239, 246, 255) # Soft sapphire tint for important cards

    def add_bg_rect(slide, color, left=0, top=0, width=13.333, height=7.5):
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        shape.line.fill.background()
        return shape

    def add_card(slide, left, top, width, height, bg_color=LIGHT_BG, border_color=CARD_BORDER):
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        shape.fill.solid()
        shape.fill.fore_color.rgb = bg_color
        if border_color:
            shape.line.color.rgb = border_color
            shape.line.width = Pt(1.5)
        else:
            shape.line.fill.background()
        return shape

    def add_header(slide, title_text, category="TRUSTSCORE AI — PRESENTED BY JIVESH GUPTA"):
        add_bg_rect(slide, NAVY, 0, 0, 13.333, 1.1)
        add_bg_rect(slide, SAPPHIRE, 0, 1.1, 13.333, 0.05)
        
        txBox = slide.shapes.add_textbox(Inches(0.6), Inches(0.12), Inches(12), Inches(0.3))
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = category.upper()
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = EMERALD
        p.font.name = "Arial"

        txBox2 = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12), Inches(0.65))
        tf2 = txBox2.text_frame
        tf2.word_wrap = True
        p2 = tf2.paragraphs[0]
        p2.text = title_text
        p2.font.size = Pt(25)
        p2.font.bold = True
        p2.font.color.rgb = WHITE
        p2.font.name = "Arial"

    def add_footer(slide, current_slide=1, total_slides=16):
        txBox = slide.shapes.add_textbox(Inches(0.6), Inches(7.05), Inches(12.133), Inches(0.35))
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = f"TrustScore AI: Enterprise Credit Risk Platform | Developed & Presented By Jivesh Gupta | Slide {current_slide} of {total_slides}"
        p.font.size = Pt(10)
        p.font.color.rgb = SLATE_MID
        p.font.name = "Arial"

    # =========================================================================
    # SLIDE 1: Title Slide (By Jivesh Gupta)
    # =========================================================================
    slide1 = prs.slides.add_slide(blank_layout)
    add_bg_rect(slide1, NAVY)
    
    add_card(slide1, 0.8, 0.9, 11.733, 5.7, bg_color=SLATE_DARK, border_color=SAPPHIRE)
    
    tx = slide1.shapes.add_textbox(Inches(1.5), Inches(1.4), Inches(10.333), Inches(4.7))
    tf = tx.text_frame
    tf.word_wrap = True
    
    p0 = tf.paragraphs[0]
    p0.text = "TRUSTSCORE AI"
    p0.font.size = Pt(54)
    p0.font.bold = True
    p0.font.color.rgb = WHITE
    p0.alignment = PP_ALIGN.CENTER
    
    p1 = tf.add_paragraph()
    p1.text = "Enterprise Credit Risk Scoring Platform with Explainable AI (XAI)"
    p1.font.size = Pt(22)
    p1.font.color.rgb = EMERALD
    p1.alignment = PP_ALIGN.CENTER
    p1.space_before = Pt(12)
    
    p2 = tf.add_paragraph()
    p2.text = "PRESENTED BY JIVESH GUPTA"
    p2.font.size = Pt(28)
    p2.font.bold = True
    p2.font.color.rgb = SAPPHIRE
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(38)

    p3 = tf.add_paragraph()
    p3.text = "Full-Stack Enterprise AI Architecture | React + FastAPI + Docker + SHAP"
    p3.font.size = Pt(15)
    p3.font.color.rgb = LIGHT_BG
    p3.alignment = PP_ALIGN.CENTER
    p3.space_before = Pt(28)

    p4 = tf.add_paragraph()
    p4.text = "University Project Defense & Technical Demonstration"
    p4.font.size = Pt(14)
    p4.font.color.rgb = SLATE_MID
    p4.alignment = PP_ALIGN.CENTER
    p4.space_before = Pt(12)

    # =========================================================================
    # SLIDE 2: Executive Summary & Project Vision
    # =========================================================================
    slide2 = prs.slides.add_slide(blank_layout)
    add_header(slide2, "Executive Summary & Project Vision")
    add_footer(slide2, 2)

    add_card(slide2, 0.6, 1.6, 12.133, 1.2, bg_color=ACCENT_CARD, border_color=SAPPHIRE)
    tx = slide2.shapes.add_textbox(Inches(0.9), Inches(1.75), Inches(11.5), Inches(0.9))
    tf = tx.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Core Vision: Bridging AI Predictive Power with Banking Transparency"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = NAVY
    p2 = tf.add_paragraph()
    p2.text = "TrustScore AI transforms traditional credit underwriting into a fast, highly accurate, and mathematically explainable process, ensuring that every approval or rejection is verifiable and compliant."
    p2.font.size = Pt(14)
    p2.font.color.rgb = SLATE_DARK
    p2.space_before = Pt(6)

    cards_s2 = [
        ("The Challenge in FinTech", "Modern deep learning and ensemble algorithms achieve high classification accuracy in credit prediction, but operate as opaque black boxes, violating banking regulatory standards."),
        ("Our Technological Leap", "By integrating game-theoretic SHAP (SHapley Additive exPlanations) directly into our FastAPI inference engine, we provide instant feature attribution for every borrower."),
        ("Production-Ready Delivery", "Unlike theoretical Jupyter notebook projects, TrustScore AI is delivered as a containerized, role-secured, multi-module web application with instant PDF report generation.")
    ]
    for i, (title, desc) in enumerate(cards_s2):
        add_card(slide2, 0.6 + i*4.15, 3.1, 3.9, 3.6, bg_color=WHITE, border_color=CARD_BORDER)
        add_bg_rect(slide2, NAVY if i!=1 else EMERALD, 0.6 + i*4.15, 3.1, 3.9, 0.65)
        
        tx_h = slide2.shapes.add_textbox(Inches(0.7 + i*4.15), Inches(3.2), Inches(3.7), Inches(0.5))
        tx_h.text_frame.word_wrap = True
        p_h = tx_h.text_frame.paragraphs[0]
        p_h.text = title
        p_h.font.size = Pt(15)
        p_h.font.bold = True
        p_h.font.color.rgb = WHITE
        p_h.alignment = PP_ALIGN.CENTER
        
        tx_b = slide2.shapes.add_textbox(Inches(0.8 + i*4.15), Inches(3.9), Inches(3.5), Inches(2.6))
        tx_b.text_frame.word_wrap = True
        p_b = tx_b.text_frame.paragraphs[0]
        p_b.text = desc
        p_b.font.size = Pt(14)
        p_b.font.color.rgb = SLATE_DARK

    # =========================================================================
    # SLIDE 3: The Banking Dilemma: AI Black Boxes vs Traditional Rules
    # =========================================================================
    slide3 = prs.slides.add_slide(blank_layout)
    add_header(slide3, "The Banking Dilemma: Why Explainability is Mandatory")
    add_footer(slide3, 3)

    cols_s3 = [
        ("Traditional Rule-Based Underwriting", ["Slow manual application processing (days to weeks)", "Subjective bias depending on individual loan officers", "Rigid cutoff score thresholds causing unfair rejections", "High operational underwriting expense per loan"], SLATE_DARK),
        ("Opaque AI / Black-Box Deep Learning", ["High predictive accuracy but zero human transparency", "Cannot answer: 'Why specifically was I rejected?'", "Fails stringent banking regulatory compliance audits", "Hidden biases inside training datasets go undetected"], NAVY),
        ("TrustScore AI Solution ⭐", ["Multiclass XGBoost model reaching 81.3% accuracy", "Real-time SHAP Waterfall explanations per applicant", "Turn-key audit compliance with automated PDF export", "Sub-second evaluation (150ms) with zero guesswork"], EMERALD)
    ]
    for i, (title, bullets, color) in enumerate(cols_s3):
        add_card(slide3, 0.6 + i*4.15, 1.6, 3.9, 5.1, bg_color=WHITE, border_color=color)
        add_bg_rect(slide3, color, 0.6 + i*4.15, 1.6, 3.9, 0.75)
        
        tx_h = slide3.shapes.add_textbox(Inches(0.7 + i*4.15), Inches(1.75), Inches(3.7), Inches(0.6))
        tx_h.text_frame.word_wrap = True
        p_h = tx_h.text_frame.paragraphs[0]
        p_h.text = title
        p_h.font.size = Pt(15)
        p_h.font.bold = True
        p_h.font.color.rgb = WHITE
        p_h.alignment = PP_ALIGN.CENTER
        
        tx_b = slide3.shapes.add_textbox(Inches(0.8 + i*4.15), Inches(2.6), Inches(3.5), Inches(3.9))
        tf_b = tx_b.text_frame
        tf_b.word_wrap = True
        for idx, item in enumerate(bullets):
            p_i = tf_b.paragraphs[0] if idx == 0 else tf_b.add_paragraph()
            p_i.text = ("✔ " if i==2 else "❌ ") + item
            p_i.font.size = Pt(13)
            p_i.font.color.rgb = SLATE_DARK
            if idx > 0: p_i.space_before = Pt(14)

    # =========================================================================
    # SLIDE 4: Detailed Comparison: Traditional vs. Black-Box AI vs. TrustScore AI
    # =========================================================================
    slide4_table = prs.slides.add_slide(blank_layout)
    add_header(slide4_table, "Detailed Comparison: Traditional vs. Black-Box AI vs. TrustScore AI")
    add_footer(slide4_table, 4)

    add_card(slide4_table, 0.45, 1.4, 12.433, 5.5, bg_color=WHITE, border_color=CARD_BORDER)

    t_comp_shape = slide4_table.shapes.add_table(6, 4, Inches(0.55), Inches(1.5), Inches(12.233), Inches(5.3))
    t_comp = t_comp_shape.table
    t_comp.columns[0].width = Inches(2.1)
    t_comp.columns[1].width = Inches(3.1)
    t_comp.columns[2].width = Inches(3.2)
    t_comp.columns[3].width = Inches(3.833)

    headers_s4 = [
        "Feature / Aspect",
        "1. Traditional Scorecards\n(e.g., FICO / Excel Rules) (No AI)",
        "2. Standard Machine Learning\n(Black-Box AI)",
        "🌟 3. Our Platform: TrustScore AI\n(Explainable AI + Guardrails)"
    ]
    for col_idx, text in enumerate(headers_s4):
        cell = t_comp.cell(0, col_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = EMERALD if col_idx == 3 else NAVY
        cell.margin_top = Pt(8)
        cell.margin_bottom = Pt(8)
        cell.margin_left = Pt(8)
        cell.margin_right = Pt(8)
        tf_c = cell.text_frame
        tf_c.word_wrap = True
        p = tf_c.paragraphs[0]
        p.text = text
        p.font.bold = True
        p.font.size = Pt(12.5)
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER

    data_s4 = [
        [
            "How it Works",
            "Rigid manual rules & basic linear math formulas.",
            "Complex neural networks or tree ensembles (XGBoost/Random Forest).",
            ["High-accuracy ", "XGBoost model coupled with SHAP TreeExplainer", "."]
        ],
        [
            "Accuracy &\nFlexibility",
            ["Low accuracy. ", "Struggles with \"thin-file\" young applicants or complex, non-linear financial patterns."],
            ["High accuracy. ", "Captures complex relationships between income, debt, and credit history very well."],
            ["High accuracy (82.64%). ", "Captures deep non-linear patterns across all features."]
        ],
        [
            "Explainability /\nTransparency",
            ["High. ", "Easy to understand because the rules are simple and rigid."],
            ["Zero (Black Box). ", "Tells you who is high risk, but cannot explain why."],
            ["Complete Transparency. ", "Provides mathematical feature attribution for every single decision."]
        ],
        [
            "Legal / Regulatory\nCompliance",
            "Compliant, but outdated and rejects good borrowers due to rigid rules.",
            ["ILLEGAL in Banking. ", "Violates GDPR Article 22 & ECOA (US) which mandate the \"Right to Explanation\" for rejected loans."],
            ["Fully Compliant. ", "Provides legally defensible, clear explanations and downloadable audit logs."]
        ],
        [
            "Safety against\nOutliers",
            "Safe, but inflexible.",
            "Vulnerable to AI hallucinations or extreme data anomalies.",
            ["Hybrid Safety. ", "Includes deterministic business rules (LTI > 8.0 override) to catch extreme anomalies."]
        ]
    ]

    for row_idx, row_items in enumerate(data_s4):
        for col_idx, item in enumerate(row_items):
            cell = t_comp.cell(row_idx + 1, col_idx)
            cell.fill.solid()
            if col_idx == 0:
                cell.fill.fore_color.rgb = SLATE_DARK
            elif col_idx == 3:
                cell.fill.fore_color.rgb = RGBColor(240, 253, 244) # Soft emerald tint
            else:
                cell.fill.fore_color.rgb = WHITE if row_idx % 2 == 0 else LIGHT_BG
            
            cell.margin_top = Pt(6)
            cell.margin_bottom = Pt(6)
            cell.margin_left = Pt(8)
            cell.margin_right = Pt(8)
            tf_c = cell.text_frame
            tf_c.word_wrap = True
            p = tf_c.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if col_idx == 0 else PP_ALIGN.LEFT
            
            if isinstance(item, str):
                p.text = item
                p.font.size = Pt(11)
                p.font.color.rgb = WHITE if col_idx == 0 else SLATE_DARK
                if col_idx == 0:
                    p.font.bold = True
            elif isinstance(item, list):
                p.text = ""
                for idx_run, part in enumerate(item):
                    run = p.add_run()
                    run.text = part
                    run.font.size = Pt(11)
                    run.font.color.rgb = WHITE if col_idx == 0 else SLATE_DARK
                    if col_idx > 0 and idx_run == 0:
                        run.font.bold = True
                        if "ILLEGAL" in part:
                            run.font.color.rgb = RGBColor(220, 38, 38)
                        elif "Complete Transparency" in part or "Fully Compliant" in part or "High accuracy (82.64%)" in part or "Hybrid Safety" in part:
                            run.font.color.rgb = EMERALD
                    elif col_idx == 3 and "XGBoost model coupled with SHAP TreeExplainer" in part:
                        run.font.bold = True
                        run.font.color.rgb = NAVY
                    elif col_idx == 3 and "(LTI > 8.0 override)" in part:
                        run.font.bold = True

    # =========================================================================
    # SLIDE 5: Our Solution: TrustScore AI Core Pillars
    # =========================================================================
    slide4 = prs.slides.add_slide(blank_layout)
    add_header(slide4, "Our Solution: The Three Pillars of TrustScore AI")
    add_footer(slide4, 5)

    pillars = [
        ("1. Multiclass ML Engine", ["Automated best-model selection pipeline via `GridSearchCV`.", "Evaluates Logistic Regression, Random Forest, & XGBoost.", "Processes comprehensive borrower financial metrics across Low, Medium, and High Risk categories."]),
        ("2. Explainable AI (XAI)", ["Integrates SHAP (SHapley Additive exPlanations) TreeExplainer.", "Computes positive & negative feature drivers for every loan.", "Provides global macro-attribution graphs across the entire banking portfolio."]),
        ("3. Enterprise Banking Workflow", ["Role-based JWT security (System Admin vs Loan Officer).", "ReportLab automated PDF credit audit certificate engine.", "Modern React + Tailwind glassmorphism dashboard with Recharts analytics."])
    ]
    for i, (title, bullets) in enumerate(pillars):
        add_card(slide4, 0.6 + i*4.15, 1.6, 3.9, 5.1, bg_color=WHITE, border_color=SAPPHIRE)
        add_bg_rect(slide4, SAPPHIRE if i!=1 else EMERALD, 0.6 + i*4.15, 1.6, 3.9, 0.7)
        
        tx_h = slide4.shapes.add_textbox(Inches(0.7 + i*4.15), Inches(1.75), Inches(3.7), Inches(0.5))
        tx_h.text_frame.word_wrap = True
        p_h = tx_h.text_frame.paragraphs[0]
        p_h.text = title
        p_h.font.size = Pt(16)
        p_h.font.bold = True
        p_h.font.color.rgb = WHITE
        p_h.alignment = PP_ALIGN.CENTER
        
        tx_b = slide4.shapes.add_textbox(Inches(0.8 + i*4.15), Inches(2.5), Inches(3.5), Inches(4.0))
        tf_b = tx_b.text_frame
        tf_b.word_wrap = True
        for idx, item in enumerate(bullets):
            p_i = tf_b.paragraphs[0] if idx == 0 else tf_b.add_paragraph()
            p_i.text = "• " + item
            p_i.font.size = Pt(14)
            p_i.font.color.rgb = SLATE_DARK
            if idx > 0: p_i.space_before = Pt(14)

    # =========================================================================
    # SLIDE 6: Synthetic Dataset Generation & Schema
    # =========================================================================
    slide5 = prs.slides.add_slide(blank_layout)
    add_header(slide5, "Synthetic Dataset Generation & Schema (`generate_data.py`)")
    add_footer(slide5, 6)

    add_card(slide5, 0.6, 1.5, 5.8, 5.2, bg_color=WHITE, border_color=CARD_BORDER)
    tx = slide5.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(5.4), Inches(4.8))
    tf = tx.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Why Synthetic Data?"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = NAVY

    ds_reasons = [
        ("Banking Privacy & Strict PII Laws", "Real bank customer records are strictly confidential under financial privacy regulations. To build and test a robust ML system without data violations, we developed a highly realistic data generator (`generate_data.py`)."),
        ("5,002 Comprehensive Records", "The dataset (`credit_data.csv`) accurately mirrors real-world credit distributions, capturing diverse demographic, employment, and debt profiles across 14 structured attributes."),
        ("Balanced Multiclass Target (`risk_category`)", "Labels are mathematically computed from multi-variable risk scores: Low Risk (~33.4%), Medium Risk (~45.2%), and High Risk (~21.4%).")
    ]
    for title, desc in ds_reasons:
        p_t = tf.add_paragraph()
        p_t.text = "📌 " + title
        p_t.font.size = Pt(15)
        p_t.font.bold = True
        p_t.font.color.rgb = SAPPHIRE
        p_t.space_before = Pt(12)
        p_d = tf.add_paragraph()
        p_d.text = desc
        p_d.font.size = Pt(13)
        p_d.font.color.rgb = SLATE_DARK
        p_d.space_before = Pt(4)

    # Right Column: Schema List
    add_card(slide5, 6.7, 1.5, 6.0, 5.2, bg_color=LIGHT_BG, border_color=EMERALD)
    tx2 = slide5.shapes.add_textbox(Inches(6.9), Inches(1.7), Inches(5.6), Inches(4.8))
    tf2 = tx2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.text = "Feature Schema Breakdown (14 Columns)"
    p.font.size = Pt(19)
    p.font.bold = True
    p.font.color.rgb = NAVY

    schema_items = [
        "Applicant Profile: `name`, `age`, `gender`",
        "Financial Capacity: `annual_income`, `debt_to_income_ratio` (DTI)",
        "Employment Metrics: `employment_type` (Full/Part/Self/Unemployed), `years_of_employment`",
        "Credit History: `credit_score` (350-850), `existing_loans` (count)",
        "Loan Parameters: `loan_amount`, `loan_duration_months`, `loan_purpose` (Home/Auto/Business/Education/Debt)",
        "Target Output: `risk_score` (continuous 0-100), `risk_category` (3-Class Classification Target)"
    ]
    for item in schema_items:
        p_i = tf2.add_paragraph()
        p_i.text = "✔ " + item
        p_i.font.size = Pt(13)
        p_i.font.color.rgb = SLATE_DARK
        p_i.space_before = Pt(12)

    # =========================================================================
    # SLIDE 7: Real Dataset Sample Table (`credit_data.csv`)
    # =========================================================================
    slide6 = prs.slides.add_slide(blank_layout)
    add_header(slide6, "Real Dataset Sample Table (`credit_data.csv`)")
    add_footer(slide6, 7)

    add_card(slide6, 0.6, 1.5, 12.133, 5.2, bg_color=WHITE, border_color=CARD_BORDER)
    
    tx_t = slide6.shapes.add_textbox(Inches(0.9), Inches(1.7), Inches(11.5), Inches(0.5))
    tx_t.text_frame.word_wrap = True
    tx_t.text_frame.paragraphs[0].text = "Representative Records from Training Dataset (`ml/credit_data.csv`)"
    tx_t.text_frame.paragraphs[0].font.size = Pt(18)
    tx_t.text_frame.paragraphs[0].font.bold = True
    tx_t.text_frame.paragraphs[0].font.color.rgb = NAVY

    t_sample = slide6.shapes.add_table(6, 7, Inches(0.9), Inches(2.3), Inches(11.533), Inches(4.0)).table
    headers_s6 = ["Applicant Name", "Age", "Employment", "Income ($)", "Credit Score", "DTI Ratio", "Risk Category"]
    data_s6 = [
        ["Sophia Smith", "45", "Part-time (5 yrs)", "$45,746", "561", "13.3%", "Medium Risk"],
        ["Ava Davis", "41", "Full-time (23 yrs)", "$101,843", "813", "30.8%", "Low Risk"],
        ["Sophia Moore", "39", "Self-employed (6 yrs)", "$58,558", "556", "49.5%", "High Risk"],
        ["Charlotte Johnson", "25", "Full-time (4 yrs)", "$25,232", "605", "65.1%", "High Risk"],
        ["Harper Wilson", "39", "Full-time (3 yrs)", "$107,186", "696", "34.6%", "Low Risk"]
    ]
    for col_idx, text in enumerate(headers_s6):
        cell = t_sample.cell(0, col_idx)
        cell.text = text
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        for paragraph in cell.text_frame.paragraphs:
            paragraph.font.bold = True
            paragraph.font.size = Pt(12)
            paragraph.font.color.rgb = WHITE
            paragraph.alignment = PP_ALIGN.CENTER

    for row_idx, row_data in enumerate(data_s6):
        for col_idx, text in enumerate(row_data):
            cell = t_sample.cell(row_idx + 1, col_idx)
            cell.text = text
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if row_idx % 2 == 0 else LIGHT_BG
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.size = Pt(11)
                paragraph.font.color.rgb = SLATE_DARK
                paragraph.font.bold = (col_idx == 6)
                if col_idx == 6:
                    if text == "Low Risk": paragraph.font.color.rgb = EMERALD
                    elif text == "High Risk": paragraph.font.color.rgb = RGBColor(239, 68, 68)
                    else: paragraph.font.color.rgb = SAPPHIRE
                paragraph.alignment = PP_ALIGN.CENTER

    # =========================================================================
    # SLIDE 8: Data Preprocessing & Feature Engineering
    # =========================================================================
    slide7 = prs.slides.add_slide(blank_layout)
    add_header(slide7, "Data Preprocessing & Feature Engineering Pipeline")
    add_footer(slide7, 8)

    prep_cards = [
        ("Numeric Standardization (`StandardScaler`)", "Continuous variables (such as `annual_income`, `loan_amount`, and `debt_to_income_ratio`) have wildly different numerical ranges. We apply `StandardScaler` to transform all numeric features to zero mean and unit variance, preventing high-magnitude features from dominating tree splitting or distance calculations."),
        ("Categorical Encoding (`OneHotEncoder`)", "Nominal attributes such as `employment_type` (Full-time, Self-employed, Unemployed) and `loan_purpose` (Auto, Home, Business) are transformed using one-hot encoding. This creates clean binary indicator vectors without artificially imposing false numerical hierarchies."),
        ("Stratified Train/Test Partitioning", "To prevent class imbalance skewing, we partition the 5,002 records into 80% training (`4,000` rows) and 20% validation (`1,002` rows) using stratified sampling, guaranteeing exact proportional representation of Low, Medium, and High Risk segments in both sets.")
    ]
    for i, (title, desc) in enumerate(prep_cards):
        add_card(slide7, 0.6 + i*4.15, 1.6, 3.9, 5.1, bg_color=WHITE, border_color=CARD_BORDER)
        add_bg_rect(slide7, NAVY if i!=1 else SAPPHIRE, 0.6 + i*4.15, 1.6, 3.9, 0.75)
        
        tx_h = slide7.shapes.add_textbox(Inches(0.7 + i*4.15), Inches(1.75), Inches(3.7), Inches(0.6))
        tx_h.text_frame.word_wrap = True
        p_h = tx_h.text_frame.paragraphs[0]
        p_h.text = title
        p_h.font.size = Pt(15)
        p_h.font.bold = True
        p_h.font.color.rgb = WHITE
        p_h.alignment = PP_ALIGN.CENTER
        
        tx_b = slide7.shapes.add_textbox(Inches(0.8 + i*4.15), Inches(2.6), Inches(3.5), Inches(3.9))
        tx_b.text_frame.word_wrap = True
        p_d = tx_b.text_frame.paragraphs[0]
        p_d.text = desc
        p_d.font.size = Pt(14)
        p_d.font.color.rgb = SLATE_DARK
        p_d.space_before = Pt(8)

    # =========================================================================
    # SLIDE 9: Machine Learning Training & Hyperparameter Tuning
    # =========================================================================
    slide8 = prs.slides.add_slide(blank_layout)
    add_header(slide8, "Machine Learning Training & Hyperparameter Tuning (`pipeline.py`)")
    add_footer(slide8, 9)

    add_card(slide8, 0.6, 1.5, 5.5, 5.2, bg_color=WHITE, border_color=CARD_BORDER)
    tx = slide8.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(5.1), Inches(4.8))
    tf = tx.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Model Evaluation Strategy"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = NAVY

    eval_bullets = [
        ("GridSearchCV Cross-Validation", "We executed exhaustive k-fold cross-validation (`GridSearchCV`) across parameter grids for each candidate model, systematically searching for optimal learning rates, tree depths, and regularization weights."),
        ("Macro F1-Score Selection Metric", "Because credit risk is a multi-class problem where false negatives (approving a high-risk defaulter) and false positives (rejecting a prime customer) carry severe costs, we selected `Macro F1-Score` as the decisive champion promotion criterion."),
        ("Automated Serialization (`Joblib`)", "Once trained, the pipeline exports `best_model.joblib` and `preprocessor.joblib` directly to `ml/artifacts/` for high-speed FastAPI RAM loading.")
    ]
    for title, desc in eval_bullets:
        p_t = tf.add_paragraph()
        p_t.text = "🔹 " + title
        p_t.font.size = Pt(15)
        p_t.font.bold = True
        p_t.font.color.rgb = SAPPHIRE
        p_t.space_before = Pt(12)
        p_d = tf.add_paragraph()
        p_d.text = desc
        p_d.font.size = Pt(13)
        p_d.font.color.rgb = SLATE_DARK
        p_d.space_before = Pt(4)

    if os.path.exists(chart2_path):
        slide8.shapes.add_picture(chart2_path, Inches(6.5), Inches(1.7), width=Inches(6.2))

    # =========================================================================
    # SLIDE 10: Model Accuracy Comparison (With Bar Chart Graph 1)
    # =========================================================================
    slide9 = prs.slides.add_slide(blank_layout)
    add_header(slide9, "Model Accuracy Comparison (`model_comparison.json`)")
    add_footer(slide9, 10)

    add_card(slide9, 0.6, 1.5, 5.3, 5.2, bg_color=WHITE, border_color=CARD_BORDER)
    tx = slide9.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(4.9), Inches(4.8))
    tf = tx.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Exact Evaluation Metrics"
    p.font.size = Pt(19)
    p.font.bold = True
    p.font.color.rgb = NAVY

    t_metrics = slide9.shapes.add_table(4, 4, Inches(0.8), Inches(2.3), Inches(4.9), Inches(2.2)).table
    m_headers = ["Model", "Accuracy", "F1-Score", "ROC-AUC"]
    m_data = [
        ["Log. Reg.", "79.1%", "79.2%", "0.925"],
        ["Random Forest", "79.2%", "79.3%", "0.910"],
        ["XGBoost ⭐", "81.3%", "81.4%", "0.931"]
    ]
    for col_idx, text in enumerate(m_headers):
        cell = t_metrics.cell(0, col_idx)
        cell.text = text
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        for paragraph in cell.text_frame.paragraphs:
            paragraph.font.bold = True
            paragraph.font.size = Pt(11)
            paragraph.font.color.rgb = WHITE
            paragraph.alignment = PP_ALIGN.CENTER
    for row_idx, row_data in enumerate(m_data):
        for col_idx, text in enumerate(row_data):
            cell = t_metrics.cell(row_idx + 1, col_idx)
            cell.text = text
            cell.fill.solid()
            cell.fill.fore_color.rgb = ACCENT_CARD if "⭐" in row_data[0] else WHITE
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.size = Pt(11)
                paragraph.font.bold = "⭐" in row_data[0]
                paragraph.font.color.rgb = NAVY
                paragraph.alignment = PP_ALIGN.CENTER

    tx_e = slide9.shapes.add_textbox(Inches(0.8), Inches(4.7), Inches(4.9), Inches(1.8))
    tf_e = tx_e.text_frame
    tf_e.word_wrap = True
    p_e = tf_e.paragraphs[0]
    p_e.text = "🏆 Why XGBoost Won the Benchmark:"
    p_e.font.size = Pt(15)
    p_e.font.bold = True
    p_e.font.color.rgb = EMERALD
    p_e2 = tf_e.add_paragraph()
    p_e2.text = "XGBoost achieved peak discrimination power across all classes (`81.3% Accuracy`, `81.4% F1`, `0.931 AUC`). Its gradient boosting architecture effectively handled non-linear financial thresholds while offering seamless integration with `SHAP TreeExplainer`."
    p_e2.font.size = Pt(12)
    p_e2.font.color.rgb = SLATE_DARK
    p_e2.space_before = Pt(4)

    if os.path.exists(chart1_path):
        slide9.shapes.add_picture(chart1_path, Inches(6.2), Inches(1.6), width=Inches(6.5))

    # =========================================================================
    # SLIDE 11: Explainable AI (XAI): Game-Theoretic SHAP Engine
    # =========================================================================
    slide10 = prs.slides.add_slide(blank_layout)
    add_header(slide10, "Explainable AI (XAI): Game-Theoretic SHAP Engine")
    add_footer(slide10, 11)

    shap_cards = [
        ("The Mathematics of SHAP", "SHAP (SHapley Additive exPlanations) originates from cooperative game theory (Lloyd Shapley). It calculates the exact marginal contribution of each input feature across all possible feature subsets, guaranteeing a mathematically fair distribution of credit score impact."),
        ("Local Explainability (Waterfall Charts)", "When evaluating a single applicant, our system generates an interactive local explanation. For instance: an applicant might get +0.25 risk from high DTI (>45%), offset by -0.18 reduction from long employment duration (`5+ yrs`)."),
        ("Regulatory Transparency Audit", "By replacing opaque black boxes with verifiable Shapley equations, TrustScore AI fully satisfies Equal Credit Opportunity Act (ECOA) requirements and banking compliance transparency mandates.")
    ]
    for i, (title, desc) in enumerate(shap_cards):
        add_card(slide10, 0.6 + i*4.15, 1.6, 3.9, 5.1, bg_color=WHITE, border_color=CARD_BORDER)
        add_bg_rect(slide10, NAVY if i!=1 else EMERALD, 0.6 + i*4.15, 1.6, 3.9, 0.75)
        
        tx_h = slide10.shapes.add_textbox(Inches(0.7 + i*4.15), Inches(1.75), Inches(3.7), Inches(0.6))
        tx_h.text_frame.word_wrap = True
        p_h = tx_h.text_frame.paragraphs[0]
        p_h.text = title
        p_h.font.size = Pt(15)
        p_h.font.bold = True
        p_h.font.color.rgb = WHITE
        p_h.alignment = PP_ALIGN.CENTER
        
        tx_b = slide10.shapes.add_textbox(Inches(0.8 + i*4.15), Inches(2.6), Inches(3.5), Inches(3.9))
        tx_b.text_frame.word_wrap = True
        p_d = tx_b.text_frame.paragraphs[0]
        p_d.text = desc
        p_d.font.size = Pt(14)
        p_d.font.color.rgb = SLATE_DARK
        p_d.space_before = Pt(8)

    # =========================================================================
    # SLIDE 12: Top Drivers of Credit Risk (With SHAP Bar Chart)
    # =========================================================================
    slide11 = prs.slides.add_slide(blank_layout)
    add_header(slide11, "Top Drivers of Credit Risk (`global_importance.json`)")
    add_footer(slide11, 12)

    add_card(slide11, 0.6, 1.5, 5.3, 5.2, bg_color=WHITE, border_color=CARD_BORDER)
    tx = slide11.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(4.9), Inches(4.8))
    tf = tx.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Global Feature Importance Rankings"
    p.font.size = Pt(19)
    p.font.bold = True
    p.font.color.rgb = NAVY

    shap_ranks = [
        ("1. Credit Score (`17.9%` impact)", "The absolute dominant driver across all applicants. Higher credit scores directly suppress risk probabilities."),
        ("2. Existing Loans (`9.4%` impact)", "Number of active credit accounts or existing liabilities strongly dictates borrowing capacity and overextension risk."),
        ("3. Debt-to-Income Ratio (`9.1%` impact)", "DTI ratio measures monthly debt burden relative to gross earnings. DTI exceeding 40% sharply elevates default probability."),
        ("4. Years of Employment (`4.6%` impact)", "Employment longevity serves as a key stabilizer, indicating job security and steady cash flow.")
    ]
    for title, desc in shap_ranks:
        p_t = tf.add_paragraph()
        p_t.text = title
        p_t.font.size = Pt(14)
        p_t.font.bold = True
        p_t.font.color.rgb = SAPPHIRE if "1." in title else NAVY
        p_t.space_before = Pt(10)
        p_d = tf.add_paragraph()
        p_d.text = desc
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = SLATE_DARK
        p_d.space_before = Pt(2)

    if os.path.exists(chart3_path):
        slide11.shapes.add_picture(chart3_path, Inches(6.2), Inches(1.6), width=Inches(6.5))

    # =========================================================================
    # SLIDE 13: Applicant Risk Distribution & Scoring Matrix (With Pie Chart)
    # =========================================================================
    slide12 = prs.slides.add_slide(blank_layout)
    add_header(slide12, "Applicant Risk Segmentation & Scoring Matrix")
    add_footer(slide12, 13)

    add_card(slide12, 0.6, 1.5, 5.8, 5.2, bg_color=WHITE, border_color=CARD_BORDER)
    tx = slide12.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(5.4), Inches(4.8))
    tf = tx.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Action Protocols per Risk Tier"
    p.font.size = Pt(19)
    p.font.bold = True
    p.font.color.rgb = NAVY

    tiers = [
        ("🟢 Low Risk Category (`33.4%` of portfolio)", "Credit scores > 720, DTI < 30%. Protocol: Automated instant approval with preferred tier-1 interest rates and zero secondary verification required."),
        ("🔵 Medium Risk Category (`45.2%` of portfolio)", "Moderate credit profile (600-719) or elevated DTI. Protocol: Routed to loan officers for manual verification, paystub audits, or collateral assessment."),
        ("🔴 High Risk Category (`21.4%` of portfolio)", "Severe credit distress (< 599), excessive existing debt, or DTI > 50%. Protocol: Automated rejection with transparent SHAP adverse action notice.")
    ]
    for title, desc in tiers:
        p_t = tf.add_paragraph()
        p_t.text = title
        p_t.font.size = Pt(15)
        p_t.font.bold = True
        p_t.font.color.rgb = NAVY
        p_t.space_before = Pt(12)
        p_d = tf.add_paragraph()
        p_d.text = desc
        p_d.font.size = Pt(13)
        p_d.font.color.rgb = SLATE_DARK
        p_d.space_before = Pt(3)

    if os.path.exists(chart4_path):
        slide12.shapes.add_picture(chart4_path, Inches(6.8), Inches(1.8), width=Inches(5.8))

    # =========================================================================
    # SLIDE 14: Full-Stack System Architecture (`React + FastAPI + Docker`)
    # =========================================================================
    slide13 = prs.slides.add_slide(blank_layout)
    add_header(slide13, "Full-Stack System Architecture (`React + FastAPI + Docker`)")
    add_footer(slide13, 14)

    tech_layers = [
        ("Frontend Web Dashboard", ["React + Vite build tool", "Tailwind CSS glassmorphism UI", "Interactive `Recharts` graphics", "Axios HTTP client & Auth guards"], SAPPHIRE),
        ("FastAPI REST Engine", ["Asynchronous Python API server", "Pydantic v2 payload validation", "SQLAlchemy ORM database abstraction", "JWT role endpoints & CORS"], NAVY),
        ("ML & SHAP Inference", ["Preloaded `best_model.joblib`", "In-memory `shap_explainer.joblib`", "Sub-second 150ms scoring speed", "Unified preprocessing pipeline"], EMERALD),
        ("Persistence & DevOps", ["PostgreSQL / SQLite database", "Automated `ReportLab` PDF engine", "Alembic schema migrations", "3-Container Docker Compose setup"], SLATE_DARK)
    ]
    for i, (layer_title, items, color) in enumerate(tech_layers):
        add_card(slide13, 0.6 + i*3.1, 1.7, 2.9, 4.8, bg_color=LIGHT_BG, border_color=color)
        add_bg_rect(slide13, color, 0.6 + i*3.1, 1.7, 2.9, 0.8)
        
        tx_h = slide13.shapes.add_textbox(Inches(0.7 + i*3.1), Inches(1.8), Inches(2.7), Inches(0.6))
        tx_h.text_frame.word_wrap = True
        p_h = tx_h.text_frame.paragraphs[0]
        p_h.text = layer_title
        p_h.font.size = Pt(16)
        p_h.font.bold = True
        p_h.font.color.rgb = WHITE
        p_h.alignment = PP_ALIGN.CENTER
        
        tx_b = slide13.shapes.add_textbox(Inches(0.8 + i*3.1), Inches(2.7), Inches(2.5), Inches(3.6))
        tf_b = tx_b.text_frame
        tf_b.word_wrap = True
        for idx, item in enumerate(items):
            p_i = tf_b.paragraphs[0] if idx == 0 else tf_b.add_paragraph()
            p_i.text = "✔ " + item
            p_i.font.size = Pt(13)
            p_i.font.color.rgb = SLATE_DARK
            if idx > 0: p_i.space_before = Pt(12)

    # =========================================================================
    # SLIDE 15: Modern Banking Dashboard & Audit Report Generation
    # =========================================================================
    slide14 = prs.slides.add_slide(blank_layout)
    add_header(slide14, "Modern Banking Dashboard & Audit Report Generation (`ReportLab`)")
    add_footer(slide14, 15)

    add_card(slide14, 0.6, 1.6, 5.8, 5.1, bg_color=WHITE, border_color=SAPPHIRE)
    tx = slide14.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(5.4), Inches(4.7))
    tf = tx.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Interactive Application Modules"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = NAVY

    mods = [
        ("Loan Application Form (`LoanApplication.jsx`)", "Multi-step financial input form providing immediate risk scoring and interactive SHAP waterfall visual feedback."),
        ("XAI Analytics Hub (`XAIAnalytics.jsx`)", "Deep-dive explainability center detailing local feature contributions and global portfolio ranking charts."),
        ("Reports Library & PDF Download (`ReportsLibrary.jsx`)", "Centralized compliance archive allowing one-click download of official ReportLab-generated PDF evaluation certificates.")
    ]
    for title, desc in mods:
        p_t = tf.add_paragraph()
        p_t.text = "🔹 " + title
        p_t.font.size = Pt(15)
        p_t.font.bold = True
        p_t.font.color.rgb = SAPPHIRE
        p_t.space_before = Pt(12)
        p_d = tf.add_paragraph()
        p_d.text = desc
        p_d.font.size = Pt(13)
        p_d.font.color.rgb = SLATE_DARK
        p_d.space_before = Pt(3)

    add_card(slide14, 6.8, 1.6, 5.9, 5.1, bg_color=LIGHT_BG, border_color=EMERALD)
    tx2 = slide14.shapes.add_textbox(Inches(7.1), Inches(1.8), Inches(5.3), Inches(4.7))
    tf2 = tx2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.text = "Role-Based Security & Compliance"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = NAVY

    sec_items = [
        ("System Admin Access (`admin@bank.com`)", "Authorized for full user account administration, customer record modification (`CustomerManagement.jsx`), and database deletions."),
        ("Loan Officer Access (`officer@bank.com`)", "Operational scope restricted to submitting credit evaluations, inspecting prediction audit trails (`PredictionHistory.jsx`), and viewing SHAP metrics."),
        ("Automated ReportLab PDF Engine", "Dynamically embeds applicant metrics, color-coded risk verdicts, and SHAP top factor tables directly into downloadable audit PDFs.")
    ]
    for title, desc in sec_items:
        p_t = tf2.add_paragraph()
        p_t.text = "🛡️ " + title
        p_t.font.size = Pt(15)
        p_t.font.bold = True
        p_t.font.color.rgb = EMERALD
        p_t.space_before = Pt(12)
        p_d = tf2.add_paragraph()
        p_d.text = desc
        p_d.font.size = Pt(13)
        p_d.font.color.rgb = SLATE_DARK
        p_d.space_before = Pt(3)

    # =========================================================================
    # SLIDE 16: Conclusion & Future Scope (By Jivesh Gupta)
    # =========================================================================
    slide15 = prs.slides.add_slide(blank_layout)
    add_bg_rect(slide15, NAVY)
    add_card(slide15, 1.0, 1.0, 11.333, 5.5, bg_color=SLATE_DARK, border_color=SAPPHIRE)
    
    tx = slide15.shapes.add_textbox(Inches(1.5), Inches(1.3), Inches(10.333), Inches(4.8))
    tf = tx.text_frame
    tf.word_wrap = True
    
    p0 = tf.paragraphs[0]
    p0.text = "CONCLUSION & FUTURE ROADMAP"
    p0.font.size = Pt(36)
    p0.font.bold = True
    p0.font.color.rgb = WHITE
    p0.alignment = PP_ALIGN.CENTER
    
    p1 = tf.add_paragraph()
    p1.text = "TrustScore AI proves that enterprise banking can achieve peak predictive classification (81.3% accuracy) without sacrificing verifiable mathematical transparency."
    p1.font.size = Pt(17)
    p1.font.color.rgb = LIGHT_BG
    p1.alignment = PP_ALIGN.CENTER
    p1.space_before = Pt(18)

    p_f = tf.add_paragraph()
    p_f.text = "🚀 Future Roadmap: Live Credit Bureau API Integration (CIBIL/Experian) • Generative AI Financial Counselor • Automated Model Retraining & Drift Monitoring"
    p_f.font.size = Pt(14)
    p_f.font.color.rgb = EMERALD
    p_f.alignment = PP_ALIGN.CENTER
    p_f.space_before = Pt(22)
    
    p2 = tf.add_paragraph()
    p2.text = "Thank You! Open for Defense & Teacher Review"
    p2.font.size = Pt(26)
    p2.font.bold = True
    p2.font.color.rgb = WHITE
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(32)
    
    p3 = tf.add_paragraph()
    p3.text = "Project Developed & Presented By Jivesh Gupta"
    p3.font.size = Pt(22)
    p3.font.bold = True
    p3.font.color.rgb = SAPPHIRE
    p3.alignment = PP_ALIGN.CENTER
    p3.space_before = Pt(18)

    # Save to multiple targets or fallback so open files never block generation
    output_names = [
        "TrustScore_AI_Project_Presentation_Fixed.pptx",
        "TrustScore_AI_Project_Presentation_Final.pptx"
    ]
    saved_paths = []
    for name in output_names:
        try:
            path = os.path.join(output_dir, name)
            prs.save(path)
            saved_paths.append(path)
            print(f"Presentation successfully saved to: {path}")
        except PermissionError:
            print(f"Skipping {name} (currently open in PowerPoint)")

    if not saved_paths:
        fallback_path = os.path.join(output_dir, "TrustScore_AI_Project_Presentation_v3.pptx")
        prs.save(fallback_path)
        print(f"Presentation saved to fallback: {fallback_path}")

if __name__ == "__main__":
    create_presentation()
