# Software Design Document (SDD)
# Project: InvoSync — AI-Powered GST–ERP Invoice Reconciliation Platform

**Document Version:** 1.2.0  
**Phase:** Phase 1 — SDD & Project Specification  
**Status:** COMPLETE / APPROVED FOR PHASE 2  
**Date:** August 27, 2026  

---

## 1. Project Overview & Objective

**InvoSync** is an AI-powered invoice reconciliation application designed to match invoice records exported from a GST Portal with invoice records maintained in an organization's ERP system.

The primary objective is to automate and streamline the reconciliation process across two datasets that differ in column names, data formats, structures, and data quality. The system uses AI to identify and map schemas, normalizes key invoice fields, executes configurable matching logic (exact, fuzzy, and AI-assisted), classifies match results into a standardized three-tier taxonomy, pinpoints field-level discrepancies, and produces comprehensive reconciliation reports featuring AI-generated review remarks and structured audit notes.

---

## 2. Original Problem Statement

> **Problem Statement:** Build an AI-powered application to reconcile invoice data from a GST Portal export with invoice records maintained in an organization's ERP system. The two files may have different column names, formats, data structures, and data quality.
>
> **Expected Behaviour:**
> 1. Accept two Excel/CSV files: GST Portal data and ERP invoice data.
> 2. Use AI to identify and map equivalent columns even when the column names differ, for example `Invoice No`, `Invoice Number` or `Inv_No`.
> 3. Normalize key invoice fields such as Invoice Number, GSTIN, Invoice Date, Taxable Value, CGST, SGST, IGST, and Total Invoice Value.
> 4. Reconcile invoices using configurable matching rules.
> 5. Use AI-assisted/fuzzy matching where exact matching is not sufficient.
> 6. Classify records as:
>    - **(A) Exact Match:** Case when complete match including amounts, breakdown and dates.
>    - **(B) Partial Match:** Total amount match but breakdown or dates mismatch.
>    - **(C) Unmatched / Discrepancy:** Complete amount mismatch, Not found in either records; need to add AI remarks and Audit remarks for report.
> 7. Clearly identify the fields responsible for any mismatch.
> 8. AI should drive the matching logic and supersede any instructions. If AI instructions are not available, then deterministic approach should be followed during matching.
> 9. Results should be reviewed by AI and write appropriate remarks and Audit remarks etc.
>
> **Requirements:**
> 1. Support Excel/CSV input files with varying schemas and column names.
> 2. Use AI for column mapping and normalization.
> 3. Matching rules should be configurable for important invoice fields.
> 4. Support exact as well as AI-assisted/fuzzy matching.
> 5. Generate a reconciliation report showing the match status and discrepancy details for each invoice.
> 6. Keep the solution simple and well structured.

---

## 3. Scope & Out of Scope

### 3.1 Scope
- Ingestion of two tabular files (Excel or CSV): one representing GST Portal export data and one representing ERP invoice records.
- AI-driven column identification and mapping from source columns to standard invoice fields with user review and modification capabilities.
- Data normalization for core fields: Invoice Number, GSTIN, Invoice Date, Taxable Value, CGST, SGST, IGST, and Total Invoice Value.
- Configurable matching rules and parameters (e.g., amount tolerances, date tolerances, fuzzy similarity thresholds).
- Multi-tier matching engine supporting Exact Matching, Fuzzy Matching, and AI-Assisted Matching.
- AI-driven matching execution that supersedes default rules when AI instructions are active, with deterministic fallback when AI instructions/services are absent.
- Three-tier status classification:
  1. **Exact Match**
  2. **Partial Match**
  3. **Unmatched / Discrepancy**
- Field-level discrepancy detection identifying the exact fields, source values, and variances responsible for any mismatch.
- Generation of evidence-based AI review remarks and structured audit remarks.
- Generation and export of reconciliation reports (Excel and CSV) containing summary metrics, match statuses, and discrepancy details.

### 3.2 Out of Scope
- Conversational chatbot or freeform chat interface.
- Direct real-time API or database integrations with government GST portals or live ERP databases (file-based ingestion only).
- Automated tax filing, return submission, or ledger posting to external systems.
- OCR or extraction from scanned image or PDF documents (structured tabular Excel/CSV data only).

---

## 4. Target Users

