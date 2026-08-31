"""End-to-end integration tests for the full InvoSync Gemini-First API pipeline."""

import io
import json
from unittest.mock import MagicMock, patch
import openpyxl
import pytest
from fastapi.testclient import TestClient
from app.config import settings
from app.main import app

client = TestClient(app)


def test_full_api_workflow_end_to_end():
    """Tests the complete end-to-end API pipeline:
    1. Upload CSV sample files
    2. Request Gemini mapping suggestions
    3. Confirm mappings
    4. Execute Gemini reconciliation with custom tolerances
    5. Export multi-tab Excel report and verify contents
    """
    session_id = "test_e2e_session_101"

    # Step 1: Upload Files
    with open("sample_data/gst_portal_sample.csv", "rb") as f_gst:
        gst_content = f_gst.read()
    with open("sample_data/erp_invoices_sample.csv", "rb") as f_erp:
        erp_content = f_erp.read()

    upload_res = client.post(
        f"/api/v1/upload?session_id={session_id}",
        files={
            "gst_file": ("gst_portal_sample.csv", gst_content, "text/csv"),
            "erp_file": ("erp_invoices_sample.csv", erp_content, "text/csv"),
        }
    )
    assert upload_res.status_code == 200
    upload_data = upload_res.json()
    assert upload_data["success"] is True
    assert upload_data["gst_file"]["total_rows"] == 20
    assert upload_data["erp_file"]["total_rows"] == 20

    # Step 2: Suggest Mappings with Gemini Mock
    mock_gst_mapping_res = json.dumps({
        "mappings": [
            {"source_column": "GSTIN of Supplier", "target_field": "gstin_supplier", "confidence": 0.98},
            {"source_column": "Trade/Legal Name", "target_field": "supplier_name", "confidence": 0.95},
            {"source_column": "Invoice number", "target_field": "invoice_number", "confidence": 0.97},
            {"source_column": "Invoice type", "target_field": "invoice_type", "confidence": 0.94},
            {"source_column": "Invoice Date", "target_field": "invoice_date", "confidence": 0.96},
            {"source_column": "Invoice Value", "target_field": "total_invoice_value", "confidence": 0.99},
            {"source_column": "Place of supply", "target_field": "pos_state_code", "confidence": 0.92},
            {"source_column": "Taxable Value", "target_field": "taxable_value", "confidence": 0.98},
            {"source_column": "Integrated Tax", "target_field": "igst_amount", "confidence": 0.99},
            {"source_column": "Central Tax", "target_field": "cgst_amount", "confidence": 0.99},
            {"source_column": "State/UT Tax", "target_field": "sgst_amount", "confidence": 0.99},
            {"source_column": "Cess", "target_field": "cess_amount", "confidence": 0.95}
        ]
    })
    mock_erp_mapping_res = json.dumps({
        "mappings": [
            {"source_column": "Vendor_GSTIN", "target_field": "gstin_supplier", "confidence": 0.98},
            {"source_column": "Vendor_Name", "target_field": "supplier_name", "confidence": 0.95},
            {"source_column": "Bill_No", "target_field": "invoice_number", "confidence": 0.97},
            {"source_column": "Doc_Type", "target_field": "invoice_type", "confidence": 0.94},
            {"source_column": "Posting_Date", "target_field": "invoice_date", "confidence": 0.96},
            {"source_column": "Total_Amount", "target_field": "total_invoice_value", "confidence": 0.99},
            {"source_column": "Net_Taxable_Amt", "target_field": "taxable_value", "confidence": 0.98},
            {"source_column": "CGST_Amt", "target_field": "cgst_amount", "confidence": 0.99},
            {"source_column": "SGST_Amt", "target_field": "sgst_amount", "confidence": 0.99},
            {"source_column": "IGST_Amt", "target_field": "igst_amount", "confidence": 0.99},
            {"source_column": "Cess_Amt", "target_field": "cess_amount", "confidence": 0.95},
            {"source_column": "POS", "target_field": "pos_state_code", "confidence": 0.92}
        ]
    })

    with patch.object(settings, "GEMINI_API_KEY", "mock-test-key"):
        with patch("google.genai.Client") as MockClient:
            mock_instance = MockClient.return_value
            mock_model = MagicMock()
            mock_model.generate_content.side_effect = [
                MagicMock(text=mock_gst_mapping_res),
                MagicMock(text=mock_erp_mapping_res)
            ]
            mock_instance.models = mock_model

            suggest_res = client.post(
                "/api/v1/mapping/suggest",
                json={"session_id": session_id}
            )
            assert suggest_res.status_code == 200
            suggest_data = suggest_res.json()
            assert suggest_data["success"] is True
            assert suggest_data["gst_schema"] is not None
            assert suggest_data["erp_schema"] is not None

    gst_mappings = {m["source_column"]: m["target_field"] for m in suggest_data["gst_schema"]["mappings"]}
    erp_mappings = {m["source_column"]: m["target_field"] for m in suggest_data["erp_schema"]["mappings"]}

    # Step 3: Confirm Mappings
    confirm_res = client.post(
        "/api/v1/mapping/confirm",
        json={
            "session_id": session_id,
            "gst_mappings": gst_mappings,
            "erp_mappings": erp_mappings
        }
    )
    assert confirm_res.status_code == 200
    confirm_data = confirm_res.json()
    assert confirm_data["success"] is True
    assert confirm_data["is_valid"] is True

    # Step 4: Run Gemini Reconciliation
    mock_reconciliation_decisions = json.dumps({
        "decisions": [
            {"status": "EXACT_MATCH", "gst_record_id": "none", "erp_record_id": "none", "confidence": 0.95, "reasoning": "Sample match"}
        ]
    })

    with patch.object(settings, "GEMINI_API_KEY", "mock-test-key"):
        with patch("google.genai.Client") as MockClient:
            mock_instance = MockClient.return_value
            mock_model = MagicMock()
            mock_model.generate_content.return_value = MagicMock(text=mock_reconciliation_decisions)
            mock_instance.models = mock_model

            reconcile_res = client.post(
                "/api/v1/reconcile",
                json={
                    "session_id": session_id,
                    "config": {
                        "tolerances": {
                            "amount_tolerance": 1.00,
                            "date_tolerance_days": 3,
                            "fuzzy_similarity_threshold": 85.0,
                            "enable_tax_head_swap_partial": True
                        },
                        "ai_instructions": {
                            "instructions_text": "Group minor prefix discrepancies.",
                            "enable_ai_candidate_matching": True
                        }
                    }
                }
            )
            assert reconcile_res.status_code == 200
            reconcile_data = reconcile_res.json()
            assert reconcile_data["success"] is True
            summary = reconcile_data["summary"]
            assert summary["total_gst_records"] == 20
            assert summary["total_erp_records"] == 20

    # Step 5: Export Excel Report
    export_res = client.post(
        "/api/v1/reports/export",
        json={
            "session_id": session_id,
            "format": "xlsx",
            "include_summary_sheet": True,
            "include_discrepancies_sheet": True
        }
    )
    assert export_res.status_code == 200
    export_data = export_res.json()
    assert export_data["success"] is True
    assert export_data["total_records_exported"] > 0

    # Step 6: Download Excel File
    download_res = client.get(f"/api/v1/reports/download/{session_id}?format=xlsx")
    assert download_res.status_code == 200
    assert len(download_res.content) > 0

    wb = openpyxl.load_workbook(io.BytesIO(download_res.content))
    assert "Executive Summary" in wb.sheetnames
    assert "Reconciliation Details" in wb.sheetnames
    assert "Discrepancies Log" in wb.sheetnames
