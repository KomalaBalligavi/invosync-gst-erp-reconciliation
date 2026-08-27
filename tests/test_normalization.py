"""Unit tests for NormalizationService."""

from datetime import datetime
from decimal import Decimal
import pytest
from app.models.canonical import InvoiceType, RawInvoiceRecord, SourceType
from app.models.mapping import CanonicalField
from app.services.normalization_service import NormalizationService


def test_normalize_gstin():
    """Verify GSTIN cleansing."""
    assert NormalizationService.normalize_gstin("  27aabcu9603r1zm ") == "27AABCU9603R1ZM"
    assert NormalizationService.normalize_gstin("27-AABCU-9603R1ZM") == "27AABCU9603R1ZM"
    assert NormalizationService.normalize_gstin(None) == ""


def test_normalize_invoice_number():
    """Verify alphanumeric invoice number normalization."""
    assert NormalizationService.normalize_invoice_number("INV-000452") == "INV452"
    assert NormalizationService.normalize_invoice_number("KOL/26/091") == "KOL26091"
    assert NormalizationService.normalize_invoice_number("  2026-BLR-045  ") == "2026BLR045"
    assert NormalizationService.normalize_invoice_number("00012345") == "12345"
    assert NormalizationService.normalize_invoice_number("INV # 999") == "INV999"


def test_normalize_date():
    """Verify multi-format date parsing."""
    assert NormalizationService.normalize_date("02-07-2026") == "2026-07-02"
    assert NormalizationService.normalize_date("2026/07/05") == "2026-07-05"
    assert NormalizationService.normalize_date("08/07/2026") == "2026-07-08"
    assert NormalizationService.normalize_date("2026-07-10T00:00:00") == "2026-07-10"
    assert NormalizationService.normalize_date("15-Jul-2026") == "2026-07-15"
    assert NormalizationService.normalize_date(datetime(2026, 7, 20)) == "2026-07-20"


def test_normalize_amount():
    """Verify monetary value normalization to Decimal."""
    assert NormalizationService.normalize_amount("₹ 1,18,000.00") == Decimal("118000.00")
    assert NormalizationService.normalize_amount("100000") == Decimal("100000.00")
    assert NormalizationService.normalize_amount("Rs. 15,000.50") == Decimal("15000.50")
    assert NormalizationService.normalize_amount(None) == Decimal("0.00")
    assert NormalizationService.normalize_amount("(500.00)") == Decimal("-500.00")


def test_normalize_invoice_type():
    """Verify document type detection."""
    assert NormalizationService.normalize_invoice_type("Credit Note") == InvoiceType.CREDIT_NOTE
    assert NormalizationService.normalize_invoice_type("CRN") == InvoiceType.CREDIT_NOTE
    assert NormalizationService.normalize_invoice_type("Debit Note") == InvoiceType.DEBIT_NOTE
    assert NormalizationService.normalize_invoice_type("Tax Invoice") == InvoiceType.REGULAR


def test_transform_record():
    """Verify transforming raw record into CanonicalInvoiceRecord."""
    raw = RawInvoiceRecord(
        row_index=1,
        source_type=SourceType.GST,
        raw_data={
            "GSTIN of Supplier": "27aabcu9603r1zm",
            "Invoice number": "INV-000452",
            "Invoice Date": "18-07-2026",
            "Invoice Value": "₹ 1,41,600.00",
            "Taxable Value": "120000",
            "Integrated Tax": "21600"
        }
    )
    mapping = {
        "GSTIN of Supplier": CanonicalField.GSTIN_SUPPLIER,
        "Invoice number": CanonicalField.INVOICE_NUMBER,
        "Invoice Date": CanonicalField.INVOICE_DATE,
        "Invoice Value": CanonicalField.TOTAL_INVOICE_VALUE,
        "Taxable Value": CanonicalField.TAXABLE_VALUE,
        "Integrated Tax": CanonicalField.IGST_AMOUNT
    }
    canonical = NormalizationService.transform_record(raw, mapping)
    assert canonical.gstin_supplier == "27AABCU9603R1ZM"
    assert canonical.invoice_number_raw == "INV-000452"
    assert canonical.invoice_number_normalized == "INV452"
    assert canonical.invoice_date == "2026-07-18"
    assert canonical.total_invoice_value == Decimal("141600.00")
    assert canonical.taxable_value == Decimal("120000.00")
    assert canonical.igst_amount == Decimal("21600.00")