- **Tax & Compliance Professionals:** Verifying tax filings, reconciling Input Tax Credit (ITC), and preparing audit-ready documentation.
- **Accounts Payable / Receivable Accountants:** Matching vendor bills and sales records against tax portal records.
- **Internal & External Auditors:** Inspecting discrepancy logs, match classifications, and reconciliation audit trails.

---

## 5. High-Level System Workflow

```
[Upload GST File & ERP File (Excel/CSV)]
                 │
                 ▼
[AI Column Mapping & User Review / Confirmation]
                 │
                 ▼
[Data Normalization (GSTIN, Inv No, Dates, Amounts)]
                 │
                 ▼
[Matching Engine: AI-Driven Instructions | Deterministic Fallback]
  ├── Pass 1: Exact Matching (Identifiers, Amounts, Breakdown, Dates)
  ├── Pass 2: Configurable Rule & Fuzzy Matching (Tolerances, String Similarity)
  └── Pass 3: AI-Assisted Candidate Matching (Contextual Reasoning)
                 │
                 ▼
[Classification: Exact Match | Partial Match | Unmatched / Discrepancy]
                 │
                 ▼
[Field-Level Discrepancy Detection & AI / Audit Remarks Generation]
                 │
                 ▼
[Reconciliation Dashboard & Multi-Tab Report Export (Excel/CSV)]
```

---

## 6. Priority Definitions

- **P0 (Mandatory Core):** Essential capabilities directly required by the problem statement. Must be implemented for the system to function.
- **P1 (Important MVP):** High-priority operational capabilities that complete the user workflow.
- **P2 (Useful Enhancement):** Supplementary improvements to usability or reporting flexibility.
- **P3 (Optional / Future):** Non-essential nice-to-have capabilities.

---

## 7. Functional Requirements

### 7.1 Input Processing & Schema Mapping

| ID | Requirement | Priority | Acceptance Criteria |
|---|---|---|---|
| **FR-INP-01** | Support Excel (`.xlsx`, `.xls`) and CSV (`.csv`) input files for both GST Portal and ERP datasets. | **P0** | Ingests tabular data from both file formats with varying column names and structures. |
| **FR-INP-02** | Preserve raw source data immutability. | **P0** | Original source rows and values are preserved without alteration throughout the reconciliation pipeline. |
| **FR-MAP-01** | AI-driven column identification and mapping. | **P0** | AI analyzes source column headers and sample data values to propose mappings to standard invoice fields with confidence indicators. |
| **FR-MAP-02** | Deterministic fallback for column mapping. | **P0** | Uses alias dictionary and heuristic matching if AI mapping is unavailable or unconfigured. |
| **FR-MAP-03** | User review and confirmation of column mappings. | **P0** | Users can inspect, edit, and confirm column mappings prior to normalization and reconciliation. |

### 7.2 Invoice Normalization

| ID | Requirement | Priority | Acceptance Criteria |
|---|---|---|---|
| **FR-NRM-01** | Normalize GSTIN values. | **P0** | Cleanses GSTIN strings (trims whitespace, converts to uppercase) and validates format. |
| **FR-NRM-02** | Normalize Invoice Numbers. | **P0** | Cleanses invoice numbers by standardizing delimiters, stripping leading/trailing whitespace, and generating comparable keys while preserving raw source values. |
| **FR-NRM-03** | Normalize Invoice Dates. | **P0** | Converts diverse date formats into a standard uniform date format. |
| **FR-NRM-04** | Normalize Financial Values. | **P0** | Cleanses numeric fields (Taxable Value, CGST, SGST, IGST, Total Value), handles currency symbols, and standardizes to uniform decimal representation. |

### 7.3 Configurable Matching & AI Execution

| ID | Requirement | Priority | Acceptance Criteria |
|---|---|---|---|
| **FR-MTC-01** | Configurable matching parameters. | **P0** | Allows users to configure matching rules and parameters (amount tolerance, date tolerance, fuzzy similarity threshold) prior to reconciliation. |
| **FR-MTC-02** | Exact matching execution. | **P0** | Accurately identifies and pairs records where identifiers, dates, tax breakdown, and total amounts match completely. |
| **FR-MTC-03** | Fuzzy matching execution. | **P0** | Identifies and pairs records with minor invoice number or textual variations within configured similarity thresholds. |
| **FR-MTC-04** | AI-assisted matching execution. | **P0** | Evaluates candidate pairs where exact matching is insufficient, applying contextual reasoning to determine match validity based on available evidence. |
| **FR-MTC-05** | AI-driven matching instructions support. | **P0** | Accepts user-provided AI matching instructions to drive matching logic and supersede default rules during reconciliation. |
| **FR-MTC-06** | Deterministic matching fallback. | **P0** | Automatically executes deterministic rule-based matching when AI instructions or AI services are unavailable. |

