# BL Checker Desktop App

An **AI-powered Bill of Lading (BL) validation system** designed to automate export document verification. The application compares **Draft BLs** against **Approved BLs** and **Commercial Invoices** to identify inconsistencies, reduce manual checking time, and improve documentation accuracy.

Built with an **Electron + React desktop client** and a **FastAPI backend**, the system securely extracts document data using AI and validates it using a rule-based comparison engine while maintaining a complete audit trail.

---

## ✨ Features

- 📄 Upload multiple shipping documents
  - Approved BL
  - Draft BL
  - Commercial Invoice
  - Supporting Documents (optional)

- 🤖 AI-powered document data extraction

- ✅ Automatic validation of:
  - Shipper
  - Consignee
  - Notify Party
  - Vessel Details
  - Voyage Number
  - Port of Loading
  - Port of Discharge
  - Place of Delivery
  - HS Codes
  - Gross Weight
  - Net Weight
  - CBM
  - Package Details
  - Marks & Numbers
  - Freight Terms
  - Container Information
  - Seal Numbers

- 🔍 Intelligent discrepancy detection

- 📊 Detailed validation report

- 📝 Full audit trail of every document check

- 👥 User authentication and role management

- 🖥️ Cross-platform desktop application

---

# Tech Stack

## Desktop Client

- Electron
- React
- JavaScript
- Axios

## Backend

- FastAPI
- Python
- SQLAlchemy
- PostgreSQL

## AI

- Claude API
- Rule-based Validation Engine

## Database

- PostgreSQL

---

# Project Structure

```
bl-checker/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── extraction.py
│   │   ├── rules_engine.py
│   │   ├── models.py
│   │   └── ...
│   ├── requirements.txt
│   └── docker-compose.yml
│
├── desktop-client/
│   ├── electron/
│   ├── src/
│   ├── package.json
│   └── ...
│
└── README.md
```

---

# System Architecture

```
Desktop Client (Electron + React)
              │
              ▼
      FastAPI REST API
              │
      ┌───────┴────────┐
      ▼                ▼
 Claude API      PostgreSQL
(Document AI)     Audit Logs
              │
              ▼
      Validation Engine
              │
              ▼
      Validation Report
```

---

# How It Works

1. User logs into the desktop application.
2. Upload the required shipping documents.
3. The backend securely extracts structured data using AI.
4. The Rules Engine compares all extracted values.
5. Any mismatched fields are highlighted.
6. Results are displayed in a detailed validation report.
7. Every validation is stored in the audit database.

---

# Validation Process

The application validates critical shipping information including:

- Shipper
- Consignee
- Notify Party
- BL Number
- Invoice Number
- Vessel
- Voyage
- Ports
- Container Numbers
- Seal Numbers
- HS Codes
- Gross Weight
- Net Weight
- CBM
- Number of Packages
- Freight Terms
- Shipping Marks

---

# Installation

## Clone the Repository

```bash
git clone https://github.com/yourusername/bl-checker.git

cd bl-checker
```

---

## Backend Setup

Create a virtual environment.

```bash
python -m venv venv
```

Activate it.

Windows

```bash
venv\Scripts\activate
```

Linux / macOS

```bash
source venv/bin/activate
```

Install dependencies.

```bash
pip install -r requirements.txt
```

Start PostgreSQL using Docker.

```bash
docker compose up
```

Run the FastAPI server.

```bash
uvicorn app.main:app --reload
```

---

## Desktop Client Setup

```bash
cd desktop-client

npm install

npm start
```

---

# Build Desktop Application

Windows

```bash
npm run build-win
```

macOS

```bash
npm run build-mac
```

The installers will be generated inside the `dist/` directory.

---

# Security

- Claude API key is stored only on the backend.
- Secure authentication.
- Server-side AI processing.
- Complete audit logging.
- Role-based access control.
- No API keys exposed to desktop clients.

---

# Future Enhancements

- OCR fallback for scanned documents
- PDF report generation
- Email notifications
- Multi-language support
- AI-powered document correction suggestions
- Dashboard with analytics
- Bulk document validation
- Integration with ERP and shipping systems

---

# Screenshots

Add screenshots of:

- Login Screen
- Document Upload
- Validation Results
- Error Comparison View
- History Dashboard

---

# Contributing

Contributions, feature requests, and bug reports are welcome.

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Open a Pull Request

---

# License

This project is licensed under the MIT License.

---

# Author

**Nethra Divyani**

BSc (Hons) Software Engineering Graduate

Passionate about AI, Software Engineering, and Intelligent Automation for Logistics & Export Documentation.

---

⭐ If you found this project useful, consider giving it a star!
