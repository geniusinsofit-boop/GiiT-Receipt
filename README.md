# GiiT Receipt App MVP

A simple Flask app to generate branded receipt PDFs for GiiT.

## Features

- Generate receipt PDF from a web form
- Auto receipt number: `GIIT-0001`, `GIIT-0002`, ...
- Client details: name, phone, email
- Payment details: amount, program, payment method
- Date and time stamping
- Branded layout for download
- Persistent receipt storage in SQLite

## Run Locally

1. Create a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

1. Install dependencies:

```powershell
pip install -r requirements.txt
```

1. Start the app:

```powershell
python app.py
```

1. Open `http://127.0.0.1:5000` in your browser.

## Add your logo

Drop your GiiT logo file as `static/logo.png` and the app will display it in the header. If the logo file is missing, a branded fallback text is shown instead.
