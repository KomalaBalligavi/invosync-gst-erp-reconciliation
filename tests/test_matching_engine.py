"""Unit and integration tests for Gemini-First MatchingEngine."""

import json
from decimal import Decimal
from unittest.mock import MagicMock, patch
import pytest
from app.config import settings
from app.models.canonical import SourceType
from app.models.config import MatchingTolerances, ReconciliationConfig
from app.models.mapping import CanonicalField
from app.models.reconciliation import MatchMethod, MatchStatus
from app.services.ingestion_service import IngestionService
from app.services.matching_engine.orchestrator import MatchingOrchestrator
from app.services.normalization_service import NormalizationService


@pytest.fixture
def sample_normalized_records():
    """Ingests and normalizes the 18 GST and 18 ERP sample records."""
    with open("sample_data/gst_portal_sample.csv", "rb") as f:
        gst_bytes = f.read()
    with open("sample_data/erp_invoices_sample.csv", "rb") as f:
        erp_bytes = f.read()

    _, raw_gst = IngestionService.parse_file(gst_bytes, "gst.csv", SourceType.GST, "gst1")
    _, raw_erp = IngestionService.parse_file(erp_bytes, "erp.csv", SourceType.ERP, "erp1")

    gst_mapping = {
        "GSTIN of Supplier": CanonicalField.GSTIN_SUPPLIER,
        "Trade/Legal Name": CanonicalField.SUPPLIER_NAME,
        "Invoice number": CanonicalField.INVOICE_NUMBER,
        "Invoice type": CanonicalField.INVOICE_TYPE,
        "Invoice Date": CanonicalField.INVOICE_DATE,
        "Invoice Value": CanonicalField.TOTAL_INVOICE_VALUE,
        "Place of supply": CanonicalField.POS_STATE_CODE,
        "Taxable Value": CanonicalField.TAXABLE_VALUE,
        "Integrated Tax": CanonicalField.IGST_AMOUNT,
        "Central Tax": CanonicalField.CGST_AMOUNT,
        "State/UT Tax": CanonicalField.SGST_AMOUNT,
        "Cess": CanonicalField.CESS_AMOUNT,
    }

    erp_mapping = {
        "Vendor_GSTIN": CanonicalField.GSTIN_SUPPLIER,
        "Vendor_Name": CanonicalField.SUPPLIER_NAME,
        "Bill_No": CanonicalField.INVOICE_NUMBER,
        "Doc_Type": CanonicalField.INVOICE_TYPE,
        "Posting_Date": CanonicalField.INVOICE_DATE,
        "Total_Amount": CanonicalField.TOTAL_INVOICE_VALUE,
        "Net_Taxable_Amt": CanonicalField.TAXABLE_VALUE,
        "CGST_Amt": CanonicalField.CGST_AMOUNT,
        "SGST_Amt": CanonicalField.SGST_AMOUNT,
        "IGST_Amt": CanonicalField.IGST_AMOUNT,
        "Cess_Amt": CanonicalField.CESS_AMOUNT,
        "POS": CanonicalField.POS_STATE_CODE,
    }

    gst_canon = [NormalizationService.transform_record(r, gst_mapping) for r in raw_gst]
    erp_canon = [NormalizationService.transform_record(r, erp_mapping) for r in raw_erp]

    return gst_canon, erp_canon


