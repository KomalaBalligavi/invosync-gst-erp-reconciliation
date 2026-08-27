# InvoSync — AI-Agentic GST–ERP Invoice Reconciliation Platform

InvoSync is an enterprise-grade, **Gemini-First AI-Agentic application** designed to reconcile invoice records exported from a GST Portal (GSTR-2B/2A) with invoice records maintained in an organization's ERP system (SAP, Tally, Zoho, Oracle).

---

## 🚀 Quick Start Guide

### 1. Configure Google Gemini API Key
Create or open the `.env` file in the project root and add your Gemini API Key:

```bash
# In .env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 2. Start the Backend API Server
```powershell
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
*Backend API will run at `http://127.0.0.1:8000` (API Docs at `http://127.0.0.1:8000/docs`).*

### 3. Start the Frontend Application
```powershell
cd frontend
npm install
npm run dev
```
*Frontend will run at `http://localhost:5173`.*

---

## 🌟 Key Features & Workflow

1. **Dual Ingestion Engine**:
   - Ingests `.xlsx`, `.xls`, and `.csv` files across varying encodings (`utf-8`, `utf-8-sig`, `latin1`).
   - Includes **"Quick Load 18-Record Sample Dataset"** for 1-click end-to-end testing.
2. **Gemini AI Column Mapping**:
   - Google Gemini analyzes source headers and sample rows to infer equivalent canonical fields with zero heuristic fallback.
3. **Agentic Reconciliation Engine**:
   - Gemini reconciles candidate pairs based on user-provided instructions and mathematical tolerances.
   - Categorizes records into:
     - **(A) Exact Match**: 100% agreement on identifiers, dates, and amounts.
     - **(B) Partial Match**: High-confidence match with permissible differences (date drift, rounding diffs, fuzzy numbers, tax head swaps).
     - **(C) Unmatched / Discrepancy**: Isolated records missing in GST or ERP, or with significant irreconcilable variances.
4. **Discrepancy Inspection & AI Audit Trail**:
   - Drilldown modal displaying evidence-based **AI Remarks**, structured timestamped **Audit Trail Logs**, and field-level variance amounts.
5. **Multi-Tab Excel & CSV Export**:
   - Generates formatted Excel reports with 3 dedicated sheets:
     - **Executive Summary**
     - **Reconciliation Details**
     - **Discrepancies Log**

---

## 🏛️ Architecture & Directory Structure

```
invosync-gst-erp-reconciliation/
├── SDD.md                     # Software Design Document (Single Source of Truth)
├── README.md                  # Project overview & documentation
├── .env                       # Environment configuration (GEMINI_API_KEY)
├── .env.example               # Environment template
│
├── backend/                   # Python FastAPI Application
│   ├── requirements.txt       # Backend dependencies
│   └── app/
│       ├── main.py            # FastAPI entry point & middleware
│       ├── config.py          # Settings & environment loading
│       ├── models/            # Pydantic schemas (canonical, upload, mapping, config, reconciliation, reports)
│       ├── services/          # Business logic
│       │   ├── ingestion_service.py      # Tabular file reader (.xlsx, .xls, .csv)
│       │   ├── normalization_service.py  # GSTIN, date, number sanitization
│       │   ├── mapping_service.py        # Gemini AI column mapping
│       │   ├── matching_engine/          # Gemini-driven reconciliation orchestrator
│       │   ├── discrepancy_service.py    # Field-level variance calculator
│       │   ├── ai_review_service.py      # Grounded AI & audit remarks generator
│       │   └── reporting_service.py      # Multi-tab Excel & CSV exporter
│       └── api/v1/            # REST API routers (upload, mapping, reconcile, reports)
│
├── frontend/                  # React + Vite Application
│   ├── src/
│   │   ├── App.jsx            # 4-step reconciliation workflow container
│   │   ├── index.css          # Design system & dark theme styling
│   │   ├── components/        # FileUpload, MappingReview, MatchingConfig, ResultsDashboard, DiscrepancyModal, ReportExport
│   │   └── services/api.js    # API client
│
├── sample_data/               # Realistic 18-record interconnected test datasets (.csv & .xlsx)
└── tests/                     # Automated Test Suite (34 tests, 100% pass rate)
```

---

## 🧪 Running Automated Tests

Run the full backend test suite:
```powershell
python -m pytest tests/ -v
```
Run frontend production build verification:
```powershell
cd frontend
npm run build
```
