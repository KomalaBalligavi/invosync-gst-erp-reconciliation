"""Unit tests for DiscrepancyService."""

from decimal import Decimal
import pytest
from app.models.canonical import CanonicalInvoiceRecord, InvoiceType, SourceType
from app.services.discrepancy_service import DiscrepancyService


def make_record(
    source_type: SourceType,
    inv_no: str,
    date: str,
    total: Decimal,
    taxable: Decimal,
    cgst: Decimal = Decimal("0.00"),
    sgst: Decimal = Decimal("0.00"),
    igst: Decimal = Decimal("0.00")
) -> CanonicalInvoiceRecord:
    return CanonicalInvoiceRecord(
        record_id="rec_1",
        row_index=1,
        source_type=source_type,
        gstin_supplier="27AABCU9603R1ZM",
        invoice_number_raw=inv_no,
        invoice_number_normalized=inv_no.replace("-", "").replace("/", ""),
        invoice_date=date,
        invoice_type=InvoiceType.REGULAR,
        taxable_value=taxable,
        cgst_amount=cgst,
        sgst_amount=sgst,
        igst_amount=igst,
        total_invoice_value=total
    )


def test_no_discrepancies_for_exact_match():
    """Verify exact match returns no discrepancies."""
    gst = make_record(SourceType.GST, "INV001", "2026-07-02", Decimal("118000.00"), Decimal("100000.00"), cgst=Decimal("9000.00"), sgst=Decimal("9000.00"))
    erp = make_record(SourceType.ERP, "INV001", "2026-07-02", Decimal("118000.00"), Decimal("100000.00"), cgst=Decimal("9000.00"), sgst=Decimal("9000.00"))
    discs = DiscrepancyService.detect_discrepancies(gst, erp)
    assert len(discs) == 0


def test_tax_head_swap_discrepancy():
    """Verify detection of IGST vs CGST+SGST swap."""
    gst = make_record(SourceType.GST, "HYD102", "2026-07-11", Decimal("94400.00"), Decimal("80000.00"), igst=Decimal("14400.00"))
    erp = make_record(SourceType.ERP, "HYD102", "2026-07-11", Decimal("94400.00"), Decimal("80000.00"), cgst=Decimal("7200.00"), sgst=Decimal("7200.00"))
    discs = DiscrepancyService.detect_discrepancies(gst, erp)
    assert len(discs) == 1
    assert discs[0].field_name == "tax_head_classification"
    assert "Tax head swap" in discs[0].discrepancy_note


def test_date_difference_discrepancy():
    """Verify detection of date variance."""
    gst = make_record(SourceType.GST, "DEL554", "2026-07-15", Decimal("53100.00"), Decimal("45000.00"))
    erp = make_record(SourceType.ERP, "DEL554", "2026-07-17", Decimal("53100.00"), Decimal("45000.00"))
    discs = DiscrepancyService.detect_discrepancies(gst, erp)
    assert len(discs) == 1
    assert discs[0].field_name == "invoice_date"
    assert "variance of 2 days" in discs[0].discrepancy_note


def test_total_value_mismatch_discrepancy():
    """Verify detection of total value and taxable difference."""
    gst = make_record(SourceType.GST, "INV780", "2026-07-25", Decimal("236000.00"), Decimal("200000.00"), cgst=Decimal("18000.00"), sgst=Decimal("18000.00"))
    erp = make_record(SourceType.ERP, "INV780", "2026-07-25", Decimal("177000.00"), Decimal("150000.00"), cgst=Decimal("13500.00"), sgst=Decimal("13500.00"))
    discs = DiscrepancyService.detect_discrepancies(gst, erp)
    field_names = [d.field_name for d in discs]
    assert "total_invoice_value" in field_names
    assert "taxable_value" in field_names
