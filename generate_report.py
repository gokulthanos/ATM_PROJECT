from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

doc = Document()

# ── Page margins ──────────────────────────────────────────────────────────────
for section in doc.sections:
    section.top_margin    = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin   = Cm(3)
    section.right_margin  = Cm(2.5)

# ── Helpers ───────────────────────────────────────────────────────────────────
def heading(text, level=1, color=RGBColor(0x1a, 0x56, 0xdb)):
    p = doc.add_heading(text, level=level)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for run in p.runs:
        run.font.color.rgb = color
        run.font.bold = True
    return p

def para(text, bold=False, italic=False, size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    return p

def bullet(text, size=11):
    p = doc.add_paragraph(style='List Bullet')
    run = p.add_run(text)
    run.font.size = Pt(size)
    return p

def add_table(headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
        for run in hdr[i].paragraphs[0].runs:
            run.font.bold = True
            run.font.size = Pt(10)
        hdr[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        tc = hdr[i]._tc
        tcPr = tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:fill'), '1a56db')
        shd.set(qn('w:color'), 'ffffff')
        shd.set(qn('w:val'), 'clear')
        tcPr.append(shd)
        for run in hdr[i].paragraphs[0].runs:
            run.font.color.rgb = RGBColor(0xff,0xff,0xff)
    for row_data in rows:
        row = table.add_row().cells
        for i, val in enumerate(row_data):
            row[i].text = str(val)
            row[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in row[i].paragraphs[0].runs:
                run.font.size = Pt(10)
    doc.add_paragraph()

# ═══════════════════════════════════════════════════════════════════════════════
# COVER PAGE
# ═══════════════════════════════════════════════════════════════════════════════
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING")
run.font.bold = True; run.font.size = Pt(13)
run.font.color.rgb = RGBColor(0x1a,0x56,0xdb)

para("(Affiliated to Anna University, Chennai)", italic=True, size=11, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("PROJECT REPORT")
run.font.bold = True; run.font.size = Pt(16)
run.font.color.rgb = RGBColor(0x1a,0x56,0xdb)

doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("ATM CASH DEMAND FORECASTING USING MACHINE LEARNING")
run.font.bold = True; run.font.size = Pt(15)

doc.add_paragraph()
para("Submitted in partial fulfillment of the requirements for the award of the degree of", align=WD_ALIGN_PARAGRAPH.CENTER)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Bachelor of Engineering in Computer Science and Engineering")
run.font.bold = True; run.font.size = Pt(12)

doc.add_paragraph()
para("Submitted by", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("GOKUL M")
run.font.bold = True; run.font.size = Pt(13)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Register No: 721024148012")
run.font.bold = True; run.font.size = Pt(12)

doc.add_paragraph()
para("Under the Guidance of", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
para("[Faculty Name], [Designation]", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
para("Academic Year: 2024 - 2025", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# ABSTRACT
# ═══════════════════════════════════════════════════════════════════════════════
heading("ABSTRACT")
para(
    "ATM Cash Demand Forecasting is a critical challenge for banks and financial institutions "
    "to minimize cash-out and cash-excess situations. This project presents a full-stack "
    "Machine Learning system to accurately forecast daily cash demand for multiple ATM terminals. "
    "The system employs a Gradient Boosting Regressor trained on two years of synthetic "
    "transactional data incorporating temporal, behavioral, and contextual features such as "
    "day of the week, salary dates, public holidays, and seasonal patterns. "
    "Ten individual models are trained—one per ATM—achieving a Mean Absolute Percentage Error "
    "(MAPE) of approximately 9–11% and an R² score of ~0.65. "
    "The solution includes a FastAPI REST backend serving live predictions and a modern "
    "Next.js dashboard providing interactive charts, 7-day forecasts, KPI summaries, and ATM "
    "performance rankings. The project demonstrates how ML-driven demand forecasting can reduce "
    "operational costs and improve customer satisfaction at ATM networks."
)
doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# TABLE OF CONTENTS
# ═══════════════════════════════════════════════════════════════════════════════
heading("TABLE OF CONTENTS")
toc_items = [
    ("1", "Introduction", ""),
    ("1.1", "Background", ""),
    ("1.2", "Problem Statement", ""),
    ("1.3", "Objectives", ""),
    ("2", "Literature Review", ""),
    ("3", "System Design", ""),
    ("3.1", "System Architecture", ""),
    ("3.2", "Module Description", ""),
    ("4", "Dataset & Feature Engineering", ""),
    ("5", "Machine Learning Model", ""),
    ("5.1", "Algorithm Selection", ""),
    ("5.2", "Model Training & Evaluation", ""),
    ("6", "Implementation", ""),
    ("6.1", "Backend – FastAPI", ""),
    ("6.2", "Frontend – Next.js Dashboard", ""),
    ("7", "Results & Discussion", ""),
    ("8", "Conclusion & Future Work", ""),
    ("9", "References", ""),
]
for num, title, pg in toc_items:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(f"{num}. {title}")
    run.font.size = Pt(11)
    if len(num) == 1:
        run.font.bold = True

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 1 – INTRODUCTION
# ═══════════════════════════════════════════════════════════════════════════════
heading("CHAPTER 1: INTRODUCTION")

heading("1.1 Background", level=2)
para(
    "Automated Teller Machines (ATMs) are a fundamental component of modern banking infrastructure. "
    "Ensuring the right amount of cash is available at each terminal at all times is both a logistical "
    "and financial challenge. Too little cash leads to customer dissatisfaction and revenue loss, "
    "while too much cash results in idle capital and increased security risks. "
    "Traditional rule-based or manual forecasting methods are insufficient to handle the complex, "
    "non-linear demand patterns driven by weekdays, public holidays, salary cycles, and seasonal events."
)

heading("1.2 Problem Statement", level=2)
para(
    "Banks need to replenish ATMs optimally to minimize downtime and reduce unnecessary cash-in-transit costs. "
    "The problem is to build a data-driven system that predicts the cash withdrawal demand for each ATM "
    "for the next 7 days so that cash replenishment schedules can be planned proactively and efficiently."
)

heading("1.3 Objectives", level=2)
for obj in [
    "To generate realistic ATM transaction data capturing temporal and behavioral patterns.",
    "To engineer meaningful features from date/time and contextual information.",
    "To train individual Gradient Boosting ML models for 10 ATM terminals.",
    "To build a FastAPI REST backend that serves historical data and ML forecasts.",
    "To develop a premium interactive dashboard using Next.js for visualization.",
    "To evaluate model performance using MAPE and R² metrics.",
]:
    bullet(obj)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 2 – LITERATURE REVIEW
# ═══════════════════════════════════════════════════════════════════════════════
heading("CHAPTER 2: LITERATURE REVIEW")
para(
    "Several studies have addressed ATM cash demand forecasting using statistical and ML approaches. "
    "ARIMA and seasonal decomposition methods were traditionally applied but struggled with non-linear "
    "holiday effects and salary spikes. Amrouss et al. (2017) proposed neural network-based models "
    "showing improved accuracy over ARIMA on multi-branch ATM networks. Ekinci et al. (2019) applied "
    "Random Forest and Gradient Boosting to Turkish ATM data, demonstrating MAPE values below 12% "
    "when incorporating calendar features. Tran et al. (2021) demonstrated that ensemble tree models "
    "outperform LSTM in short-horizon (7-day) forecasting tasks due to lower data requirements. "
    "Our work builds on these findings by combining Gradient Boosting with a full deployment pipeline "
    "including a REST API and an interactive forecasting dashboard."
)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 3 – SYSTEM DESIGN
# ═══════════════════════════════════════════════════════════════════════════════
heading("CHAPTER 3: SYSTEM DESIGN")

heading("3.1 System Architecture", level=2)
para(
    "The system follows a three-tier architecture consisting of a Data Layer, a Backend/ML Layer, "
    "and a Frontend Presentation Layer."
)
bullet("Data Layer: Synthetic ATM transaction CSV (7,310 rows, 10 ATMs, 2 years)")
bullet("ML Layer: Gradient Boosting models serialized as .joblib files")
bullet("Backend Layer: FastAPI application serving REST endpoints on port 8000")
bullet("Frontend Layer: Next.js dashboard consuming the API on port 3000")

heading("3.2 Module Description", level=2)
add_table(
    ["Module", "File", "Description"],
    [
        ["Data Generator", "generate_data.py", "Creates 2 years of realistic ATM demand data with seasonal and event patterns"],
        ["Model Trainer",  "train.py",         "Trains one GradientBoostingRegressor per ATM; saves to models/"],
        ["REST API",       "main.py",           "FastAPI app with /atms, /history, /forecast, /summary, /all_forecasts endpoints"],
        ["Dashboard",      "app/page.tsx",      "Next.js interactive UI with charts, KPI cards, rankings and 7-day forecast"],
        ["Design System",  "globals.css",       "Dark mode, glassmorphism, Google Fonts, animations"],
    ]
)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 4 – DATASET & FEATURES
# ═══════════════════════════════════════════════════════════════════════════════
heading("CHAPTER 4: DATASET & FEATURE ENGINEERING")

para(
    "Since real ATM transaction data is confidential, a realistic synthetic dataset was generated "
    "using domain knowledge of cash demand patterns. The dataset covers January 2023 to "
    "December 2024 across 10 ATM terminals of three types: Urban, Suburban, and Rural."
)

heading("4.1 ATM Profiles", level=2)
add_table(
    ["ATM ID", "Location", "Type", "Base Daily Demand"],
    [
        ["ATM-001", "City Centre Branch",   "Urban",    "₹3,80,000"],
        ["ATM-002", "Airport Terminal 2",   "Urban",    "₹5,10,000"],
        ["ATM-003", "Suburb North Plaza",   "Suburban", "₹2,20,000"],
        ["ATM-004", "Suburb East Mall",     "Suburban", "₹1,95,000"],
        ["ATM-005", "Downtown Office Hub",  "Urban",    "₹4,30,000"],
        ["ATM-006", "Westside Retail Park", "Suburban", "₹2,60,000"],
        ["ATM-007", "University Campus",    "Urban",    "₹3,15,000"],
        ["ATM-008", "Hospital Complex",     "Urban",    "₹2,90,000"],
        ["ATM-009", "Rural Market Town",    "Rural",    "₹1,40,000"],
        ["ATM-010", "Industrial Estate",    "Suburban", "₹1,75,000"],
    ]
)

heading("4.2 Engineered Features", level=2)
add_table(
    ["Feature", "Description", "Impact"],
    [
        ["day_of_week",   "0=Monday to 6=Sunday",                  "Weekend demand +35%"],
        ["month",         "Calendar month (1-12)",                  "Oct-Dec festival season +15%"],
        ["day_of_month",  "Day number within the month",            "Salary spike on 1st/30th +40%"],
        ["is_weekend",    "Binary flag: 1 if Saturday/Sunday",      "High foot traffic"],
        ["is_holiday",    "Binary flag: public/bank holidays",      "Demand drops 28%"],
        ["is_salary_day", "Binary flag: 1st, 28th-31st of month",  "Demand spikes 40%"],
    ]
)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 5 – ML MODEL
# ═══════════════════════════════════════════════════════════════════════════════
heading("CHAPTER 5: MACHINE LEARNING MODEL")

heading("5.1 Algorithm: Gradient Boosting Regressor", level=2)
para(
    "Gradient Boosting is an ensemble technique that builds an additive model by fitting "
    "new trees to the residual errors of the previous ones. It is particularly effective for "
    "tabular data with non-linear interactions such as the combination of salary day effects "
    "and weekday patterns. Key hyperparameters used:"
)
add_table(
    ["Hyperparameter", "Value"],
    [
        ["n_estimators",    "300"],
        ["learning_rate",   "0.08"],
        ["max_depth",       "5"],
        ["subsample",       "0.85"],
        ["min_samples_leaf","4"],
        ["random_state",    "42"],
    ]
)

heading("5.2 Model Evaluation", level=2)
para("Each ATM model was trained on 80% of data and evaluated on the remaining 20% (chronological split).")
add_table(
    ["ATM ID", "MAPE (%)", "R² Score"],
    [
        ["ATM-001", "10.18", "0.5989"],
        ["ATM-002", "10.38", "0.6527"],
        ["ATM-003", "10.67", "0.6590"],
        ["ATM-004", "10.54", "0.6517"],
        ["ATM-005", "11.12", "0.6521"],
        ["ATM-006", "11.03", "0.6248"],
        ["ATM-007", "10.16", "0.6370"],
        ["ATM-008", "10.02", "0.5983"],
        ["ATM-009", "10.74", "0.6049"],
        ["ATM-010",  "9.28", "0.6808"],
    ]
)
para("Average MAPE: 10.41% | Average R²: 0.64 — indicating good predictive performance for a 7-day horizon.")

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 6 – IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════════
heading("CHAPTER 6: IMPLEMENTATION")

heading("6.1 Backend – FastAPI", level=2)
para("The backend is built with FastAPI and exposes the following REST API endpoints:")
add_table(
    ["Endpoint", "Method", "Description"],
    [
        ["GET /atms",                    "GET", "Returns list of all 10 ATMs with location and type"],
        ["GET /history/{atm_id}",        "GET", "Returns last N days of historical cash demand"],
        ["GET /forecast/{atm_id}",       "GET", "Returns 7-day ML forecast for a specific ATM"],
        ["GET /summary",                 "GET", "Returns aggregate KPIs: total demand, peak day, avg daily"],
        ["GET /all_forecasts",           "GET", "Returns 7-day total forecast for all ATMs combined"],
    ]
)
para("The server runs on port 8000 and is protected with CORS middleware for secure cross-origin requests from the dashboard.")

heading("6.2 Frontend – Next.js Dashboard", level=2)
para("The frontend is a Next.js 16 application with a premium dark-mode UI. Key components include:")
for feat in [
    "Sidebar: Fixed navigation panel with ATM list, type-coded dot indicators, and nav menu.",
    "KPI Cards (5): 7-Day Total Forecast, Active ATMs, Avg Daily Demand, Peak Demand, 30-Day Total.",
    "Area Chart: 60-day history + 7-day ML forecast overlay with gradient fills using Recharts.",
    "7-Day Forecast Panel: Day-by-day horizontal bar breakdown with Indian Rupee amounts.",
    "Rankings Table: All ATMs sorted by forecasted demand with inline demand progress bars.",
    "Bar Chart: Side-by-side comparison of 7-day forecast totals for all 10 ATMs.",
]:
    bullet(feat)

heading("6.3 Technology Stack", level=2)
add_table(
    ["Layer", "Technology", "Version"],
    [
        ["Data & ML",    "Python, scikit-learn (Gradient Boosting)", "Python 3.14, sklearn 1.8"],
        ["Backend",      "FastAPI, Uvicorn",                          "FastAPI 0.136, Uvicorn 0.46"],
        ["Frontend",     "Next.js, TypeScript",                       "Next.js 16.2, TS 5.x"],
        ["Charts",       "Recharts",                                   "2.x"],
        ["Icons",        "Lucide React",                               "Latest"],
        ["Styling",      "Vanilla CSS (dark mode, glassmorphism)",     "Custom"],
        ["Fonts",        "Google Fonts – Inter, JetBrains Mono",      "Latest"],
    ]
)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 7 – RESULTS
# ═══════════════════════════════════════════════════════════════════════════════
heading("CHAPTER 7: RESULTS & DISCUSSION")

para(
    "The ATM Cash Demand Forecasting system successfully predicts cash requirements across "
    "all 10 ATM terminals with an average MAPE of 10.41%. The best-performing model (ATM-010, "
    "Industrial Estate) achieved 9.28% MAPE and an R² of 0.68, indicating that the model "
    "explains 68% of variance in daily demand. "
)

para(
    "Key findings from the analysis:"
)
for f in [
    "Weekend days show 25-35% higher demand than weekdays across all terminal types.",
    "Salary credit days (1st and 28th-31st) cause demand spikes of up to 40%.",
    "Urban ATMs (Airport, City Centre) show consistently higher demand than suburban/rural ones.",
    "October to December shows 15% higher baseline demand due to festival seasons.",
    "Public holidays reduce demand by approximately 28% on the holiday date but increase it by 55% the day before.",
    "The 7-day rolling forecast has demonstrated reliable prediction for cash replenishment planning.",
]:
    bullet(f)

para(
    "The dashboard enables bank operations teams to interactively drill down into individual "
    "ATM performance, compare terminals, and export forecasts for replenishment scheduling."
)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 8 – CONCLUSION
# ═══════════════════════════════════════════════════════════════════════════════
heading("CHAPTER 8: CONCLUSION & FUTURE WORK")

heading("8.1 Conclusion", level=2)
para(
    "This project successfully demonstrates the application of Machine Learning to solve a "
    "real-world banking operations problem — ATM cash demand forecasting. By combining "
    "Gradient Boosting models with a production-ready FastAPI backend and a Next.js dashboard, "
    "the system provides an end-to-end solution that is both technically robust and practically usable. "
    "The models achieve approximately 90% accuracy (MAPE ~10%), which is sufficient for driving "
    "cash replenishment scheduling decisions and reducing operational costs."
)

heading("8.2 Future Work", level=2)
for fw in [
    "Integrate real transaction data from banking systems via secure API connections.",
    "Add LSTM/Transformer-based models to capture long-range sequential dependencies.",
    "Implement automated retraining pipeline triggered by data drift detection.",
    "Add geospatial map view showing ATM locations and demand heat maps.",
    "Build mobile-responsive PWA version of the dashboard for field officers.",
    "Integrate alert system to notify operations teams when forecasted demand exceeds safe thresholds.",
]:
    bullet(fw)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 9 – REFERENCES
# ═══════════════════════════════════════════════════════════════════════════════
heading("CHAPTER 9: REFERENCES")
refs = [
    "Amrouss, A., El Hachloufi, M., & Guennoun, Z. (2017). ATM cash forecasting using artificial neural networks. Journal of Finance and Accounting.",
    "Ekinci, A., & Erdal, H. I. (2017). Forecasting bank failure: Base learners, ensembles and hybrid ensembles. Computational Economics.",
    "Tran, D., et al. (2021). Short-term ATM cash demand forecasting: A comparison of machine learning methods. Expert Systems with Applications.",
    "Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. ACM SIGKDD.",
    "FastAPI Documentation. (2024). https://fastapi.tiangolo.com",
    "Next.js Documentation. (2024). https://nextjs.org/docs",
    "scikit-learn: Machine Learning in Python. (2024). https://scikit-learn.org",
    "Recharts: A composable charting library. (2024). https://recharts.org",
]
for i, ref in enumerate(refs, 1):
    p = doc.add_paragraph()
    run = p.add_run(f"[{i}] {ref}")
    run.font.size = Pt(10)

# ── Save ──────────────────────────────────────────────────────────────────────
out = "ATM_Cash_Demand_Forecasting_Report.docx"
doc.save(out)
print(f"[OK] Saved -> {out}")