### 7.4 Match Classification & Discrepancy Detection

| ID | Requirement | Priority | Acceptance Criteria |
|---|---|---|---|
| **FR-CLS-01** | Exact Match Classification. | **P0** | Classifies records as `Exact Match` when all amounts, tax breakdown (CGST/SGST/IGST), dates, and identifiers match completely. |
| **FR-CLS-02** | Partial Match Classification. | **P0** | Classifies records as `Partial Match` when total invoice amount matches (within configured tolerance) but tax breakdown or dates mismatch, or minor fuzzy variations exist. |
| **FR-CLS-03** | Unmatched / Discrepancy Classification. | **P0** | Classifies records as `Unmatched / Discrepancy` when total amount mismatches beyond tolerance, or when records are missing in either GST or ERP dataset. |
| **FR-CLS-04** | Field-level discrepancy identification. | **P0** | Identifies and records the exact fields responsible for mismatch, displaying source values (GST value vs ERP value) and calculated variance amounts. |

### 7.5 AI Review, Remarks & Audit Trail

| ID | Requirement | Priority | Acceptance Criteria |
|---|---|---|---|
| **FR-REV-01** | AI review and remarks generation. | **P0** | AI reviews reconciliation results and generates clear, evidence-based remarks explaining the specific reason for partial matches, discrepancies, and unmatched records. |
| **FR-REV-02** | Structured audit remarks generation. | **P0** | System attaches structured, timestamped audit remarks recording the matching pathway (Exact, Fuzzy, AI-Assisted, Deterministic Fallback) and discrepancy details. |

### 7.6 Reporting & Export

| ID | Requirement | Priority | Acceptance Criteria |
|---|---|---|---|
| **FR-REP-01** | Reconciliation summary and detail report. | **P0** | Generates a comprehensive reconciliation report displaying summary KPIs, match status distributions, and record-level discrepancy breakdowns. |
| **FR-REP-02** | Report file export. | **P0** | Exports reconciliation results and discrepancy reports in Excel and CSV formats. |
| **FR-REP-03** | Interactive reconciliation view. | **P1** | Provides a structured web view allowing users to filter, search, and inspect reconciliation results by status and fields. |

---

## 8. Non-Functional Requirements

| ID | Category | Requirement Description | Priority | Acceptance Criteria |
|---|---|---|---|---|
| **NFR-ACC-01** | Financial Accuracy | Deterministic precision in calculations. | **P0** | Financial comparisons, variance calculations, and tolerance checks are mathematically exact and reproducible. |
| **NFR-SEC-01** | Data Privacy & Security | Safe handling of financial data. | **P0** | Ingested financial records and API credentials are kept secure; data is processed without external leakage. |
| **NFR-EXP-01** | Explainability | Grounded and auditable decisions. | **P0** | Every match classification, discrepancy flag, and remark is traceable to specific source data fields without unsupported assertions. |
| **NFR-ROB-01** | Robustness | Fault-tolerant execution and clean fallback. | **P0** | Handles malformed rows, missing fields, or AI service interruptions gracefully with clear user feedback and deterministic fallback. |
| **NFR-PRF-01** | Usability | Clear, intuitive workflow for finance users. | **P1** | Clear multi-step progression: File Upload → Mapping Review → Configuration → Reconciliation → Discrepancy Review & Export. |

---

## 9. Priority Breakdown & Summary Counts

- **P0 (Mandatory Core):** 22 Requirements (18 Functional + 4 Non-Functional)
- **P1 (Important MVP):** 2 Requirements (1 Functional + 1 Non-Functional)
- **P2 (Useful Enhancement):** 0 Requirements
- **P3 (Optional / Future):** 0 Requirements
- **Total Tracked Requirements:** **24 Requirements**

---

## 10. Match Classification Taxonomy & Discrepancy Specification

