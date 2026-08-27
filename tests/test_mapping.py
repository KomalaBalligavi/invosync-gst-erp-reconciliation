"""Unit tests for Gemini-First MappingService."""

import json
from unittest.mock import MagicMock, patch
import pytest
from app.config import settings
from app.models.canonical import SourceType
from app.models.mapping import CanonicalField
from app.services.exceptions import GeminiServiceError
from app.services.mapping_service import MappingService


def test_generate_ai_mappings_gst():
    """Verify Gemini AI mapping for GSTR-2B layout."""
    mock_gst_response = json.dumps({
        "mappings": [
            {"source_column": "GSTIN of Supplier", "target_field": "gstin_supplier", "confidence": 0.98},
            {"source_column": "Trade/Legal Name", "target_field": "supplier_name", "confidence": 0.95},
            {"source_column": "Invoice number", "target_field": "invoice_number", "confidence": 0.97},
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

    cols = ["GSTIN of Supplier", "Trade/Legal Name", "Invoice number", "Invoice Date", "Invoice Value", "Place of supply", "Taxable Value", "Integrated Tax", "Central Tax", "State/UT Tax", "Cess"]

    with patch.object(settings, "GEMINI_API_KEY", "mock-gemini-key"):
        with patch("google.genai.Client") as MockClient:
            mock_instance = MockClient.return_value
            mock_model = MagicMock()
            mock_model.generate_content.return_value = MagicMock(text=mock_gst_response)
            mock_instance.models = mock_model

            schema = MappingService.generate_ai_mappings(
                columns=cols,
                sample_rows=[],
                source_type=SourceType.GST,
                file_name="gst_test.csv",
                total_rows=10
            )

            assert mock_model.generate_content.called
            mapped_dict = {m.source_column: m.target_field for m in schema.mappings}
            assert mapped_dict["GSTIN of Supplier"] == CanonicalField.GSTIN_SUPPLIER
            assert mapped_dict["Invoice number"] == CanonicalField.INVOICE_NUMBER
            assert mapped_dict["Invoice Date"] == CanonicalField.INVOICE_DATE
            assert mapped_dict["Invoice Value"] == CanonicalField.TOTAL_INVOICE_VALUE
            assert mapped_dict["Taxable Value"] == CanonicalField.TAXABLE_VALUE


def test_generate_ai_mappings_erp():
    """Verify Gemini AI mapping for ERP AP register layout."""
    mock_erp_response = json.dumps({
        "mappings": [
            {"source_column": "Vendor_GSTIN", "target_field": "gstin_supplier", "confidence": 0.98},
            {"source_column": "Vendor_Name", "target_field": "supplier_name", "confidence": 0.95},
            {"source_column": "Bill_No", "target_field": "invoice_number", "confidence": 0.97},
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

    cols = ["Vendor_GSTIN", "Vendor_Name", "Bill_No", "Posting_Date", "Total_Amount", "Net_Taxable_Amt", "CGST_Amt", "SGST_Amt", "IGST_Amt", "Cess_Amt", "POS"]

    with patch.object(settings, "GEMINI_API_KEY", "mock-gemini-key"):
        with patch("google.genai.Client") as MockClient:
            mock_instance = MockClient.return_value
            mock_model = MagicMock()
            mock_model.generate_content.return_value = MagicMock(text=mock_erp_response)
            mock_instance.models = mock_model

            schema = MappingService.generate_ai_mappings(
                columns=cols,
                sample_rows=[],
                source_type=SourceType.ERP,
                file_name="erp_test.csv",
                total_rows=10
            )

            assert mock_model.generate_content.called
            mapped_dict = {m.source_column: m.target_field for m in schema.mappings}
            assert mapped_dict["Vendor_GSTIN"] == CanonicalField.GSTIN_SUPPLIER
            assert mapped_dict["Bill_No"] == CanonicalField.INVOICE_NUMBER
            assert mapped_dict["Posting_Date"] == CanonicalField.INVOICE_DATE
            assert mapped_dict["Total_Amount"] == CanonicalField.TOTAL_INVOICE_VALUE
            assert mapped_dict["Net_Taxable_Amt"] == CanonicalField.TAXABLE_VALUE


def test_missing_gemini_key_raises_error():
    """Verify GeminiServiceError is raised when API key is missing."""
    with patch.object(settings, "GEMINI_API_KEY", ""):
        with pytest.raises(GeminiServiceError):
            MappingService.generate_ai_mappings(["col1"], [], SourceType.GST, "file.csv", 1)
