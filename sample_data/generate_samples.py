"""Generator script for InvoSync sample GST Portal and ERP invoice datasets.

Creates both CSV and Excel (.xlsx) formats with 18 interconnected records covering:
- Exact matches (Intra-state, Inter-state, Credit Note, Cess)
- Partial matches (Tax head swap, Date difference, Fuzzy invoice numbers, Rounding differences)
- Unmatched / Discrepancies (Total value mismatch, Rate mismatch, Missing in GST, Missing in ERP)
- Edge cases (Duplicates in GST, Duplicates in ERP)
"""

import os
import pandas as pd

def generate_datasets():
    # 1. GST Portal Export Data (18 rows)
    gst_data = [
        # 1. Exact Match (Intra-state)
        {
            "GSTIN of Supplier": "27AABCU9603R1ZM",
            "Trade/Legal Name": "Apex Industrial Solutions Pvt Ltd",
            "Invoice number": "INV/2026/001",
            "Invoice type": "Regular",
            "Invoice Date": "02-07-2026",
            "Invoice Value": 118000.00,
            "Place of supply": "27-Maharashtra",
            "Taxable Value": 100000.00,
            "Integrated Tax": 0.00,
            "Central Tax": 9000.00,
            "State/UT Tax": 9000.00,
            "Cess": 0.00
        },
        # 2. Exact Match (Inter-state)
        {
            "GSTIN of Supplier": "29AADCB2212P1ZT",
            "Trade/Legal Name": "Zenith Cloud Technologies LLP",
            "Invoice number": "2026-BLR-045",
            "Invoice type": "Regular",
            "Invoice Date": "05-07-2026",
            "Invoice Value": 295000.00,
            "Place of supply": "29-Karnataka",
            "Taxable Value": 250000.00,
            "Integrated Tax": 45000.00,
            "Central Tax": 0.00,
            "State/UT Tax": 0.00,
            "Cess": 0.00
        },
        # 3. Exact Match (Credit Note)
        {
            "GSTIN of Supplier": "07AAACL1234D1ZE",
            "Trade/Legal Name": "Lumina Electricals Ltd",
            "Invoice number": "CRN/26-27/012",
            "Invoice type": "Credit Note",
            "Invoice Date": "08-07-2026",
            "Invoice Value": 17700.00,
            "Place of supply": "07-Delhi",
            "Taxable Value": 15000.00,
            "Integrated Tax": 0.00,
            "Central Tax": 1350.00,
            "State/UT Tax": 1350.00,
            "Cess": 0.00
        },
        # 4. Exact Match (with Cess)
        {
            "GSTIN of Supplier": "27AAECB4455F1ZK",
            "Trade/Legal Name": "Bharat Auto Components Ltd",
            "Invoice number": "MUM/2026/899",
            "Invoice type": "Regular",
            "Invoice Date": "10-07-2026",
            "Invoice Value": 650000.00,
            "Place of supply": "27-Maharashtra",
            "Taxable Value": 500000.00,
            "Integrated Tax": 0.00,
            "Central Tax": 70000.00,
            "State/UT Tax": 70000.00,
            "Cess": 10000.00
        },
        # 5. Partial Match (Tax Head Swap: IGST in GST vs CGST+SGST in ERP)
        {
            "GSTIN of Supplier": "36AAACG6789K1ZS",
            "Trade/Legal Name": "Delta Logistics India Ltd",
            "Invoice number": "HYD/2026/102",
            "Invoice type": "Regular",
            "Invoice Date": "11-07-2026",
            "Invoice Value": 94400.00,
            "Place of supply": "36-Telangana",
            "Taxable Value": 80000.00,
            "Integrated Tax": 14400.00,
            "Central Tax": 0.00,
            "State/UT Tax": 0.00,
            "Cess": 0.00
        },
        # 6. Partial Match (Date Difference: 15-07-2026 in GST vs 17-07-2026 in ERP)
        {
            "GSTIN of Supplier": "07AAACK8899L1ZU",
            "Trade/Legal Name": "Vortex Software Corp",
            "Invoice number": "DEL-2026-554",
            "Invoice type": "Regular",
            "Invoice Date": "15-07-2026",
            "Invoice Value": 53100.00,
            "Place of supply": "07-Delhi",
            "Taxable Value": 45000.00,
            "Integrated Tax": 0.00,
            "Central Tax": 4050.00,
            "State/UT Tax": 4050.00,
            "Cess": 0.00
        },
        # 7. Partial Match (Fuzzy Invoice Number: INV-000452 vs INV452)
        {
            "GSTIN of Supplier": "24AAACR5566T1ZV",
            "Trade/Legal Name": "Reliance Polymac India",
            "Invoice number": "INV-000452",
            "Invoice type": "Regular",
            "Invoice Date": "18-07-2026",
            "Invoice Value": 141600.00,
            "Place of supply": "24-Gujarat",
            "Taxable Value": 120000.00,
            "Integrated Tax": 21600.00,
            "Central Tax": 0.00,
            "State/UT Tax": 0.00,
            "Cess": 0.00
        },
        # 8. Partial Match (Slash vs Hyphen: KOL/26/091 vs KOL-26-091)
        {
            "GSTIN of Supplier": "19AABCK3344M1ZW",
            "Trade/Legal Name": "Eastern Packaging Works",
            "Invoice number": "KOL/26/091",
            "Invoice type": "Regular",
            "Invoice Date": "20-07-2026",
            "Invoice Value": 70800.00,
            "Place of supply": "19-West Bengal",
            "Taxable Value": 60000.00,
            "Integrated Tax": 0.00,
            "Central Tax": 5400.00,
            "State/UT Tax": 5400.00,
            "Cess": 0.00
        },
        # 9. Partial Match (Rounding Difference: 88,901.80 vs 88,901.20)
        {
            "GSTIN of Supplier": "33AAACS7788P1ZX",
            "Trade/Legal Name": "Southern Metal Works",
            "Invoice number": "TN-2026-331",
            "Invoice type": "Regular",
            "Invoice Date": "22-07-2026",
            "Invoice Value": 88901.80,
            "Place of supply": "33-Tamil Nadu",
            "Taxable Value": 75340.50,
            "Integrated Tax": 0.00,
            "Central Tax": 6780.65,
            "State/UT Tax": 6780.65,
            "Cess": 0.00
        },
        # 10. Partial Match (Minor Date Variation + Fuzzy: PUN/JUL/014 on 23-07-2026 vs PUN-JUL-014 on 24-07-2026)
        {
            "GSTIN of Supplier": "27AAACN9900Q1ZY",
            "Trade/Legal Name": "Pune Precision Tools",
            "Invoice number": "PUN/JUL/014",
            "Invoice type": "Regular",
            "Invoice Date": "23-07-2026",
            "Invoice Value": 37760.00,
            "Place of supply": "27-Maharashtra",
            "Taxable Value": 32000.00,
            "Integrated Tax": 0.00,
            "Central Tax": 2880.00,
            "State/UT Tax": 2880.00,
            "Cess": 0.00
        },
        # 11. Unmatched / Discrepancy (Total Amount Mismatch: 236,000.00 in GST vs 177,000.00 in ERP)
        {
            "GSTIN of Supplier": "06AAACV1122N1ZB",
            "Trade/Legal Name": "Haryana Petrochemicals Ltd",
            "Invoice number": "INV/2026/780",
            "Invoice type": "Regular",
            "Invoice Date": "25-07-2026",
            "Invoice Value": 236000.00,
            "Place of supply": "06-Haryana",
            "Taxable Value": 200000.00,
            "Integrated Tax": 0.00,
            "Central Tax": 18000.00,
            "State/UT Tax": 18000.00,
            "Cess": 0.00
        },
        # 12. Unmatched / Discrepancy (Tax Rate Mismatch: 18% in GST [118,000] vs 12% in ERP [112,000])
        {
            "GSTIN of Supplier": "08AAACM4433R1ZC",
            "Trade/Legal Name": "Rajasthan Marbles & Tiles",
            "Invoice number": "RAJ-26-440",
            "Invoice type": "Regular",
            "Invoice Date": "26-07-2026",
            "Invoice Value": 118000.00,
            "Place of supply": "08-Rajasthan",
            "Taxable Value": 100000.00,
            "Integrated Tax": 0.00,
            "Central Tax": 9000.00,
            "State/UT Tax": 9000.00,
            "Cess": 0.00
        },
        # 13. Unmatched / Discrepancy (Missing in ERP: in GST only 1)
        {
            "GSTIN of Supplier": "33AABCT9988S1ZD",
            "Trade/Legal Name": "Chennai Logistics Hub",
            "Invoice number": "GST-ONLY-101",
            "Invoice type": "Regular",
            "Invoice Date": "27-07-2026",
            "Invoice Value": 49560.00,
            "Place of supply": "33-Tamil Nadu",
            "Taxable Value": 42000.00,
            "Integrated Tax": 7560.00,
            "Central Tax": 0.00,
            "State/UT Tax": 0.00,
            "Cess": 0.00
        },
        # 14. Unmatched / Discrepancy (Missing in ERP: in GST only 2)
        {
            "GSTIN of Supplier": "27AAACW5544K1ZE",
            "Trade/Legal Name": "Godrej Security Systems",
            "Invoice number": "GST-ONLY-102",
            "Invoice type": "Regular",
            "Invoice Date": "28-07-2026",
            "Invoice Value": 100300.00,
            "Place of supply": "27-Maharashtra",
            "Taxable Value": 85000.00,
            "Integrated Tax": 0.00,
            "Central Tax": 7650.00,
            "State/UT Tax": 7650.00,
            "Cess": 0.00
        },
        # 15. Edge Case (Duplicate in GST file - Instance 1)
        {
            "GSTIN of Supplier": "27AAACD8877P1ZH",
            "Trade/Legal Name": "Tata Steel Distributors",
            "Invoice number": "DUP-INV-888",
            "Invoice type": "Regular",
            "Invoice Date": "31-07-2026",
            "Invoice Value": 177000.00,
            "Place of supply": "27-Maharashtra",
            "Taxable Value": 150000.00,
            "Integrated Tax": 0.00,
            "Central Tax": 13500.00,
            "State/UT Tax": 13500.00,
            "Cess": 0.00
        },
        # 16. Edge Case (Duplicate in GST file - Instance 2)
        {
            "GSTIN of Supplier": "27AAACD8877P1ZH",
            "Trade/Legal Name": "Tata Steel Distributors",
            "Invoice number": "DUP-INV-888",
            "Invoice type": "Regular",
            "Invoice Date": "31-07-2026",
            "Invoice Value": 177000.00,
            "Place of supply": "27-Maharashtra",
            "Taxable Value": 150000.00,
            "Integrated Tax": 0.00,
            "Central Tax": 13500.00,
            "State/UT Tax": 13500.00,
            "Cess": 0.00
        },
        # 17. Record for ERP duplicate matching (Single in GST)
        {
            "GSTIN of Supplier": "24AAACE9988Q1ZJ",
            "Trade/Legal Name": "Gujarat Chemicals Ltd",
            "Invoice number": "DUP-ERP-999",
            "Invoice type": "Regular",
            "Invoice Date": "31-07-2026",
            "Invoice Value": 106200.00,
            "Place of supply": "24-Gujarat",
            "Taxable Value": 90000.00,
            "Integrated Tax": 0.00,
            "Central Tax": 8100.00,
            "State/UT Tax": 8100.00,
            "Cess": 0.00
        },
        # 18. Normal Record
        {
            "GSTIN of Supplier": "29AAACP1122Q1ZK",
            "Trade/Legal Name": "Infosys BPO Services",
            "Invoice number": "INF-2026-901",
            "Invoice type": "Regular",
            "Invoice Date": "31-07-2026",
            "Invoice Value": 59000.00,
            "Place of supply": "29-Karnataka",
            "Taxable Value": 50000.00,
            "Integrated Tax": 9000.00,
            "Central Tax": 0.00,
            "State/UT Tax": 0.00,
            "Cess": 0.00
        },
        # 19. Exact Match (Intra-state)
        {
            "GSTIN of Supplier": "27AAACN1122M1ZX",
            "Trade/Legal Name": "Alpha Traders",
            "Invoice number": "INV-2026-902",
            "Invoice type": "Regular",
            "Invoice Date": "31-07-2026",
            "Invoice Value": 11800.00,
            "Place of supply": "27-Maharashtra",
            "Taxable Value": 10000.00,
            "Integrated Tax": 0.00,
            "Central Tax": 900.00,
            "State/UT Tax": 900.00,
            "Cess": 0.00
        },
        # 20. Partial Match (Fuzzy invoice number: BETA/2026/088 vs BETA-2026-088)
        {
            "GSTIN of Supplier": "07AAACL5566K1ZY",
            "Trade/Legal Name": "Beta Industries",
            "Invoice number": "BETA/2026/088",
            "Invoice type": "Regular",
            "Invoice Date": "31-07-2026",
            "Invoice Value": 59000.00,
            "Place of supply": "07-Delhi",
            "Taxable Value": 50000.00,
            "Integrated Tax": 0.00,
            "Central Tax": 4500.00,
            "State/UT Tax": 4500.00,
            "Cess": 0.00
        }
    ]

    # 2. ERP Invoice Records Data (18 rows)
    erp_data = [
        # 1. Matches GST Row 1 (Exact Match)
        {
            "Vendor_GSTIN": "27AABCU9603R1ZM",
            "Vendor_Name": "Apex Industrial Solutions Pvt Ltd",
            "Bill_No": "INV/2026/001",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-02",
            "Net_Taxable_Amt": 100000.00,
            "CGST_Amt": 9000.00,
            "SGST_Amt": 9000.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 118000.00,
            "POS": "27"
        },
        # 2. Matches GST Row 2 (Exact Match)
        {
            "Vendor_GSTIN": "29AADCB2212P1ZT",
            "Vendor_Name": "Zenith Cloud Technologies LLP",
            "Bill_No": "2026-BLR-045",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-05",
            "Net_Taxable_Amt": 250000.00,
            "CGST_Amt": 0.00,
            "SGST_Amt": 0.00,
            "IGST_Amt": 45000.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 295000.00,
            "POS": "29"
        },
        # 3. Matches GST Row 3 (Exact Match Credit Note)
        {
            "Vendor_GSTIN": "07AAACL1234D1ZE",
            "Vendor_Name": "Lumina Electricals Ltd",
            "Bill_No": "CRN/26-27/012",
            "Doc_Type": "CN",
            "Posting_Date": "2026-07-08",
            "Net_Taxable_Amt": 15000.00,
            "CGST_Amt": 1350.00,
            "SGST_Amt": 1350.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 17700.00,
            "POS": "07"
        },
        # 4. Matches GST Row 4 (Exact Match with Cess)
        {
            "Vendor_GSTIN": "27AAECB4455F1ZK",
            "Vendor_Name": "Bharat Auto Components Ltd",
            "Bill_No": "MUM/2026/899",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-10",
            "Net_Taxable_Amt": 500000.00,
            "CGST_Amt": 70000.00,
            "SGST_Amt": 70000.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 10000.00,
            "Total_Amount": 650000.00,
            "POS": "27"
        },
        # 5. Matches GST Row 5 (Partial Match - Tax Breakdown swap)
        {
            "Vendor_GSTIN": "36AAACG6789K1ZS",
            "Vendor_Name": "Delta Logistics India Ltd",
            "Bill_No": "HYD/2026/102",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-11",
            "Net_Taxable_Amt": 80000.00,
            "CGST_Amt": 7200.00,
            "SGST_Amt": 7200.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 94400.00,
            "POS": "36"
        },
        # 6. Matches GST Row 6 (Partial Match - Date Difference: 2026-07-17 vs 2026-07-15)
        {
            "Vendor_GSTIN": "07AAACK8899L1ZU",
            "Vendor_Name": "Vortex Software Corp",
            "Bill_No": "DEL-2026-554",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-17",
            "Net_Taxable_Amt": 45000.00,
            "CGST_Amt": 4050.00,
            "SGST_Amt": 4050.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 53100.00,
            "POS": "07"
        },
        # 7. Matches GST Row 7 (Partial Match - Fuzzy Inv No: INV452 vs INV-000452)
        {
            "Vendor_GSTIN": "24AAACR5566T1ZV",
            "Vendor_Name": "Reliance Polymac India",
            "Bill_No": "INV452",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-18",
            "Net_Taxable_Amt": 120000.00,
            "CGST_Amt": 0.00,
            "SGST_Amt": 0.00,
            "IGST_Amt": 21600.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 141600.00,
            "POS": "24"
        },
        # 8. Matches GST Row 8 (Partial Match - Slash vs Hyphen: KOL-26-091 vs KOL/26/091)
        {
            "Vendor_GSTIN": "19AABCK3344M1ZW",
            "Vendor_Name": "Eastern Packaging Works",
            "Bill_No": "KOL-26-091",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-20",
            "Net_Taxable_Amt": 60000.00,
            "CGST_Amt": 5400.00,
            "SGST_Amt": 5400.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 70800.00,
            "POS": "19"
        },
        # 9. Matches GST Row 9 (Partial Match - Rounding Difference: 88,901.20 vs 88,901.80)
        {
            "Vendor_GSTIN": "33AAACS7788P1ZX",
            "Vendor_Name": "Southern Metal Works",
            "Bill_No": "TN-2026-331",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-22",
            "Net_Taxable_Amt": 75340.00,
            "CGST_Amt": 6780.60,
            "SGST_Amt": 6780.60,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 88901.20,
            "POS": "33"
        },
        # 10. Matches GST Row 10 (Partial Match - Minor Date Variation + Fuzzy: PUN-JUL-014 on 2026-07-24)
        {
            "Vendor_GSTIN": "27AAACN9900Q1ZY",
            "Vendor_Name": "Pune Precision Tools",
            "Bill_No": "PUN-JUL-014",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-24",
            "Net_Taxable_Amt": 32000.00,
            "CGST_Amt": 2880.00,
            "SGST_Amt": 2880.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 37760.00,
            "POS": "27"
        },
        # 11. Matches GST Row 11 (Unmatched / Discrepancy - Amount Mismatch: 177,000 vs 236,000)
        {
            "Vendor_GSTIN": "06AAACV1122N1ZB",
            "Vendor_Name": "Haryana Petrochemicals Ltd",
            "Bill_No": "INV/2026/780",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-25",
            "Net_Taxable_Amt": 150000.00,
            "CGST_Amt": 13500.00,
            "SGST_Amt": 13500.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 177000.00,
            "POS": "06"
        },
        # 12. Matches GST Row 12 (Unmatched / Discrepancy - Tax Rate Mismatch: 112,000 vs 118,000)
        {
            "Vendor_GSTIN": "08AAACM4433R1ZC",
            "Vendor_Name": "Rajasthan Marbles & Tiles",
            "Bill_No": "RAJ-26-440",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-26",
            "Net_Taxable_Amt": 100000.00,
            "CGST_Amt": 6000.00,
            "SGST_Amt": 6000.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 112000.00,
            "POS": "08"
        },
        # 13. Unmatched / Discrepancy (Missing in GST - Present in ERP only 1)
        {
            "Vendor_GSTIN": "29AAACF6655L1ZF",
            "Vendor_Name": "Bangalore IT Infra Pvt Ltd",
            "Bill_No": "ERP-ONLY-201",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-29",
            "Net_Taxable_Amt": 65000.00,
            "CGST_Amt": 5850.00,
            "SGST_Amt": 5850.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 76700.00,
            "POS": "29"
        },
        # 14. Unmatched / Discrepancy (Missing in GST - Present in ERP only 2)
        {
            "Vendor_GSTIN": "07AAACG7766M1ZG",
            "Vendor_Name": "Delhi Printing Press",
            "Bill_No": "ERP-ONLY-202",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-30",
            "Net_Taxable_Amt": 28000.00,
            "CGST_Amt": 2520.00,
            "SGST_Amt": 2520.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 33040.00,
            "POS": "07"
        },
        # 15. Matches GST Row 15 & 16 (Single in ERP against Duplicate in GST)
        {
            "Vendor_GSTIN": "27AAACD8877P1ZH",
            "Vendor_Name": "Tata Steel Distributors",
            "Bill_No": "DUP-INV-888",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-31",
            "Net_Taxable_Amt": 150000.00,
            "CGST_Amt": 13500.00,
            "SGST_Amt": 13500.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 177000.00,
            "POS": "27"
        },
        # 16. Duplicate Voucher in ERP (Instance 1 against GST Row 17)
        {
            "Vendor_GSTIN": "24AAACE9988Q1ZJ",
            "Vendor_Name": "Gujarat Chemicals Ltd",
            "Bill_No": "DUP-ERP-999",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-31",
            "Net_Taxable_Amt": 90000.00,
            "CGST_Amt": 8100.00,
            "SGST_Amt": 8100.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 106200.00,
            "POS": "24"
        },
        # 17. Duplicate Voucher in ERP (Instance 2 against GST Row 17)
        {
            "Vendor_GSTIN": "24AAACE9988Q1ZJ",
            "Vendor_Name": "Gujarat Chemicals Ltd",
            "Bill_No": "DUP-ERP-999",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-31",
            "Net_Taxable_Amt": 90000.00,
            "CGST_Amt": 8100.00,
            "SGST_Amt": 8100.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 106200.00,
            "POS": "24"
        },
        # 18. Matches GST Row 18 (Exact Match)
        {
            "Vendor_GSTIN": "29AAACP1122Q1ZK",
            "Vendor_Name": "Infosys BPO Services",
            "Bill_No": "INF-2026-901",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-31",
            "Net_Taxable_Amt": 50000.00,
            "CGST_Amt": 0.00,
            "SGST_Amt": 0.00,
            "IGST_Amt": 9000.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 59000.00,
            "POS": "29"
        },
        # 19. Matches GST Row 19 (Exact Match)
        {
            "Vendor_GSTIN": "27AAACN1122M1ZX",
            "Vendor_Name": "Alpha Traders",
            "Bill_No": "INV-2026-902",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-31",
            "Net_Taxable_Amt": 10000.00,
            "CGST_Amt": 900.00,
            "SGST_Amt": 900.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 11800.00,
            "POS": "27"
        },
        # 20. Matches GST Row 20 (Partial Match - Fuzzy Invoice Number: BETA-2026-088 vs BETA/2026/088)
        {
            "Vendor_GSTIN": "07AAACL5566K1ZY",
            "Vendor_Name": "Beta Industries",
            "Bill_No": "BETA-2026-088",
            "Doc_Type": "INV",
            "Posting_Date": "2026-07-31",
            "Net_Taxable_Amt": 50000.00,
            "CGST_Amt": 4500.00,
            "SGST_Amt": 4500.00,
            "IGST_Amt": 0.00,
            "Cess_Amt": 0.00,
            "Total_Amount": 59000.00,
            "POS": "07"
        }
    ]

    out_dir = "sample_data"
    os.makedirs(out_dir, exist_ok=True)

    df_gst = pd.DataFrame(gst_data)
    df_erp = pd.DataFrame(erp_data)

    # Save GST Portal CSV & XLSX
    gst_csv_path = os.path.join(out_dir, "gst_portal_sample.csv")
    gst_xlsx_path = os.path.join(out_dir, "gst_portal_sample.xlsx")
    df_gst.to_csv(gst_csv_path, index=False)
    df_gst.to_excel(gst_xlsx_path, index=False, sheet_name="GSTR_2B_Export")

    # Save ERP Invoices CSV & XLSX
    erp_csv_path = os.path.join(out_dir, "erp_invoices_sample.csv")
    erp_xlsx_path = os.path.join(out_dir, "erp_invoices_sample.xlsx")
    df_erp.to_csv(erp_csv_path, index=False)
    df_erp.to_excel(erp_xlsx_path, index=False, sheet_name="ERP_AP_Register")

    # Also save with requested names: erp_invoices.csv and erp-invoices.xlsx
    df_erp.to_csv(os.path.join(out_dir, "erp_invoices.csv"), index=False)
    df_erp.to_excel(os.path.join(out_dir, "erp-invoices.xlsx"), index=False, sheet_name="ERP_AP_Register")
    df_erp.to_excel(os.path.join(out_dir, "erp_invoices.xlsx"), index=False, sheet_name="ERP_AP_Register")

    print(f"Generated {len(df_gst)} GST records -> {gst_csv_path}, {gst_xlsx_path}")
    print(f"Generated {len(df_erp)} ERP records -> {erp_csv_path}, {erp_xlsx_path}")

if __name__ == "__main__":
    generate_datasets()
