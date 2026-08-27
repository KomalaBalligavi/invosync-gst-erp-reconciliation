"""Data normalization service for InvoSync.

Cleanses and standardizes core invoice fields (GSTIN, Invoice Number, Dates, Financial Amounts,
Invoice Types) into CanonicalInvoiceRecord objects.
"""

import re
import uuid
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any, Dict, Optional
from app.models.canonical import (
    CanonicalInvoiceRecord,
    InvoiceType,
    RawInvoiceRecord,
    SourceType,
)
from app.models.mapping import CanonicalField


class NormalizationService:
    """Service providing normalization rules and record transformation."""

    @staticmethod
    def normalize_gstin(val: Any) -> str:
        """Cleanses GSTIN: uppercase, strips whitespace, extracts 15-char string."""
        if not val:
            return ""
        s = str(val).strip().upper()
        # Remove any internal spaces or hyphens
        s = re.sub(r"[\s\-]", "", s)
        return s

    @staticmethod
    def normalize_invoice_number(val: Any) -> str:
        """Cleanses invoice number into a canonical alphanumeric comparison key.
        
        Removes delimiters (-, /, spaces), converts to uppercase, and strips leading zeros
        from the numeric portion.
        Example: 'INV-000452' -> 'INV452', 'KOL/26/091' -> 'KOL26091', ' 2026-BLR-045 ' -> '2026BLR045'.
        """
        if not val:
            return ""
        s = str(val).strip().upper()
        # Remove common delimiters
        clean = re.sub(r"[\s\-\/\_\.\:\#]", "", s)
        # Strip leading zeros after alpha prefixes (e.g. INV000452 -> INV452)
        clean = re.sub(r"^([A-Z]+)0+(\d+)", r"\1\2", clean)
        # Strip pure leading zeros (e.g. 000123 -> 123)
        clean = re.sub(r"^0+(\d+)", r"\1", clean)
        return clean

    @staticmethod
    def normalize_date(val: Any) -> str:
        """Converts diverse date representations into standard ISO YYYY-MM-DD string."""
        if not val:
            return ""
        if isinstance(val, (datetime, date)):
            return val.strftime("%Y-%m-%d")
        
        s = str(val).strip()
        # If timestamp string (e.g. 2026-07-02T00:00:00)
        if "T" in s:
            s = s.split("T")[0]

        # Common format patterns
        formats = [
            "%Y-%m-%d",
            "%d-%m-%Y",
            "%d/%m/%Y",
            "%m/%d/%Y",
            "%Y/%m/%d",
            "%d.%m.%Y",
            "%Y.%m.%d",
            "%d-%b-%Y",
            "%d-%B-%Y",
            "%d %b %Y",
            "%d %B %Y",
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(s, fmt)
                return dt.strftime("%Y-%m-%d")
            except ValueError:
                continue

        # If date format is unrecognized, return raw string stripped
        return s

    @staticmethod
    def normalize_amount(val: Any) -> Decimal:
        """Cleanses financial values, handles currency symbols, and standardizes to Decimal."""
        if val is None or val == "":
            return Decimal("0.00")
        if isinstance(val, Decimal):
            return val.quantize(Decimal("0.01"))
        if isinstance(val, (int, float)):
            return Decimal(str(val)).quantize(Decimal("0.01"))
        
        s = str(val).strip()
        # Remove currency symbols (₹, $, Rs., INR), spaces, and commas
        s = re.sub(r"[₹\$\s\,]|INR|Rs\.?", "", s, flags=re.IGNORECASE)
        # Handle parentheses indicating negative amounts (e.g. (1,200.00))
        if s.startswith("(") and s.endswith(")"):
            s = "-" + s[1:-1]

        try:
            return Decimal(s).quantize(Decimal("0.01"))
        except (InvalidOperation, ValueError):
            return Decimal("0.00")

    @staticmethod
    def normalize_invoice_type(val: Any) -> InvoiceType:
        """Categorizes document type into REGULAR, CREDIT_NOTE, or DEBIT_NOTE."""
        if not val:
            return InvoiceType.REGULAR
        s = str(val).strip().upper()
        if any(keyword in s for keyword in ["CREDIT", "CRN", "CR_NOTE", "CN"]):
            return InvoiceType.CREDIT_NOTE
        if any(keyword in s for keyword in ["DEBIT", "DBN", "DR_NOTE", "DN"]):
            return InvoiceType.DEBIT_NOTE
        return InvoiceType.REGULAR

    @classmethod
    def transform_record(
        cls,
        raw_record: RawInvoiceRecord,
        mapping: Dict[str, Optional[CanonicalField]]
    ) -> CanonicalInvoiceRecord:
        """Transforms an immutable RawInvoiceRecord into a CanonicalInvoiceRecord using confirmed mappings."""
        raw_data = raw_record.raw_data
        
        # Build inverted mapping: CanonicalField -> source_column
        field_to_col: Dict[CanonicalField, str] = {}
        for col, target in mapping.items():
            if target:
                field_to_col[target] = col

        # Extract values
        gstin_supplier_raw = raw_data.get(field_to_col.get(CanonicalField.GSTIN_SUPPLIER, ""), "")
        gstin_recipient_raw = raw_data.get(field_to_col.get(CanonicalField.GSTIN_RECIPIENT, ""), "")
        supplier_name_raw = raw_data.get(field_to_col.get(CanonicalField.SUPPLIER_NAME, ""), "")
        inv_no_raw = raw_data.get(field_to_col.get(CanonicalField.INVOICE_NUMBER, ""), "")
        inv_date_raw = raw_data.get(field_to_col.get(CanonicalField.INVOICE_DATE, ""), "")
        inv_type_raw = raw_data.get(field_to_col.get(CanonicalField.INVOICE_TYPE, ""), "")
        
        taxable_raw = raw_data.get(field_to_col.get(CanonicalField.TAXABLE_VALUE, ""), "")
        cgst_raw = raw_data.get(field_to_col.get(CanonicalField.CGST_AMOUNT, ""), "")
        sgst_raw = raw_data.get(field_to_col.get(CanonicalField.SGST_AMOUNT, ""), "")
        igst_raw = raw_data.get(field_to_col.get(CanonicalField.IGST_AMOUNT, ""), "")
        cess_raw = raw_data.get(field_to_col.get(CanonicalField.CESS_AMOUNT, ""), "")
        total_raw = raw_data.get(field_to_col.get(CanonicalField.TOTAL_INVOICE_VALUE, ""), "")
        pos_raw = raw_data.get(field_to_col.get(CanonicalField.POS_STATE_CODE, ""), "")

        # Normalization
        gstin_supplier = cls.normalize_gstin(gstin_supplier_raw)
        gstin_recipient = cls.normalize_gstin(gstin_recipient_raw) if gstin_recipient_raw else None
        supplier_name = str(supplier_name_raw).strip() if supplier_name_raw else None
        invoice_number_raw_str = str(inv_no_raw).strip() if inv_no_raw is not None else ""
        invoice_number_normalized = cls.normalize_invoice_number(invoice_number_raw_str)
        invoice_date = cls.normalize_date(inv_date_raw)
        invoice_type = cls.normalize_invoice_type(inv_type_raw)
        
        taxable_value = cls.normalize_amount(taxable_raw)
        cgst_amount = cls.normalize_amount(cgst_raw)
        sgst_amount = cls.normalize_amount(sgst_raw)
        igst_amount = cls.normalize_amount(igst_raw)
        cess_amount = cls.normalize_amount(cess_raw)
        total_invoice_value = cls.normalize_amount(total_raw)

        # If total value is 0.00 but components exist, calculate total
        if total_invoice_value == Decimal("0.00") and (taxable_value > 0 or cgst_amount > 0 or igst_amount > 0):
            total_invoice_value = taxable_value + cgst_amount + sgst_amount + igst_amount + cess_amount

        pos_state_code = str(pos_raw).strip() if pos_raw else None

        return CanonicalInvoiceRecord(
            record_id=str(uuid.uuid4()),
            row_index=raw_record.row_index,
            source_type=raw_record.source_type,
            gstin_supplier=gstin_supplier,
            gstin_recipient=gstin_recipient,
            supplier_name=supplier_name,
            invoice_number_raw=invoice_number_raw_str,
            invoice_number_normalized=invoice_number_normalized,
            invoice_date=invoice_date,
            invoice_type=invoice_type,
            taxable_value=taxable_value,
            cgst_amount=cgst_amount,
            sgst_amount=sgst_amount,
            igst_amount=igst_amount,
            cess_amount=cess_amount,
            total_invoice_value=total_invoice_value,
            pos_state_code=pos_state_code,
            raw_reference=raw_data
        )
