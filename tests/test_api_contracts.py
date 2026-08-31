"""Automated tests for InvoSync Phase 2B API contracts and sample datasets."""

import json
import os
from unittest.mock import MagicMock, patch
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from app.config import settings
from app.main import app

client = TestClient(app)


def test_health_check_endpoint():
    """Verify health check endpoint returns 200 OK."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_openapi_docs_generated():
    """Verify OpenAPI documentation and schemas are registered."""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    paths = schema["paths"]
    
    # Verify all 5 core endpoints exist in OpenAPI schema
    assert "/api/v1/upload" in paths
    assert "/api/v1/mapping/suggest" in paths
    assert "/api/v1/mapping/confirm" in paths
    assert "/api/v1/reconcile" in paths
    assert "/api/v1/reports/export" in paths


def test_file_upload_contract():
    """Verify file upload endpoint contract."""
    response = client.post(
        "/api/v1/upload",
        files={
            "gst_file": ("gst_portal_sample.csv", b"GSTIN of Supplier,Invoice number\n27AABCU9603R1ZM,INV001", "text/csv"),
            "erp_file": ("erp_invoices_sample.csv", b"Vendor_GSTIN,Bill_No\n27AABCU9603R1ZM,INV001", "text/csv"),
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["gst_file"] is not None
    assert data["erp_file"] is not None
    assert data["gst_file"]["file_name"] == "gst_portal_sample.csv"
    assert data["erp_file"]["file_name"] == "erp_invoices_sample.csv"


def test_file_upload_validation_error():
    """Verify file upload validation error when no files provided."""
    response = client.post("/api/v1/upload")
    assert response.status_code == 400


def test_mapping_suggest_contract():
    """Verify column mapping suggestion endpoint contract."""
    mock_resp = json.dumps({
        "mappings": [
            {"source_column": "GSTIN of Supplier", "target_field": "gstin_supplier", "confidence": 0.98},
            {"source_column": "Invoice number", "target_field": "invoice_number", "confidence": 0.97}
        ]
    })
    with patch.object(settings, "GEMINI_API_KEY", "mock-key"):
        with patch("google.genai.Client") as MockClient:
            mock_instance = MockClient.return_value
            mock_model = MagicMock()
            mock_model.generate_content.return_value = MagicMock(text=mock_resp)
            mock_instance.models = mock_model

            response = client.post("/api/v1/mapping/suggest", json={})
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["gst_schema"] is not None
            assert data["erp_schema"] is not None
            assert len(data["gst_schema"]["mappings"]) > 0
            assert len(data["erp_schema"]["mappings"]) > 0


def test_mapping_confirm_contract():
    """Verify mapping confirmation endpoint contract."""
    payload = {
        "gst_mappings": {
            "GSTIN of Supplier": "gstin_supplier",
            "Invoice number": "invoice_number",
            "Invoice Date": "invoice_date",
            "Invoice Value": "total_invoice_value"
        },
        "erp_mappings": {
            "Vendor_GSTIN": "gstin_supplier",
            "Bill_No": "invoice_number",
            "Posting_Date": "invoice_date",
            "Total_Amount": "total_invoice_value"
        }
    }
    response = client.post("/api/v1/mapping/confirm", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["is_valid"] is True
    assert len(data["missing_essential_fields_gst"]) == 0
    assert len(data["missing_essential_fields_erp"]) == 0


def test_mapping_confirm_missing_fields():
    """Verify mapping confirmation detects missing essential fields."""
    payload = {
        "gst_mappings": {
            "GSTIN of Supplier": "gstin_supplier"
        },
        "erp_mappings": {
            "Vendor_GSTIN": "gstin_supplier"
        }
    }
    response = client.post("/api/v1/mapping/confirm", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is False
    assert data["is_valid"] is False
    assert len(data["missing_essential_fields_gst"]) > 0
    assert len(data["missing_essential_fields_erp"]) > 0


def test_reconciliation_contract():
    """Verify reconciliation configuration and execution contract."""
    payload = {
        "config": {
            "tolerances": {
                "amount_tolerance": 1.0,
                "date_tolerance_days": 3,
                "fuzzy_similarity_threshold": 90.0,
                "enable_tax_head_swap_partial": True
            },
            "ai_instructions": {
                "instructions_text": "Treat minor invoice prefix variations as partial matches.",
                "enable_ai_candidate_matching": True,
                "ai_confidence_cutoff": 0.75
            }
        }
    }
    response = client.post("/api/v1/reconcile", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "summary" in data
    assert "records" in data
    assert "total_gst_records" in data["summary"]


def test_report_export_contract():
    """Verify report export contract."""
    payload = {
        "format": "xlsx",
        "include_summary_sheet": True,
        "include_discrepancies_sheet": True
    }
    response = client.post("/api/v1/reports/export", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["format"] == "xlsx"
    assert "InvoSync_Reconciliation_Report.xlsx" in data["file_name"]


def test_sample_datasets_integrity():
    """Verify sample datasets exist in both CSV and XLSX and have 18 rows."""
    gst_csv = "sample_data/gst_portal_sample.csv"
    gst_xlsx = "sample_data/gst_portal_sample.xlsx"
    erp_csv = "sample_data/erp_invoices_sample.csv"
    erp_xlsx = "sample_data/erp_invoices_sample.xlsx"

    assert os.path.exists(gst_csv), f"Missing {gst_csv}"
    assert os.path.exists(gst_xlsx), f"Missing {gst_xlsx}"
    assert os.path.exists(erp_csv), f"Missing {erp_csv}"
    assert os.path.exists(erp_xlsx), f"Missing {erp_xlsx}"

    df_gst_csv = pd.read_csv(gst_csv)
    df_gst_xlsx = pd.read_excel(gst_xlsx)
    df_erp_csv = pd.read_csv(erp_csv)
    df_erp_xlsx = pd.read_excel(erp_xlsx)

    assert len(df_gst_csv) == 20
    assert len(df_gst_xlsx) == 20
    assert len(df_erp_csv) == 20
    assert len(df_erp_xlsx) == 20

    # Verify column structures differ (to test AI mapping)
    assert "GSTIN of Supplier" in df_gst_csv.columns
    assert "Vendor_GSTIN" in df_erp_csv.columns
    assert "Invoice number" in df_gst_csv.columns
    assert "Bill_No" in df_erp_csv.columns
