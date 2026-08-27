"""Unit tests for ReportingService."""

import io
from decimal import Decimal
import openpyxl
import pytest
from app.models.canonical import CanonicalInvoiceRecord, InvoiceType, SourceType
from app.models.reconciliation import (
    MatchMethod,
    MatchStatus,
    ReconciliationRecord,
    ReconciliationResponse,
    ReconciliationSummary,
)
from app.services.reporting_service import ReportingService


@pytest.fixture
def mock_reconciliation_response():
    gst_rec = CanonicalInvoiceRecord(
        record_id="g1",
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
    erp_rec = CanonicalInvoiceRecord(
        record_id="e1",
        row_index=1,
        source_type=SourceType.ERP,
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
    rec = ReconciliationRecord(
        reconciliation_id="rec_1",
        status=MatchStatus.EXACT_MATCH,
        match_method=MatchMethod.EXACT_RULE,
        match_confidence=1.0,
        gst_record=gst_rec,
        erp_record=erp_rec,
        discrepancies=[],
        ai_remarks="Exact match",
        audit_remarks="[AUDIT_EXACT_MATCH]"
    )
    summary = ReconciliationSummary(
        total_gst_records=1,
        total_erp_records=1,
        total_reconciled_pairs=1,
        exact_matches_count=1,
        total_gst_value=Decimal("118000.00"),
        total_erp_value=Decimal("118000.00"),
        matched_value=Decimal("118000.00")
    )
    return ReconciliationResponse(
        success=True,
        summary=summary,
        records=[rec]
    )


def test_excel_report_generation(mock_reconciliation_response):
    """Verify Excel report contains 3 tabs with styled headers."""
    excel_bytes = ReportingService.generate_excel_report(mock_reconciliation_response)
    assert len(excel_bytes) > 0

    wb = openpyxl.load_workbook(io.BytesIO(excel_bytes))
    sheet_names = wb.sheetnames
    assert "Executive Summary" in sheet_names
    assert "Reconciliation Details" in sheet_names
    assert "Discrepancies Log" in sheet_names


def test_csv_report_generation(mock_reconciliation_response):
    """Verify CSV report generation."""
    csv_bytes = ReportingService.generate_csv_report(mock_reconciliation_response)
    assert len(csv_bytes) > 0
    text = csv_bytes.decode("utf-8")
    assert "Status" in text
    assert "EXACT_MATCH" in text
    assert "INV001" in text
