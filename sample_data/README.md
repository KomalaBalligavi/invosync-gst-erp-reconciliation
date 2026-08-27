# InvoSync Sample Datasets (GST Portal & ERP)

This directory contains realistic, interconnected sample datasets in both **CSV** and **Excel (.xlsx)** formats designed to test all reconciliation match pathways, edge cases, and discrepancy scenarios.

---

## 📁 Dataset Files

| Source | CSV Format | Excel (.xlsx) Format | Total Rows | Columns Style |
|---|---|---|---|---|
| **GST Portal Export** | [`gst_portal_sample.csv`](gst_portal_sample.csv) | [`gst_portal_sample.xlsx`](gst_portal_sample.xlsx) | 18 | Government GSTR-2B layout (`GSTIN of Supplier`, `Trade/Legal Name`, `Invoice number`, `Invoice Date`, `Invoice Value`, `Taxable Value`, `Central Tax`, etc.) |
| **ERP Invoices Export** | [`erp_invoices_sample.csv`](erp_invoices_sample.csv) | [`erp_invoices_sample.xlsx`](erp_invoices_sample.xlsx) | 18 | Corporate ERP layout (`Vendor_GSTIN`, `Vendor_Name`, `Bill_No`, `Posting_Date`, `Net_Taxable_Amt`, `CGST_Amt`, `Total_Amount`, etc.) |

---

## 🧪 Detailed Scenario Mapping & Expected Outcomes

| # | GST Invoice # | ERP Bill # | Scenario / Mismatch Category | Detailed Description | Expected Match Status |
|---|---|---|---|---|---|
| **1** | `INV/2026/001` | `INV/2026/001` | **Exact Match (Intra-State)** | Identical GSTIN, invoice number, date (02-07-2026), taxable value (₹1,00,000), CGST/SGST (₹9,000 each), and total (₹1,18,000). | `EXACT_MATCH` |
| **2** | `2026-BLR-045` | `2026-BLR-045` | **Exact Match (Inter-State)** | Inter-state supplier with IGST (₹45,000) and matching total (₹2,95,000). | `EXACT_MATCH` |
| **3** | `CRN/26-27/012` | `CRN/26-27/012` | **Exact Match (Credit Note)** | Credit Note document with matching tax breakdown and ₹17,700 total value. | `EXACT_MATCH` |
| **4** | `MUM/2026/899` | `MUM/2026/899` | **Exact Match (With Cess)** | High-value invoice with ₹10,000 Cess; total ₹6,50,000. | `EXACT_MATCH` |
| **5** | `HYD/2026/102` | `HYD/2026/102` | **Partial Match (Tax Head Swap)** | Total value identical (₹94,400), but GST shows IGST (₹14,400) while ERP entered CGST (₹7,200) + SGST (₹7,200). | `PARTIAL_MATCH` |
| **6** | `DEL-2026-554` | `DEL-2026-554` | **Partial Match (Date Difference)** | Invoice date is `15-07-2026` in GST vs `17-07-2026` in ERP (+2 days, within 3-day tolerance). Amounts match (₹53,100). | `PARTIAL_MATCH` |
| **7** | `INV-000452` | `INV452` | **Partial Match (Fuzzy Invoice #)** | Zero-padding & hyphen variation (`INV-000452` vs `INV452`). Amounts match (₹1,41,600). | `PARTIAL_MATCH` |
| **8** | `KOL/26/091` | `KOL-26-091` | **Partial Match (Delimiter Variation)** | Delimiter variation (slash `/` vs hyphen `-`). Amounts match (₹70,800). | `PARTIAL_MATCH` |
| **9** | `TN-2026-331` | `TN-2026-331` | **Partial Match (Rounding Difference)** | Total value is ₹88,901.80 in GST vs ₹88,901.20 in ERP (₹0.60 diff, within ₹1.00 tolerance). | `PARTIAL_MATCH` |
| **10** | `PUN/JUL/014` | `PUN-JUL-014` | **Partial Match (Date + Fuzzy #)** | Invoice # `PUN/JUL/014` vs `PUN-JUL-014` AND date `23-07-2026` vs `24-07-2026`. Total matches (₹37,760). | `PARTIAL_MATCH` |
| **11** | `INV/2026/780` | `INV/2026/780` | **Unmatched (Total Amount Mismatch)** | Identifiers match, but total value is ₹2,36,000 in GST vs ₹1,77,000 in ERP (₹59,000 variance). | `UNMATCHED` |
| **12** | `RAJ-26-440` | `RAJ-26-440` | **Unmatched (Tax Rate Mismatch)** | Taxable value matches (₹1,00,000), but GST filed at 18% (₹1,18,000) vs ERP entered at 12% (₹1,12,000). | `UNMATCHED` |
| **13** | `GST-ONLY-101` | *None* | **Unmatched (Missing in ERP)** | Present in GST portal export (₹49,560) but omitted/unbooked in ERP. | `UNMATCHED` |
| **14** | `GST-ONLY-102` | *None* | **Unmatched (Missing in ERP)** | Present in GST portal export (₹1,00,300) but omitted/unbooked in ERP. | `UNMATCHED` |
| **15** | *None* | `ERP-ONLY-201` | **Unmatched (Missing in GST)** | Present in ERP AP register (₹76,700) but vendor has not filed/uploaded to GST portal. | `UNMATCHED` |
| **16** | *None* | `ERP-ONLY-202` | **Unmatched (Missing in GST)** | Present in ERP AP register (₹33,040) but unfiled in GST portal. | `UNMATCHED` |
| **17** | `DUP-INV-888` (x2) | `DUP-INV-888` (x1) | **Edge Case (Duplicate in GST)** | Two identical rows in GST portal export against a single entry in ERP. | `EXACT_MATCH` (1st) + Flagged Duplicate |
| **18** | `DUP-ERP-999` (x1) | `DUP-ERP-999` (x2) | **Edge Case (Duplicate in ERP)** | Single row in GST portal export against two duplicate voucher entries in ERP. | `EXACT_MATCH` (1st) + Flagged Duplicate |

---

## 🛠️ Regeneration

To regenerate or modify these sample datasets programmatically, run:

```bash
python sample_data/generate_samples.py
```