def test_full_reconciliation_sample_dataset(sample_normalized_records):
    """Verifies that Gemini reconciliation decisions are ingested and verified against the sample records."""
    gst_records, erp_records = sample_normalized_records

    # Map record IDs for mock Gemini response
    gst_inv_map = {r.invoice_number_raw: r.record_id for r in gst_records}
    erp_inv_map = {r.invoice_number_raw: r.record_id for r in erp_records}

    mock_decisions = {
        "decisions": [
            # Exact Matches
            {"status": "EXACT_MATCH", "gst_record_id": gst_inv_map["INV/2026/001"], "erp_record_id": erp_inv_map["INV/2026/001"], "confidence": 1.0, "reasoning": "Exact match"},
            {"status": "EXACT_MATCH", "gst_record_id": gst_inv_map["2026-BLR-045"], "erp_record_id": erp_inv_map["2026-BLR-045"], "confidence": 1.0, "reasoning": "Exact match"},
            {"status": "EXACT_MATCH", "gst_record_id": gst_inv_map["CRN/26-27/012"], "erp_record_id": erp_inv_map["CRN/26-27/012"], "confidence": 1.0, "reasoning": "Exact match"},
            {"status": "EXACT_MATCH", "gst_record_id": gst_inv_map["MUM/2026/899"], "erp_record_id": erp_inv_map["MUM/2026/899"], "confidence": 1.0, "reasoning": "Exact match"},
            # Partial Matches
            {"status": "PARTIAL_MATCH", "gst_record_id": gst_inv_map["HYD/2026/102"], "erp_record_id": erp_inv_map["HYD/2026/102"], "confidence": 0.95, "reasoning": "Tax head swap"},
            {"status": "PARTIAL_MATCH", "gst_record_id": gst_inv_map["DEL-2026-554"], "erp_record_id": erp_inv_map["DEL-2026-554"], "confidence": 0.95, "reasoning": "Date variance"},
            {"status": "PARTIAL_MATCH", "gst_record_id": gst_inv_map["INV-000452"], "erp_record_id": erp_inv_map["INV452"], "confidence": 0.92, "reasoning": "Fuzzy invoice number"},
            {"status": "PARTIAL_MATCH", "gst_record_id": gst_inv_map["KOL/26/091"], "erp_record_id": erp_inv_map["KOL-26-091"], "confidence": 0.92, "reasoning": "Delimiter difference"},
            {"status": "PARTIAL_MATCH", "gst_record_id": gst_inv_map["TN-2026-331"], "erp_record_id": erp_inv_map["TN-2026-331"], "confidence": 0.96, "reasoning": "Rounding variance"},
            {"status": "PARTIAL_MATCH", "gst_record_id": gst_inv_map["PUN/JUL/014"], "erp_record_id": erp_inv_map["PUN-JUL-014"], "confidence": 0.94, "reasoning": "Date drift & delimiter"},
            # Unmatched
            {"status": "UNMATCHED", "gst_record_id": gst_inv_map["GST-ONLY-101"], "erp_record_id": None, "confidence": 1.0, "reasoning": "Present only in GST"},
            {"status": "UNMATCHED", "gst_record_id": None, "erp_record_id": erp_inv_map["ERP-ONLY-201"], "confidence": 1.0, "reasoning": "Present only in ERP"},
        ]
    }

    with patch.object(settings, "GEMINI_API_KEY", "mock-key"):
        with patch("google.genai.Client") as MockClient:
            mock_instance = MockClient.return_value
            mock_model = MagicMock()
            mock_model.generate_content.return_value = MagicMock(text=json.dumps(mock_decisions))
            mock_instance.models = mock_model

            response = MatchingOrchestrator.reconcile(gst_records, erp_records, ReconciliationConfig())
            assert mock_model.generate_content.called

            summary = response.summary
            records = response.records

            assert summary.total_gst_records == 20
            assert summary.total_erp_records == 20
            assert summary.exact_matches_count >= 4
            assert summary.partial_matches_count >= 5

            record_map = {}
            for r in records:
                if r.gst_record:
                    record_map[r.gst_record.invoice_number_raw] = r

            # Scenario 1: Exact Match
            assert record_map["INV/2026/001"].status == MatchStatus.EXACT_MATCH

            # Scenario 5: Tax head swap
            assert record_map["HYD/2026/102"].status == MatchStatus.PARTIAL_MATCH
            assert any(d.field_name == "tax_head_classification" for d in record_map["HYD/2026/102"].discrepancies)

            # Scenario 6: Date variance
            assert record_map["DEL-2026-554"].status == MatchStatus.PARTIAL_MATCH
            assert any(d.field_name == "invoice_date" for d in record_map["DEL-2026-554"].discrepancies)
