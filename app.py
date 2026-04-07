import datetime
import io
import os
import sqlite3
import smtplib
import ssl
from email.message import EmailMessage

from flask import Flask, flash, redirect, render_template, request, send_file, url_for
from fpdf import FPDF
from werkzeug.utils import secure_filename

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "receipts.db")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
ALLOWED_FILE_EXTENSIONS = {"pdf", "doc", "docx", "xlsx", "csv", "txt", "png", "jpg", "jpeg"}

app = Flask(__name__)
app.secret_key = "replace-with-a-secure-key"

BRAND_COLOR = "#1E3A8A"

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS receipts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    receipt_no TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    phone TEXT,
    email TEXT,
    program TEXT,
    payment_method TEXT,
    amount REAL,
    amount_paid REAL,
    balance REAL,
    created_at TEXT
)
"""

CREATE_ITEMS_SQL = """
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    sku TEXT,
    price REAL,
    created_at TEXT
)
"""

CREATE_BANKING_SQL = """
CREATE TABLE IF NOT EXISTS banking (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    description TEXT NOT NULL,
    transaction_type TEXT NOT NULL,
    amount REAL,
    created_at TEXT
)
"""

CREATE_SETTINGS_SQL = """
CREATE TABLE IF NOT EXISTS settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    key TEXT NOT NULL UNIQUE,
    value TEXT NOT NULL,
    created_at TEXT,
    updated_at TEXT
)
"""

CREATE_CUSTOMERS_SQL = """
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    company TEXT,
    created_at TEXT
)
"""

CREATE_ESTIMATES_SQL = """
CREATE TABLE IF NOT EXISTS estimates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference TEXT NOT NULL,
    customer TEXT,
    total REAL,
    status TEXT,
    created_at TEXT
)
"""

CREATE_RETAINER_INVOICES_SQL = """
CREATE TABLE IF NOT EXISTS retainer_invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference TEXT NOT NULL,
    customer TEXT,
    total REAL,
    status TEXT,
    created_at TEXT
)
"""

CREATE_SALES_ORDERS_SQL = """
CREATE TABLE IF NOT EXISTS sales_orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference TEXT NOT NULL,
    customer TEXT,
    total REAL,
    status TEXT,
    created_at TEXT
)
"""

CREATE_INVOICES_SQL = """
CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference TEXT NOT NULL,
    customer TEXT,
    total REAL,
    status TEXT,
    created_at TEXT
)
"""

CREATE_CREDIT_NOTES_SQL = """
CREATE TABLE IF NOT EXISTS credit_notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference TEXT NOT NULL,
    customer TEXT,
    total REAL,
    reason TEXT,
    created_at TEXT
)
"""

CREATE_PURCHASES_SQL = """
CREATE TABLE IF NOT EXISTS purchases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference TEXT NOT NULL,
    vendor TEXT,
    total REAL,
    status TEXT,
    created_at TEXT
)
"""

CREATE_TIME_TRACKING_SQL = """
CREATE TABLE IF NOT EXISTS time_tracking (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    description TEXT NOT NULL,
    hours REAL,
    rate REAL,
    total REAL,
    created_at TEXT
)
"""

CREATE_DOCUMENTS_SQL = """
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    doc_type TEXT,
    notes TEXT,
    file_name TEXT,
    file_path TEXT,
    created_at TEXT
)
"""

BOOKS_MENU = [
    {
        "category": "Home",
        "items": [{"id": "home", "name": "Home"}],
    },
    {
        "category": "Management",
        "items": [
            {"id": "items", "name": "Items"},
            {"id": "inventory", "name": "Inventory"},
            {"id": "banking", "name": "Banking"},
            {"id": "bank-reconciliation", "name": "Bank Reconciliation"},
        ],
    },
    {
        "category": "Sales",
        "items": [
            {"id": "customers", "name": "Customers"},
            {"id": "estimates", "name": "Estimates"},
            {"id": "retainer-invoices", "name": "Retainer Invoices"},
            {"id": "sales-orders", "name": "Sales Orders"},
            {"id": "invoices", "name": "Invoices"},
            {"id": "credit-notes", "name": "Credit Notes"},
            {"id": "receivables", "name": "Receivables"},
        ],
    },
    {
        "category": "Purchases",
        "items": [
            {"id": "purchases", "name": "Purchases"},
            {"id": "payables", "name": "Payables"},
        ],
    },
    {
        "category": "Work",
        "items": [
            {"id": "time-tracking", "name": "Time Tracking"},
            {"id": "projects-accounting", "name": "Projects Accounting"},
        ],
    },
    {
        "category": "Finance",
        "items": [
            {"id": "accountant", "name": "For Accountants"},
            {"id": "reports", "name": "Reports"},
            {"id": "tax-compliance", "name": "Tax Compliance"},
        ],
    },
    {
        "category": "Automation",
        "items": [
            {"id": "workflow-automation", "name": "Workflow Automation"},
            {"id": "customization", "name": "Customization"},
        ],
    },
    {
        "category": "Integration",
        "items": [
            {"id": "integrations", "name": "Integrations"},
            {"id": "collaboration", "name": "Collaboration"},
        ],
    },
    {
        "category": "Global & Security",
        "items": [
            {"id": "scale-globally", "name": "Scale Globally"},
            {"id": "accounting-across-devices", "name": "Accounting Across Devices"},
            {"id": "security-privacy", "name": "Security & Privacy"},
        ],
    },
    {
        "category": "Documents",
        "items": [{"id": "documents", "name": "Documents"}],
    },
]

SECTION_TITLES = {
    "home": "Books of Account",
    "items": "Items",
    "inventory": "Inventory",
    "banking": "Banking",
    "bank-reconciliation": "Bank Reconciliation",
    "customers": "Customers",
    "estimates": "Estimates",
    "retainer-invoices": "Retainer Invoices",
    "sales-orders": "Sales Orders",
    "invoices": "Invoices",
    "credit-notes": "Credit Notes",
    "receivables": "Receivables",
    "purchases": "Purchases",
    "payables": "Payables",
    "time-tracking": "Time Tracking",
    "projects-accounting": "Projects Accounting",
    "accountant": "For Accountants",
    "reports": "Reports",
    "tax-compliance": "Tax Compliance",
    "workflow-automation": "Workflow Automation",
    "customization": "Customization",
    "integrations": "Integrations",
    "collaboration": "Collaboration",
    "scale-globally": "Scale Globally",
    "accounting-across-devices": "Accounting Across Devices",
    "security-privacy": "Security & Privacy",
    "documents": "Documents",
}

FEATURES = {
    "markup": {
        "title": "Markup Calculator",
        "description": "Calculate selling prices with markup percentages for profitable pricing.",
        "help": "Determine optimal selling prices by applying markup to cost prices, ensuring consistent profitability across products and services.",
        "benefits": [
            "Set competitive yet profitable prices.",
            "Maintain consistent margins across all offerings.",
            "Quickly adjust pricing for market changes."
        ]
    },
    "forecast": {
        "title": "Revenue Forecast",
        "description": "Project future revenue streams and growth patterns.",
        "help": "Use historical data and growth rates to forecast monthly revenue, helping with budgeting and strategic planning.",
        "benefits": [
            "Anticipate cash flow needs.",
            "Plan for expansion and hiring.",
            "Make data-driven business decisions."
        ]
    },
    "invoice-estimate": {
        "title": "Invoice & Estimate Generator",
        "description": "Create professional invoices and estimates instantly.",
        "help": "Generate customized invoices and estimates with your branding, terms, and payment details for quick client communication.",
        "benefits": [
            "Speed up billing processes.",
            "Present professional proposals.",
            "Track payment statuses easily."
        ]
    },
    "gst": {
        "title": "GST Calculator",
        "description": "Calculate Goods and Services Tax for Indian businesses.",
        "help": "Compute GST amounts for various tax slabs, ensuring compliance with Indian tax regulations.",
        "benefits": [
            "Avoid tax calculation errors.",
            "Prepare accurate tax filings.",
            "Understand tax implications on sales."
        ]
    },
    "vat": {
        "title": "VAT Calculator",
        "description": "Handle Value Added Tax calculations for UK businesses.",
        "help": "Calculate inclusive and exclusive VAT amounts, supporting both B2B and B2C transactions.",
        "benefits": [
            "Ensure VAT compliance.",
            "Price products correctly for tax.",
            "Simplify international trade calculations."
        ]
    },
    "paycheck": {
        "title": "Payroll Calculator",
        "description": "Calculate employee salaries and payroll taxes.",
        "help": "Determine net pay after deductions, taxes, and benefits for accurate payroll processing.",
        "benefits": [
            "Reduce payroll errors.",
            "Budget for labor costs.",
            "Provide transparent pay stubs."
        ]
    },
    "flatrate": {
        "title": "Flat Rate VAT Calculator",
        "description": "Calculate flat rate VAT schemes for small UK businesses.",
        "help": "Determine VAT liability under simplified flat rate schemes, reducing administrative burden.",
        "benefits": [
            "Simplify VAT obligations.",
            "Save on accounting costs.",
            "Focus on core business activities."
        ]
    },
    "corp": {
        "title": "Corporation Tax Calculator",
        "description": "Estimate corporation tax liabilities for businesses.",
        "help": "Calculate tax due on company profits, supporting financial planning and compliance.",
        "benefits": [
            "Plan for tax payments.",
            "Optimize profit distribution.",
            "Ensure regulatory compliance."
        ]
    },
    "furlough": {
        "title": "Furlough Calculator",
        "description": "Calculate government furlough scheme payments.",
        "help": "Determine eligible furlough payments during economic disruptions, ensuring proper claim submissions.",
        "benefits": [
            "Maximize government support.",
            "Maintain cash flow during downturns.",
            "Comply with scheme requirements."
        ]
    },
    "incometax": {
        "title": "Income Tax Calculator",
        "description": "Calculate personal or employee income tax.",
        "help": "Estimate tax liabilities based on income brackets and deductions for personal finance planning.",
        "benefits": [
            "Plan personal finances.",
            "Understand take-home pay.",
            "Optimize tax strategies."
        ]
    },
    "projectestimate": {
        "title": "Project Estimator",
        "description": "Estimate project costs and timelines.",
        "help": "Calculate project budgets, resource requirements, and profitability for better project management.",
        "benefits": [
            "Win more projects with accurate bids.",
            "Manage project profitability.",
            "Allocate resources effectively."
        ]
    },
    "w9": {
        "title": "W-9 Form Generator",
        "description": "Generate W-9 tax forms for US contractors.",
        "help": "Create compliant W-9 forms for tax identification and reporting purposes.",
        "benefits": [
            "Ensure tax compliance.",
            "Streamline contractor onboarding.",
            "Maintain proper documentation."
        ]
    },
    "payslip": {
        "title": "Payslip Generator",
        "description": "Create detailed employee payslips.",
        "help": "Generate comprehensive payslips showing earnings, deductions, and net pay for payroll transparency.",
        "benefits": [
            "Improve employee satisfaction.",
            "Reduce payroll disputes.",
            "Maintain compliance records."
        ]
    },
    "nps": {
        "title": "NPS Calculator",
        "description": "Calculate Net Promoter Score from customer feedback.",
        "help": "Measure customer loyalty and satisfaction through NPS calculations for business improvement.",
        "benefits": [
            "Track customer sentiment.",
            "Identify improvement areas.",
            "Drive customer-centric strategies."
        ]
    },
    "eps": {
        "title": "EPS Calculator",
        "description": "Calculate Earnings Per Share for investments.",
        "help": "Determine EPS values for stock analysis and investment decision-making.",
        "benefits": [
            "Evaluate investment opportunities.",
            "Compare company performance.",
            "Make informed financial decisions."
        ]
    },
    "gratuity": {
        "title": "Gratuity Calculator",
        "description": "Calculate employee gratuity payments.",
        "help": "Estimate gratuity amounts based on service years and salary for retirement planning.",
        "benefits": [
            "Plan retirement benefits.",
            "Budget for employee obligations.",
            "Ensure fair compensation."
        ]
    },
    "bonus": {
        "title": "Bonus Calculator",
        "description": "Calculate performance and statutory bonuses.",
        "help": "Determine bonus amounts based on company policies and performance metrics.",
        "benefits": [
            "Motivate employee performance.",
            "Control compensation costs.",
            "Align rewards with goals."
        ]
    },
    "hra": {
        "title": "HRA Calculator",
        "description": "Calculate House Rent Allowance exemptions.",
        "help": "Determine HRA tax benefits for employees receiving housing allowances.",
        "benefits": [
            "Optimize employee compensation.",
            "Reduce tax liabilities.",
            "Attract talent with benefits."
        ]
    },
}


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(CREATE_TABLE_SQL)
        conn.execute(CREATE_ITEMS_SQL)
        conn.execute(CREATE_BANKING_SQL)
        conn.execute(CREATE_SETTINGS_SQL)
        conn.execute(CREATE_CUSTOMERS_SQL)
        conn.execute(CREATE_ESTIMATES_SQL)
        conn.execute(CREATE_RETAINER_INVOICES_SQL)
        conn.execute(CREATE_SALES_ORDERS_SQL)
        conn.execute(CREATE_INVOICES_SQL)
        conn.execute(CREATE_CREDIT_NOTES_SQL)
        conn.execute(CREATE_PURCHASES_SQL)
        conn.execute(CREATE_TIME_TRACKING_SQL)
    conn.execute(CREATE_DOCUMENTS_SQL)
    conn.commit()
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    ensure_document_columns()
    ensure_receipt_columns()


def ensure_document_columns():
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(documents)")
        existing_columns = [row[1] for row in cursor.fetchall()]
        if "file_name" not in existing_columns:
            cursor.execute("ALTER TABLE documents ADD COLUMN file_name TEXT")
        if "file_path" not in existing_columns:
            cursor.execute("ALTER TABLE documents ADD COLUMN file_path TEXT")
        conn.commit()


def ensure_receipt_columns():
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(receipts)")
        existing_columns = [row[1] for row in cursor.fetchall()]
        if "amount_paid" not in existing_columns:
            cursor.execute("ALTER TABLE receipts ADD COLUMN amount_paid REAL DEFAULT 0")
        if "balance" not in existing_columns:
            cursor.execute("ALTER TABLE receipts ADD COLUMN balance REAL DEFAULT 0")
        conn.commit()


def get_books_home_metrics() -> dict:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM items')
        items_count = cursor.fetchone()[0]
        cursor.execute('SELECT COUNT(*) FROM customers')
        customers_count = cursor.fetchone()[0]
        cursor.execute('SELECT COALESCE(SUM(amount), 0) FROM banking')
        cash_balance = cursor.fetchone()[0]
        cursor.execute('SELECT COALESCE(SUM(total), 0) FROM invoices')
        receivables = cursor.fetchone()[0]
        cursor.execute('SELECT COALESCE(SUM(total), 0) FROM purchases')
        payables = cursor.fetchone()[0]
        cursor.execute('SELECT reference, customer, total, created_at FROM invoices ORDER BY created_at DESC LIMIT 3')
        recent_invoices = cursor.fetchall()
        cursor.execute('SELECT reference, vendor, total, created_at FROM purchases ORDER BY created_at DESC LIMIT 3')
        recent_purchases = cursor.fetchall()

    return {
        'items_count': items_count,
        'customers_count': customers_count,
        'cash_balance': cash_balance,
        'receivables': receivables,
        'payables': payables,
        'recent_invoices': recent_invoices,
        'recent_purchases': recent_purchases,
    }


def get_books_section_data(section: str):
    table_map = {
        'items': ('items', ['id', 'name', 'sku', 'price', 'created_at']),
        'banking': ('banking', ['id', 'description', 'transaction_type', 'amount', 'created_at']),
        'customers': ('customers', ['id', 'name', 'email', 'phone', 'company', 'created_at']),
        'estimates': ('estimates', ['id', 'reference', 'customer', 'total', 'status', 'created_at']),
        'retainer-invoices': ('retainer_invoices', ['id', 'reference', 'customer', 'total', 'status', 'created_at']),
        'sales-orders': ('sales_orders', ['id', 'reference', 'customer', 'total', 'status', 'created_at']),
        'invoices': ('invoices', ['id', 'reference', 'customer', 'total', 'status', 'created_at']),
        'credit-notes': ('credit_notes', ['id', 'reference', 'customer', 'total', 'reason', 'created_at']),
        'purchases': ('purchases', ['id', 'reference', 'vendor', 'total', 'status', 'created_at']),
        'time-tracking': ('time_tracking', ['id', 'description', 'hours', 'rate', 'total', 'created_at']),
        'documents': ('documents', ['id', 'title', 'doc_type', 'notes', 'created_at']),
    }
    if section not in table_map:
        return [], []

    table, columns = table_map[section]
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(f'SELECT {", ".join(columns)} FROM {table} ORDER BY created_at DESC')
        rows = cursor.fetchall()

    return rows, columns


def add_books_section_record(section: str, form_data: dict, files=None):
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    file_name = None
    file_path = None
    if section == 'documents' and files is not None:
        uploaded_file = files.get('file')
        if uploaded_file and uploaded_file.filename:
            filename = secure_filename(uploaded_file.filename)
            os.makedirs(UPLOAD_DIR, exist_ok=True)
            file_path = os.path.join(UPLOAD_DIR, filename)
            uploaded_file.save(file_path)
            file_name = filename

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        if section == 'items':
            cursor.execute('INSERT INTO items (name, sku, price, created_at) VALUES (?, ?, ?, ?)',
                           (form_data.get('name'), form_data.get('sku'), float(form_data.get('price') or 0), now))
        elif section == 'banking':
            cursor.execute('INSERT INTO banking (description, transaction_type, amount, created_at) VALUES (?, ?, ?, ?)',
                           (form_data.get('description'), form_data.get('transaction_type'), float(form_data.get('amount') or 0), now))
        elif section == 'customers':
            cursor.execute('INSERT INTO customers (name, email, phone, company, created_at) VALUES (?, ?, ?, ?, ?)',
                           (form_data.get('name'), form_data.get('email'), form_data.get('phone'), form_data.get('company'), now))
        elif section == 'estimates':
            cursor.execute('INSERT INTO estimates (reference, customer, total, status, created_at) VALUES (?, ?, ?, ?, ?)',
                           (form_data.get('reference'), form_data.get('customer'), float(form_data.get('total') or 0), form_data.get('status'), now))
        elif section == 'retainer-invoices':
            cursor.execute('INSERT INTO retainer_invoices (reference, customer, total, status, created_at) VALUES (?, ?, ?, ?, ?)',
                           (form_data.get('reference'), form_data.get('customer'), float(form_data.get('total') or 0), form_data.get('status'), now))
        elif section == 'sales-orders':
            cursor.execute('INSERT INTO sales_orders (reference, customer, total, status, created_at) VALUES (?, ?, ?, ?, ?)',
                           (form_data.get('reference'), form_data.get('customer'), float(form_data.get('total') or 0), form_data.get('status'), now))
        elif section == 'invoices':
            cursor.execute('INSERT INTO invoices (reference, customer, total, status, created_at) VALUES (?, ?, ?, ?, ?)',
                           (form_data.get('reference'), form_data.get('customer'), float(form_data.get('total') or 0), form_data.get('status'), now))
        elif section == 'credit-notes':
            cursor.execute('INSERT INTO credit_notes (reference, customer, total, reason, created_at) VALUES (?, ?, ?, ?, ?)',
                           (form_data.get('reference'), form_data.get('customer'), float(form_data.get('total') or 0), form_data.get('reason'), now))
        elif section == 'purchases':
            cursor.execute('INSERT INTO purchases (reference, vendor, total, status, created_at) VALUES (?, ?, ?, ?, ?)',
                           (form_data.get('reference'), form_data.get('vendor'), float(form_data.get('total') or 0), form_data.get('status'), now))
        elif section == 'time-tracking':
            hours = float(form_data.get('hours') or 0)
            rate = float(form_data.get('rate') or 0)
            total = hours * rate
            cursor.execute('INSERT INTO time_tracking (description, hours, rate, total, created_at) VALUES (?, ?, ?, ?, ?)',
                           (form_data.get('description'), hours, rate, total, now))
        elif section == 'documents':
            cursor.execute('INSERT INTO documents (title, doc_type, notes, file_name, file_path, created_at) VALUES (?, ?, ?, ?, ?, ?)',
                           (form_data.get('title'), form_data.get('doc_type'), form_data.get('notes'), file_name, file_path, now))
        conn.commit()


def get_books_sections():
    return BOOKS_MENU


def get_books_section_title(section: str) -> str:
    return SECTION_TITLES.get(section, 'Books')


def get_books_recent_activity():
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT reference, customer, total, created_at FROM invoices ORDER BY created_at DESC LIMIT 3')
        invoices = cursor.fetchall()
        cursor.execute('SELECT reference, vendor, total, created_at FROM purchases ORDER BY created_at DESC LIMIT 3')
        purchases = cursor.fetchall()
    return {'invoices': invoices, 'purchases': purchases}


def format_currency(value):
    try:
        return f"${float(value):,.2f}"
    except (TypeError, ValueError):
        return '$0.00'


def format_link(name):
    return name.replace(' ', '-').lower()


def format_label(key):
    return key.replace('_', ' ').title()


def format_date(value):
    return value


def format_receipt_no(receipt_id: int) -> str:
    return f"GIIT-{receipt_id:04d}"


def generate_receipt_pdf(data: dict) -> io.BytesIO:
    def format_amount(value: float) -> str:
        try:
            return f"UGX {float(value):,.2f}"
        except (TypeError, ValueError):
            return "UGX 0.00"

    # Get settings
    requested_font = get_setting("font_type", "Arial").strip()
    font_size = int(get_setting("font_size", "12"))
    font_color = get_setting("font_color", "#0f172a")
    logo_path = get_setting("logo_path", "static/logo.png")

    # Map user font selections to FPDF core fonts
    font_family_map = {
        "Arial": "Arial",
        "Helvetica": "Arial",
        "Times New Roman": "Times",
        "Times": "Times",
        "Georgia": "Times",
        "Courier": "Courier",
    }
    font_type = font_family_map.get(requested_font, "Arial")

    # Parse font color
    main_r, main_g, main_b = 15, 23, 42  # default
    if font_color.startswith("#") and len(font_color) == 7:
        try:
            main_r = int(font_color[1:3], 16)
            main_g = int(font_color[3:5], 16)
            main_b = int(font_color[5:7], 16)
        except ValueError:
            pass

    amount = float(data.get("amount", 0.0) or 0.0)
    program = data.get("program", "Course / Service")
    created_at = data.get("created_at", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Add logo at the top left
    try:
        resolved_logo_path = logo_path if os.path.isabs(logo_path) else os.path.join(BASE_DIR, logo_path)
        if not logo_path or not os.path.exists(resolved_logo_path):
            resolved_logo_path = os.path.join(BASE_DIR, "static", "logo.png")
        if os.path.exists(resolved_logo_path):
            pdf.image(resolved_logo_path, x=15, y=10, w=25, h=25)
    except Exception as e:
        print(f"Logo not found: {e}")  # Debug message

    # Adjust title position to accommodate logo
    pdf.set_xy(45, 15)  # Position after logo
    pdf.set_font(font_type, "B", font_size + 8)
    pdf.set_text_color(main_r, main_g, main_b)
    pdf.cell(0, 10, "GiiT Official Receipt", ln=True, align="L")
    
    pdf.set_xy(45, 25)  # Position subtitle
    pdf.set_font(font_type, "", max(8, font_size - 1))
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 8, "Turning Screen Time into Skill Time", ln=True, align="L")
    pdf.ln(15)

    pdf.set_draw_color(56, 65, 83)
    pdf.set_line_width(0.5)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(12)

    pdf.set_font(font_type, "B", font_size)
    pdf.set_text_color(main_r, main_g, main_b)
    pdf.cell(95, 7, f"Receipt No: {data['receipt_no']}", ln=0)
    pdf.cell(0, 7, f"Date: {created_at}", ln=1, align="R")
    pdf.ln(10)

    pdf.set_font(font_type, "B", font_size)
    pdf.set_text_color(56, 189, 248)
    pdf.cell(90, 6, "Your Company", ln=0)
    pdf.cell(0, 6, "Bill To", ln=1)

    pdf.set_font(font_type, "", font_size - 2)
    pdf.set_text_color(74, 85, 104)
    company_y = pdf.get_y()
    pdf.multi_cell(90, 6, "GiiT\nNational ICT Innovation Hub\nNakawa, Kampala, Uganda\nsupport@giitlearn.com")
    pdf.set_xy(110, company_y)
    bill_text = f"{data.get('name', '')}"
    if data.get('phone'):
        bill_text += f"\n{data.get('phone')}"
    if data.get('email'):
        bill_text += f"\n{data.get('email')}"
    bill_text += f"\n{program}"
    pdf.multi_cell(0, 6, bill_text)

    pdf.ln(10)
    pdf.set_font(font_type, "B", font_size)
    pdf.set_fill_color(15, 23, 42)
    pdf.set_text_color(255)
    pdf.cell(80, 10, "Description", border=1, align="C", fill=True)
    pdf.cell(25, 10, "Qty", border=1, align="C", fill=True)
    pdf.cell(35, 10, "Rate", border=1, align="C", fill=True)
    pdf.cell(25, 10, "Tax", border=1, align="C", fill=True)
    pdf.cell(35, 10, "Amount", border=1, ln=1, align="C", fill=True)

    pdf.set_font(font_type, "", font_size)
    pdf.set_text_color(main_r, main_g, main_b)
    pdf.cell(80, 10, program, border=1)
    pdf.cell(25, 10, "1", border=1, align="C")
    pdf.cell(35, 10, format_amount(amount), border=1, align="R")
    pdf.cell(25, 10, "0%", border=1, align="C")
    pdf.cell(35, 10, format_amount(amount), border=1, ln=1, align="R")

    pdf.ln(6)
    pdf.set_font(font_type, "", font_size)
    pdf.cell(140, 8, "Sub Total", border=0, align="R")
    pdf.cell(35, 8, format_amount(amount), border=1, ln=1, align="R")
    pdf.cell(140, 8, "Tax", border=0, align="R")
    pdf.cell(35, 8, format_amount(0.0), border=1, ln=1, align="R")
    pdf.cell(140, 8, "Amount Paid", border=0, align="R")
    pdf.cell(35, 8, format_amount(data.get('amount_paid', 0.0)), border=1, ln=1, align="R")
    pdf.cell(140, 8, "Balance", border=0, align="R")
    pdf.cell(35, 8, format_amount(data.get('balance', 0.0)), border=1, ln=1, align="R")

    pdf.set_font(font_type, "B", font_size + 2)
    pdf.cell(140, 10, "Total", border=0, align="R")
    pdf.cell(35, 10, format_amount(amount), border=1, ln=1, align="R")

    pdf.ln(12)
    pdf.set_font(font_type, "B", font_size + 2)
    pdf.set_text_color(main_r, main_g, main_b)
    pdf.cell(0, 8, "Thank you for choosing GiiT.", ln=1)
    pdf.set_font(font_type, "", font_size)
    pdf.set_text_color(74, 85, 104)
    pdf.multi_cell(0, 5, "This receipt confirms the payment received for the selected program. Keep this receipt for your records.")

    buffer = io.BytesIO()
    pdf_bytes = pdf.output(dest="S")
    if isinstance(pdf_bytes, str):
        pdf_bytes = pdf_bytes.encode("latin-1")
    buffer.write(pdf_bytes)
    buffer.seek(0)
    return buffer


def get_dashboard_metrics() -> dict:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*), COALESCE(SUM(amount), 0), COALESCE(AVG(amount), 0) FROM receipts")
        total_count, total_revenue, avg_amount = cursor.fetchone()
        cursor.execute("SELECT program, COUNT(*) FROM receipts WHERE program != '' GROUP BY program ORDER BY COUNT(*) DESC LIMIT 5")
        top_programs = cursor.fetchall()
        cursor.execute("SELECT receipt_no, name, amount, created_at FROM receipts ORDER BY created_at DESC LIMIT 5")
        recent_receipts = cursor.fetchall()

    return {
        "total_count": total_count,
        "total_revenue": total_revenue,
        "avg_amount": avg_amount,
        "top_programs": top_programs,
        "recent_receipts": recent_receipts,
    }


def get_setting(key, default=""):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = cursor.fetchone()
        return row[0] if row else default


def set_setting(key, value):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        now = datetime.datetime.now().isoformat()
        cursor.execute("""
            INSERT OR REPLACE INTO settings (key, value, created_at, updated_at)
            VALUES (?, ?, COALESCE((SELECT created_at FROM settings WHERE key = ?), ?), ?)
        """, (key, value, key, now, now))
        conn.commit()


def get_receipt(receipt_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM receipts WHERE id = ?", (receipt_id,))
        row = cursor.fetchone()
    return dict(row) if row else None


def get_smtp_config():
    server = os.environ.get("SMTP_SERVER") or get_setting("smtp_server", "")
    if not server:
        return None
    port_str = os.environ.get("SMTP_PORT") or get_setting("smtp_port", "587")
    try:
        port = int(port_str)
    except ValueError:
        port = 587
    username = os.environ.get("SMTP_USERNAME") or get_setting("smtp_username", "")
    password = os.environ.get("SMTP_PASSWORD") or get_setting("smtp_password", "")
    from_email = os.environ.get("SMTP_FROM_EMAIL") or get_setting("smtp_from_email", username)
    raw_use_ssl = os.environ.get("SMTP_USE_SSL")
    if raw_use_ssl is None:
        raw_use_ssl = get_setting("smtp_use_ssl", "false")
    raw_use_tls = os.environ.get("SMTP_USE_TLS")
    if raw_use_tls is None:
        raw_use_tls = get_setting("smtp_use_tls", "true")

    return {
        "server": server,
        "port": port,
        "username": username,
        "password": password,
        "from_email": from_email,
        "use_ssl": str(raw_use_ssl).lower() in ("true", "1", "yes", "on"),
        "use_tls": str(raw_use_tls).lower() in ("true", "1", "yes", "on"),
    }


def send_receipt_via_email(receipt):
    smtp_config = get_smtp_config()
    if not smtp_config:
        return False, "SMTP settings are not configured. Set SMTP_SERVER and SMTP_USERNAME in the environment."

    recipient = receipt.get("email")
    if not recipient:
        return False, "Client email is missing on this receipt."

    pdf_file = generate_receipt_pdf(receipt)
    pdf_bytes = pdf_file.getvalue()
    filename = f"GIIT_receipt_{receipt['receipt_no']}.pdf"

    message = EmailMessage()
    message["Subject"] = f"Your GiiT Receipt {receipt['receipt_no']}"
    message["From"] = smtp_config["from_email"]
    message["To"] = recipient
    message.set_content(
        f"Hello,\n\nPlease find attached your receipt {receipt['receipt_no']} for {receipt.get('program', 'Course / Service')}.\n\nThank you,\nGiiT"
    )
    message.add_attachment(pdf_bytes, maintype="application", subtype="pdf", filename=filename)

    try:
        if smtp_config["use_ssl"]:
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(smtp_config["server"], smtp_config["port"], context=context) as server:
                if smtp_config["username"] and smtp_config["password"]:
                    server.login(smtp_config["username"], smtp_config["password"])
                server.send_message(message)
        else:
            with smtplib.SMTP(smtp_config["server"], smtp_config["port"]) as server:
                if smtp_config["use_tls"]:
                    server.starttls(context=ssl.create_default_context())
                if smtp_config["username"] and smtp_config["password"]:
                    server.login(smtp_config["username"], smtp_config["password"])
                server.send_message(message)
    except Exception as exc:
        return False, str(exc)

    return True, "Email sent successfully."


@app.route("/receipts", methods=["GET"])
def receipts():
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, receipt_no, name, program, payment_method, amount, amount_paid, balance, created_at FROM receipts ORDER BY created_at DESC")
        receipts = cursor.fetchall()
    return render_template("receipts.html", active_page="receipts", receipts=receipts)


@app.route("/receipt/<int:receipt_id>", methods=["GET"])
def receipt_preview(receipt_id):
    receipt = get_receipt(receipt_id)
    if not receipt:
        flash("Receipt not found.", "error")
        return redirect(url_for("receipts"))

    logo_path = get_setting("logo_path", "static/logo.png")
    logo_filename = os.path.basename(logo_path)
    logo_url = url_for("static", filename=logo_filename)

    # Build share links
    download_url = url_for("download_receipt", receipt_id=receipt["id"], _external=True)
    whatsapp_phone = "".join(ch for ch in (receipt.get("phone") or "") if ch.isdigit())

    email_subject = f"GiiT Receipt {receipt['receipt_no']}"
    email_body = (
        f"Hello,\n\nYour receipt {receipt['receipt_no']} is ready.\n"
        f"Program: {receipt.get('program', 'Course / Service')}\n"
        f"Amount: UGX {float(receipt.get('amount', 0.0)):.2f}\n"
        f"Date: {receipt.get('created_at')}\n\n"
        f"Download here: {download_url}\n"
    )
    whatsapp_message = (
        f"Hello! Your GiiT receipt {receipt['receipt_no']} is ready.\n"
        f"Program: {receipt.get('program', 'Course / Service')}\n"
        f"Amount: UGX {float(receipt.get('amount', 0.0)):.2f}\n"
        f"Date: {receipt.get('created_at')}\n"
        f"Download: {download_url}"
    )

    return render_template(
        "receipt_preview.html",
        active_page="receipts",
        receipt=receipt,
        logo_url=logo_url,
        email_subject=email_subject,
        email_body=email_body,
        whatsapp_phone=whatsapp_phone,
        whatsapp_message=whatsapp_message,
    )


@app.route("/receipts/<int:receipt_id>/download", methods=["GET"])
def download_receipt(receipt_id):
    receipt = get_receipt(receipt_id)
    if not receipt:
        flash("Receipt not found.", "error")
        return redirect(url_for("receipts"))

    pdf_file = generate_receipt_pdf(receipt)
    filename = f"GIIT_receipt_{receipt['receipt_no']}.pdf"
    return send_file(
        pdf_file,
        as_attachment=True,
        download_name=filename,
        mimetype="application/pdf",
        max_age=0,
    )


@app.route("/receipt/<int:receipt_id>/share/email", methods=["POST"])
def share_receipt_email(receipt_id):
    receipt = get_receipt(receipt_id)
    if not receipt:
        flash("Receipt not found.", "error")
        return redirect(url_for("receipts"))

    success, message = send_receipt_via_email(receipt)
    if success:
        flash(message, "success")
    else:
        flash(f"Failed to send email: {message}", "error")
    return redirect(url_for("receipt_preview", receipt_id=receipt_id))


@app.route("/receipts/<int:receipt_id>/edit", methods=["GET", "POST"])
def edit_receipt(receipt_id):
    receipt = get_receipt(receipt_id)
    if not receipt:
        flash("Receipt not found.", "error")
        return redirect(url_for("receipts"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        program = request.form.get("program", "").strip()
        payment_method = request.form.get("payment_method", "").strip()
        amount_text = request.form.get("amount", "0").strip()
        amount_paid_text = request.form.get("amount_paid", "").strip()

        if not name or not amount_text:
            flash("Name and amount are required.", "error")
            return redirect(url_for("edit_receipt", receipt_id=receipt_id))

        try:
            amount = float(amount_text)
        except ValueError:
            flash("Please enter a valid amount to be paid.", "error")
            return redirect(url_for("edit_receipt", receipt_id=receipt_id))

        amount_paid = receipt.get("amount_paid") or 0.0
        if amount_paid_text:
            try:
                amount_paid = float(amount_paid_text)
            except ValueError:
                flash("Please enter a valid amount paid.", "error")
                return redirect(url_for("edit_receipt", receipt_id=receipt_id))

        balance_text = request.form.get("balance", "").strip()
        balance = receipt.get("balance") or 0.0
        if balance_text:
            try:
                balance = float(balance_text)
            except ValueError:
                flash("Please enter a valid balance.", "error")
                return redirect(url_for("edit_receipt", receipt_id=receipt_id))

        created_at_value = request.form.get("created_at", "").strip()
        created_at = receipt.get("created_at")
        if created_at_value:
            parsed_date = parse_created_at(created_at_value)
            if not parsed_date:
                flash("Please enter a valid date.", "error")
                return redirect(url_for("edit_receipt", receipt_id=receipt_id))
            created_at = parsed_date

        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE receipts SET name = ?, phone = ?, email = ?, program = ?, payment_method = ?, amount = ?, amount_paid = ?, balance = ?, created_at = ? WHERE id = ?",
                (name, phone, email, program, payment_method, amount, amount_paid, balance, created_at, receipt_id),
            )
            conn.commit()

        flash("Receipt updated successfully.", "success")
        return redirect(url_for("receipts"))

    return render_template("receipt_form.html", active_page="receipts", receipt=receipt)


@app.route("/receipts/<int:receipt_id>/delete", methods=["POST"])
def delete_receipt(receipt_id):
    receipt = get_receipt(receipt_id)
    if not receipt:
        flash("Receipt not found.", "error")
        return redirect(url_for("receipts"))

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM receipts WHERE id = ?", (receipt_id,))
        conn.commit()

    flash(f"Receipt {receipt['receipt_no']} deleted.", "success")
    return redirect(url_for("receipts"))


@app.route("/", methods=["GET"])
def index():
    return redirect(url_for("dashboard"))


@app.route("/receipt-generator", methods=["GET"])
def receipt_generator():
    return render_template(
        "receipt_generator.html",
        active_page="receipt_generator",
        current_date=datetime.datetime.now().strftime("%Y-%m-%d"),
    )


def parse_created_at(value):
    if not value:
        return None
    try:
        return datetime.datetime.fromisoformat(value).strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None


@app.route("/receipt-settings", methods=["GET", "POST"])
def receipt_settings():
    if request.method == "POST":
        # Save settings
        font_type = request.form.get("font_type", "Arial")
        font_size = request.form.get("font_size", "12")
        font_color = request.form.get("font_color", "#0f172a")
        copies = request.form.get("copies", "1")
        smtp_server = request.form.get("smtp_server", "").strip()
        smtp_port = request.form.get("smtp_port", "587").strip()
        smtp_username = request.form.get("smtp_username", "").strip()
        smtp_password = request.form.get("smtp_password", "").strip()
        smtp_from_email = request.form.get("smtp_from_email", "").strip()
        smtp_use_tls = "true" if request.form.get("smtp_use_tls") == "on" else "false"
        smtp_use_ssl = "true" if request.form.get("smtp_use_ssl") == "on" else "false"
        
        set_setting("font_type", font_type)
        set_setting("font_size", font_size)
        set_setting("font_color", font_color)
        set_setting("copies", copies)
        set_setting("smtp_server", smtp_server)
        set_setting("smtp_port", smtp_port)
        set_setting("smtp_username", smtp_username)
        if smtp_password:
            set_setting("smtp_password", smtp_password)
        set_setting("smtp_from_email", smtp_from_email or smtp_username)
        set_setting("smtp_use_tls", smtp_use_tls)
        set_setting("smtp_use_ssl", smtp_use_ssl)
        
        # Handle logo upload
        if "logo" in request.files:
            logo_file = request.files["logo"]
            if logo_file and logo_file.filename:
                filename = secure_filename(logo_file.filename)
                logo_path = os.path.join("static", filename)
                logo_file.save(logo_path)
                set_setting("logo_path", logo_path)
        
        flash("Settings saved successfully!", "success")
        return redirect(url_for("receipt_settings"))
    
    # Get current settings for display
    settings = {
        "font_type": get_setting("font_type", "Arial"),
        "font_size": get_setting("font_size", "12"),
        "font_color": get_setting("font_color", "#0f172a"),
        "copies": get_setting("copies", "1"),
        "logo_path": get_setting("logo_path", ""),
        "smtp_server": get_setting("smtp_server", ""),
        "smtp_port": get_setting("smtp_port", "587"),
        "smtp_username": get_setting("smtp_username", ""),
        "smtp_password": get_setting("smtp_password", ""),
        "smtp_from_email": get_setting("smtp_from_email", ""),
        "smtp_use_tls": get_setting("smtp_use_tls", "true"),
        "smtp_use_ssl": get_setting("smtp_use_ssl", "false"),
    }
    
    return render_template("receipt_settings.html", active_page="receipt_settings", settings=settings)


@app.route("/feature/<feature_id>", methods=["GET"])
def feature(feature_id):
    feature_info = FEATURES.get(feature_id)
    if not feature_info:
        flash("Feature not found.", "error")
        return redirect(url_for("dashboard"))
    return render_template(
        "tool_feature.html",
        active_page=feature_id,
        feature_id=feature_id,
        feature_title=feature_info["title"],
        feature_description=feature_info["description"],
        feature_help=feature_info.get("help", ""),
        feature_benefits=feature_info.get("benefits", []),
    )


@app.route("/dashboard", methods=["GET"])
def dashboard():
    metrics = get_dashboard_metrics()
    return render_template("dashboard.html", active_page="dashboard", features=FEATURES, **metrics)


@app.route("/all-features", methods=["GET"])
def all_features():
    return render_template("all_features.html", active_page="all-features", features=FEATURES)


@app.route("/books", methods=["GET"])
def books():
    return redirect(url_for('books_section', section='home'))


@app.route("/books/<section>", methods=["GET"])
def books_section(section):
    if section not in SECTION_TITLES:
        flash("Books section not found.", "error")
        return redirect(url_for('books'))

    active_section = section
    title = get_books_section_title(section)
    sections = get_books_sections()
    data = []
    columns = []
    metrics = None
    recent_activity = None

    if section == 'home':
        metrics = get_books_home_metrics()
        recent_activity = get_books_recent_activity()
    elif section == 'accountant':
        metrics = get_books_home_metrics()
    elif section == 'reports':
        metrics = get_books_home_metrics()
    else:
        data, columns = get_books_section_data(section)

    return render_template(
        "books.html",
        active_page="books",
        active_section=active_section,
        sections=sections,
        section_title=title,
        data=data,
        columns=columns,
        metrics=metrics,
        recent_activity=recent_activity,
    )


@app.route("/books/<section>/add", methods=["POST"])
def books_add(section):
    if section not in SECTION_TITLES or section in ['home', 'accountant', 'reports', 'receivables', 'payables', 'tax-compliance', 'workflow-automation', 'customization', 'integrations', 'collaboration', 'scale-globally', 'accounting-across-devices', 'security-privacy']:
        flash("Cannot add record to this section.", "error")
        return redirect(url_for('books_section', section=section))

    form_data = request.form.to_dict()
    add_books_section_record(section, form_data, request.files)
    flash(f"{get_books_section_title(section)} saved.", "success")
    return redirect(url_for('books_section', section=section))


@app.route("/generate", methods=["POST"])
def generate():
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip()
    program = request.form.get("program", "").strip()
    payment_method = request.form.get("payment_method", "").strip()
    amount_text = request.form.get("amount", "0").strip()
    amount_paid_text = request.form.get("amount_paid", "").strip()
    balance_text = request.form.get("balance", "").strip()
    created_at_value = request.form.get("created_at", "").strip()

    if not name or not amount_text:
        flash("Name and amount are required.", "error")
        return redirect(url_for("receipt_generator"))

    try:
        amount = float(amount_text)
    except ValueError:
        flash("Please enter a valid amount to be paid.", "error")
        return redirect(url_for("receipt_generator"))

    amount_paid = 0.0
    if amount_paid_text:
        try:
            amount_paid = float(amount_paid_text)
        except ValueError:
            flash("Please enter a valid amount paid.", "error")
            return redirect(url_for("receipt_generator"))

    balance = 0.0
    if balance_text:
        try:
            balance = float(balance_text)
        except ValueError:
            flash("Please enter a valid balance.", "error")
            return redirect(url_for("receipt_generator"))

    created_at = parse_created_at(created_at_value)
    if created_at_value and not created_at:
        flash("Please enter a valid date.", "error")
        return redirect(url_for("receipt_generator"))
    created_at = created_at or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO receipts (receipt_no, name, phone, email, program, payment_method, amount, amount_paid, balance, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                       ("", name, phone, email, program, payment_method, amount, amount_paid, balance, created_at))
        receipt_id = cursor.lastrowid
        if receipt_id is None:
            flash("Failed to create receipt.", "error")
            return redirect(url_for("receipt_generator"))
        receipt_id = int(receipt_id)
        receipt_no = format_receipt_no(receipt_id)
        cursor.execute("UPDATE receipts SET receipt_no = ? WHERE id = ?", (receipt_no, receipt_id))
        conn.commit()

    flash("Receipt saved. Preview it before printing.", "success")
    return redirect(url_for("receipt_preview", receipt_id=receipt_id))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