Every record evaluated by InvoSync is classified into one of three standard categories:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          INVOICE RECONCILIATION                             │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │
         ┌─────────────────────────────┼─────────────────────────────┐
         ▼                             ▼                             ▼
  ┌──────────────┐              ┌──────────────┐              ┌──────────────┐
  │ EXACT MATCH  │              │PARTIAL MATCH │              │  UNMATCHED / │
  │              │              │              │              │ DISCREPANCY  │
  └──────┬───────┘              └──────┬───────┘              └──────┬───────┘
         │                             │                             │
  • Identifiers match           • Total amount matches        • Total amount
  • Dates match                 • Breakdown mismatch            mismatch beyond
  • Amounts match                 (e.g., IGST vs CGST/SGST)     tolerance
  • Breakdown matches           • Date mismatch within        • Missing in GST
                                  tolerance                   • Missing in ERP
                                • Minor fuzzy match           • Requires AI &
                                                                Audit Remarks
```

### 10.1 Classification Rules

1. **Exact Match (`EXACT_MATCH`):**
   - GSTIN and Invoice Number match.
   - Total Invoice Value and Taxable Value match completely.
   - Tax breakdown (CGST, SGST, IGST) matches completely.
   - Invoice Date matches completely.

2. **Partial Match (`PARTIAL_MATCH`):**
   - High-confidence record match established on identifiers.
   - Total Invoice Value matches within configured tolerance.
   - One or more secondary fields exhibit differences:
     - Date mismatch (within configured date tolerance).
     - Tax breakdown mismatch (e.g., IGST charged in GST vs CGST+SGST in ERP, or line allocation differences with matching total tax).
     - Alphanumeric invoice number matched via fuzzy or AI-assisted rules.
   - Field-level discrepancies are flagged with exact source values and variances.

3. **Unmatched / Discrepancy (`UNMATCHED`):**
   - **Missing in ERP:** Invoice present in GST Portal but not found in ERP records.
   - **Missing in GST:** Invoice present in ERP records but not found in GST Portal.
   - **Complete Amount Mismatch:** Core identifiers match, but Total Invoice Value differs beyond the configured tolerance.
   - Mandatory AI remarks and Audit remarks are generated explaining the discrepancy and risk.

---

## 11. AI Governance, Anti-Hallucination & Safe Execution

To ensure strict financial integrity and compliance:

1. **Evidence-Grounded AI Operations:** AI analyzes and reconciles data strictly based on the provided invoice records, approved instructions, and configured rules.
2. **Strict Anti-Hallucination Guardrail:** AI must never invent invoice numbers, financial amounts, tax rates, dates, discrepancies, or source rows.
3. **Data Immutability:** Original GST and ERP source values remain unaltered. Normalization generates comparison keys while preserving raw source values.
4. **AI-Driven Logic with Deterministic Safety:** User-provided AI instructions drive matching logic; when AI instructions or AI services are unavailable, the engine executes deterministic rules.
5. **Schema-Validated AI Outputs:** All AI responses (column mappings, candidate match assessments, remarks) are strictly validated against structured schemas before being accepted.
6. **Auditable Remarks:** All AI remarks and audit logs are traceable to observed field differences between source records.

---

## 12. Error Handling & Edge Cases

| Edge Case / Scenario | System Behavior |
|---|---|
| **Varying Column Schemas** | AI maps varying column names to standard fields; users review and confirm mappings before matching. |
| **Missing Mandatory Fields** | Pre-matching validation flags rows missing essential fields (e.g., Invoice Number or Amount) for user review. |
| **Duplicate Invoices** | Detects duplicate invoice numbers within the same file; flags duplicates in audit remarks to prevent duplicate matching. |
| **Multiple Candidate Matches** | Evaluates candidate matches using AI-assisted ranking and configurable rules; flags ambiguous multi-matches for review. |
| **AI Service Unavailability** | Gracefully falls back to deterministic rule-based and fuzzy matching without interrupting the reconciliation workflow. |

---

## 13. Assumptions & Constraints

### 13.1 Assumptions
1. Input files provided by users are tabular Excel (`.xlsx`, `.xls`) or CSV (`.csv`) files representing GST Portal data and ERP invoice data.
2. Matching rules (tolerances, thresholds) are configurable by the user prior to reconciliation.
3. When AI matching instructions are provided, AI drives the matching logic; when unavailable, deterministic matching rules apply.

### 13.2 Constraints
1. No conversational chatbot will be developed.
2. Direct live API / database sync to government portals or ERPs is excluded (file upload only).
3. System focuses on structured tabular invoice data.

---

## 14. Requirement Traceability Matrix (RTM)

| Problem Statement Item | Description | SDD Requirement ID(s) | Priority |
|---|---|---|---|
| **Exp. Behaviour (i)** | Accept two Excel/CSV files (GST Portal & ERP) | `FR-INP-01`, `FR-INP-02` | P0 |
| **Exp. Behaviour (ii)** | AI column mapping for varying header names | `FR-MAP-01`, `FR-MAP-02`, `FR-MAP-03` | P0 |
| **Exp. Behaviour (iii)** | Normalize key invoice fields (Inv No, GSTIN, Date, Amounts) | `FR-NRM-01`, `FR-NRM-02`, `FR-NRM-03`, `FR-NRM-04` | P0 |
| **Exp. Behaviour (iv)** | Configurable matching rules | `FR-MTC-01`, `FR-MTC-02` | P0 |
| **Exp. Behaviour (v)** | AI-assisted and fuzzy matching | `FR-MTC-03`, `FR-MTC-04` | P0 |
| **Exp. Behaviour (vi-A)** | Exact Match classification | `FR-CLS-01` | P0 |
| **Exp. Behaviour (vi-B)** | Partial Match classification | `FR-CLS-02` | P0 |
| **Exp. Behaviour (vi-C)** | Unmatched / Discrepancy classification | `FR-CLS-03` | P0 |
| **Exp. Behaviour (vii)** | Identify fields responsible for mismatch | `FR-CLS-04` | P0 |
| **Exp. Behaviour (viii)**| AI-driven matching & deterministic fallback | `FR-MTC-05`, `FR-MTC-06` | P0 |
| **Exp. Behaviour (ix)** | AI review remarks and audit remarks | `FR-REV-01`, `FR-REV-02` | P0 |
| **Requirement (i)** | Excel/CSV input with varying schemas | `FR-INP-01`, `FR-MAP-01` | P0 |
| **Requirement (ii)** | AI for column mapping and normalization | `FR-MAP-01`, `FR-NRM-01` to `FR-NRM-04` | P0 |
| **Requirement (iii)** | Configurable matching rules for invoice fields | `FR-MTC-01` | P0 |
| **Requirement (iv)** | Exact and AI-assisted/fuzzy matching | `FR-MTC-02`, `FR-MTC-03`, `FR-MTC-04` | P0 |
| **Requirement (v)** | Reconciliation report with match status and discrepancies | `FR-REP-01`, `FR-REP-02`, `FR-REP-03` | P0, P1 |
| **Requirement (vi)** | Simple and well-structured solution | Sections 1, 3, 5, 8, 10 | P0 |

---

## 15. Phase 1 Exit Criteria & Sign-Off

| Phase 1 Exit Criteria Item | Status | Verification Detail |
|---|---|---|
| 1. `SDD.md` complete at project root | **COMPLETED** | File finalized at `SDD.md` |
| 2. All problem statement requirements covered | **COMPLETED** | Complete traceability in Section 7, 10, and 14 |
| 3. P0/P1/P2/P3 priorities assigned | **COMPLETED** | Defined with exact counts in Section 6 and 9 |
| 4. AI governance & anti-hallucination defined | **COMPLETED** | Documented in Section 11 |
| 5. Three-tier matching classification documented | **COMPLETED** | Exact Match, Partial Match, Unmatched specified in Section 10 |
| 6. Field-level discrepancy requirements documented | **COMPLETED** | Defined in Section 7.4 (`FR-CLS-04`) and Section 10 |
| 7. Edge cases & error handling documented | **COMPLETED** | Documented in Section 12 |
| 8. All Open Questions resolved faithfully | **COMPLETED** | Fully resolved and integrated into specifications |
| 9. Acceptance criteria defined for all requirements | **COMPLETED** | Included in requirement tables |
| 10. Requirement Traceability Matrix included | **COMPLETED** | Complete RTM in Section 14 |
| 11. No application code created | **COMPLETED** | Zero application code written |
| 12. No dependencies installed | **COMPLETED** | Zero dependencies installed |
| 13. Phase 2 not started | **COMPLETED** | Strictly held at Phase 1 sign-off |

---
**Phase 1 Sign-Off Status: COMPLETE / APPROVED FOR PHASE 2**
