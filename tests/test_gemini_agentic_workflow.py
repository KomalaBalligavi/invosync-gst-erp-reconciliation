"""Tests for InvoSync Gemini-First AI-Agentic Workflow.

Verifies:
1. Missing GEMINI_API_KEY strictly raises GeminiServiceError with zero fallback.
2. Gemini AI is the required intelligence layer for mapping and reconciliation decisions.
3. Schema and anti-hallucination validation on Gemini outputs.
4. Deterministic code performs only arithmetic, normalization, and safety checks.
"""

import json
from decimal import Decimal
from unittest.mock import MagicMock, patch
import pytest
from app.config import settings
from app.models.canonical import CanonicalInvoiceRecord, InvoiceType, SourceType
from app.models.config import ReconciliationConfig
from app.models.mapping import CanonicalField
from app.models.reconciliation import MatchStatus
from app.services.exceptions import GeminiServiceError
from app.services.mapping_service import MappingService
from app.services.matching_engine.orchestrator import MatchingOrchestrator


def test_mapping_service_stops_when_api_key_missing():
    """Verify MappingService raises GeminiServiceError immediately when GEMINI_API_KEY is not set."""
    with patch.object(settings, "GEMINI_API_KEY", ""):
        with pytest.raises(GeminiServiceError) as exc_info:
            MappingService.generate_ai_mappings(
                columns=["GSTIN of Supplier", "Invoice number"],
                sample_rows=[],
                source_type=SourceType.GST,
                file_name="test.csv",
                total_rows=1
            )
        assert "Google Gemini API is required" in str(exc_info.value)


def test_reconciliation_stops_when_api_key_missing():
    """Verify MatchingOrchestrator raises GeminiServiceError immediately when GEMINI_API_KEY is not set."""
    rec = CanonicalInvoiceRecord(
        record_id="rec_1",
        row_index=1,
        source_type=SourceType.GST,
        gstin_supplier="27AABCU9603R1ZM",
        invoice_number_raw="INV001",
        invoice_number_normalized="INV001",
        invoice_date="2026-07-02",
        invoice_type=InvoiceType.REGULAR,
        taxable_value=Decimal("100000.00"),
        cgst_amount=Decimal("9000.00"),
        sgst_amount=Decimal("9000.00"),
        igst_amount=Decimal("0.00"),
        total_invoice_value=Decimal("118000.00")
    )
    with patch.object(settings, "GEMINI_API_KEY", ""):
        with pytest.raises(GeminiServiceError) as exc_info:
            MatchingOrchestrator.reconcile(
                gst_records=[rec],
                erp_records=[rec],
                config=ReconciliationConfig()
            )
        assert "Google Gemini API is required" in str(exc_info.value)


def test_gemini_mapping_invocation_and_schema_validation():
    """Verify Gemini AI mapping execution and parsing."""
    mock_gemini_response = json.dumps({
        "mappings": [
            {"source_column": "GSTIN of Supplier", "target_field": "gstin_supplier", "confidence": 0.98},
            {"source_column": "Invoice number", "target_field": "invoice_number", "confidence": 0.96},
            {"source_column": "Invoice Value", "target_field": "total_invoice_value", "confidence": 0.95},
        ]
    })

    with patch.object(settings, "GEMINI_API_KEY", "mock-test-key"):
        with patch("google.genai.Client") as MockClient:
            mock_instance = MockClient.return_value
            mock_model = MagicMock()
            mock_model.generate_content.return_value = MagicMock(text=mock_gemini_response)
            mock_instance.models = mock_model

            schema = MappingService.generate_ai_mappings(
                columns=["GSTIN of Supplier", "Invoice number", "Invoice Value"],
                sample_rows=[{"GSTIN of Supplier": "27AABCU9603R1ZM", "Invoice number": "INV001", "Invoice Value": "118000.00"}],
                source_type=SourceType.GST,
                file_name="gst_portal.csv",
                total_rows=1
            )

            # Assert Gemini client was genuinely invoked
            assert mock_model.generate_content.called
            assert len(schema.mappings) == 3
            mapped_dict = {m.source_column: m.target_field for m in schema.mappings}
            assert mapped_dict["GSTIN of Supplier"] == CanonicalField.GSTIN_SUPPLIER
            assert mapped_dict["Invoice number"] == CanonicalField.INVOICE_NUMBER
            assert mapped_dict["Invoice Value"] == CanonicalField.TOTAL_INVOICE_VALUE


def test_gemini_reconciliation_decision_and_anti_hallucination():
    """Verify Gemini AI decision ingestion, anti-hallucination check, and deterministic discrepancy math."""
    gst_rec = CanonicalInvoiceRecord(
        record_id="gst_101",
        row_index=1,
        source_type=SourceType.GST,
        gstin_supplier="27AABCU9603R1ZM",
        invoice_number_raw="INV/2026/001",
        invoice_number_normalized="INV2026001",
        invoice_date="2026-07-02",
        invoice_type=InvoiceType.REGULAR,
        taxable_value=Decimal("100000.00"),
        cgst_amount=Decimal("9000.00"),
        sgst_amount=Decimal("9000.00"),
        igst_amount=Decimal("0.00"),
        total_invoice_value=Decimal("118000.00")
    )
    erp_rec = CanonicalInvoiceRecord(
        record_id="erp_201",
        row_index=1,
        source_type=SourceType.ERP,
        gstin_supplier="27AABCU9603R1ZM",
        invoice_number_raw="INV/2026/001",
        invoice_number_normalized="INV2026001",
        invoice_date="2026-07-02",
        invoice_type=InvoiceType.REGULAR,
        taxable_value=Decimal("100000.00"),
        cgst_amount=Decimal("9000.00"),
        sgst_amount=Decimal("9000.00"),
        igst_amount=Decimal("0.00"),
        total_invoice_value=Decimal("118000.00")
    )

    mock_gemini_reconciliation = json.dumps({
        "decisions": [
            {
                "status": "EXACT_MATCH",
                "gst_record_id": "gst_101",
                "erp_record_id": "erp_201",
                "confidence": 0.99,
                "reasoning": "Identical supplier GSTIN, raw invoice number, date, and tax breakdown."
            },
            {
                "status": "EXACT_MATCH",
                "gst_record_id": "hallucinated_id_999",
                "erp_record_id": "hallucinated_id_888",
                "confidence": 0.99,
                "reasoning": "Fake record"
            }
        ]
    })

    with patch.object(settings, "GEMINI_API_KEY", "mock-test-key"):
        with patch("google.genai.Client") as MockClient:
            mock_instance = MockClient.return_value
            mock_model = MagicMock()
            mock_model.generate_content.return_value = MagicMock(text=mock_gemini_reconciliation)
            mock_instance.models = mock_model

            response = MatchingOrchestrator.reconcile(
                gst_records=[gst_rec],
                erp_records=[erp_rec],
                config=ReconciliationConfig()
            )

            # Assert Gemini client was called
            assert mock_model.generate_content.called
            assert response.success is True
            # Anti-hallucination guardrail filtered out the fake ID record
            assert len(response.records) == 1
            rec = response.records[0]
            assert rec.status == MatchStatus.EXACT_MATCH
            assert rec.gst_record.record_id == "gst_101"
            assert rec.erp_record.record_id == "erp_201"
            assert response.summary.exact_matches_count == 1
            assert response.summary.matched_value == Decimal("118000.00")
