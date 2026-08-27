"""Field-level discrepancy detection service for InvoSync.

Identifies exact attributes responsible for mismatches and calculates mathematical variances.
"""

from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from app.models.canonical import CanonicalInvoiceRecord
from app.models.reconciliation import FieldDiscrepancy


class DiscrepancyService:
    """Service to compute attribute-level differences between GST and ERP invoice records."""

    @staticmethod
    def detect_discrepancies(
        gst_record: Optional[CanonicalInvoiceRecord],
        erp_record: Optional[CanonicalInvoiceRecord],
        amount_tolerance: Decimal = Decimal("1.00")
    ) -> List[FieldDiscrepancy]:
        """Compares a GST invoice and an ERP invoice field-by-field and returns discrepancy details."""
        discrepancies: List[FieldDiscrepancy] = []

        if gst_record is None and erp_record is not None:
            discrepancies.append(
                FieldDiscrepancy(
                    field_name="record_presence",
                    gst_value=None,
                    erp_value=erp_record.invoice_number_raw,
                    variance_amount=erp_record.total_invoice_value,
                    discrepancy_note="Invoice present in ERP AP register but missing in GST Portal export."
                )
            )
            return discrepancies

        if erp_record is None and gst_record is not None:
            discrepancies.append(
                FieldDiscrepancy(
                    field_name="record_presence",
                    gst_value=gst_record.invoice_number_raw,
                    erp_value=None,
                    variance_amount=gst_record.total_invoice_value,
                    discrepancy_note="Invoice present in GST Portal export but missing/unbooked in ERP records."
                )
            )
            return discrepancies

        assert gst_record is not None and erp_record is not None

        # 1. Invoice Number (Raw format differences)
        if gst_record.invoice_number_raw != erp_record.invoice_number_raw:
            discrepancies.append(
                FieldDiscrepancy(
                    field_name="invoice_number",
                    gst_value=gst_record.invoice_number_raw,
                    erp_value=erp_record.invoice_number_raw,
                    variance_amount=None,
                    discrepancy_note=(
                        f"Invoice number format variance: GST '{gst_record.invoice_number_raw}' vs "
                        f"ERP '{erp_record.invoice_number_raw}' (Normalized to '{gst_record.invoice_number_normalized}')."
                    )
                )
            )

        # 2. Invoice Date difference
        if gst_record.invoice_date and erp_record.invoice_date and gst_record.invoice_date != erp_record.invoice_date:
            try:
                d1 = datetime.strptime(gst_record.invoice_date, "%Y-%m-%d")
                d2 = datetime.strptime(erp_record.invoice_date, "%Y-%m-%d")
                day_diff = abs((d1 - d2).days)
                note = f"Date difference: GST ({gst_record.invoice_date}) vs ERP ({erp_record.invoice_date}), variance of {day_diff} days."
            except Exception:
                note = f"Date mismatch: GST ({gst_record.invoice_date}) vs ERP ({erp_record.invoice_date})."
            
            discrepancies.append(
                FieldDiscrepancy(
                    field_name="invoice_date",
                    gst_value=gst_record.invoice_date,
                    erp_value=erp_record.invoice_date,
                    variance_amount=None,
                    discrepancy_note=note
                )
            )

        # 3. Total Invoice Value difference
        total_diff = abs(gst_record.total_invoice_value - erp_record.total_invoice_value)
        if total_diff > Decimal("0.00"):
            discrepancies.append(
                FieldDiscrepancy(
                    field_name="total_invoice_value",
                    gst_value=str(gst_record.total_invoice_value),
                    erp_value=str(erp_record.total_invoice_value),
                    variance_amount=total_diff,
                    discrepancy_note=(
                        f"Total invoice value difference: GST ₹{gst_record.total_invoice_value:,.2f} vs "
                        f"ERP ₹{erp_record.total_invoice_value:,.2f} (Variance: ₹{total_diff:,.2f})."
                    )
                )
            )

        # 4. Taxable Value difference
        taxable_diff = abs(gst_record.taxable_value - erp_record.taxable_value)
        if taxable_diff > Decimal("0.00"):
            discrepancies.append(
                FieldDiscrepancy(
                    field_name="taxable_value",
                    gst_value=str(gst_record.taxable_value),
                    erp_value=str(erp_record.taxable_value),
                    variance_amount=taxable_diff,
                    discrepancy_note=(
                        f"Taxable value difference: GST ₹{gst_record.taxable_value:,.2f} vs "
                        f"ERP ₹{erp_record.taxable_value:,.2f} (Variance: ₹{taxable_diff:,.2f})."
                    )
                )
            )

        # 5. Tax Head Differences (IGST vs CGST + SGST)
        gst_igst = gst_record.igst_amount
        erp_igst = erp_record.igst_amount
        gst_cgst_sgst = gst_record.cgst_amount + gst_record.sgst_amount
        erp_cgst_sgst = erp_record.cgst_amount + erp_record.sgst_amount

        # Check for Tax Head Swap
        if gst_igst > 0 and erp_cgst_sgst > 0 and gst_cgst_sgst == 0 and erp_igst == 0:
            discrepancies.append(
                FieldDiscrepancy(
                    field_name="tax_head_classification",
                    gst_value=f"IGST: ₹{gst_igst:,.2f}",
                    erp_value=f"CGST: ₹{erp_record.cgst_amount:,.2f} + SGST: ₹{erp_record.sgst_amount:,.2f}",
                    variance_amount=abs(gst_igst - erp_cgst_sgst),
                    discrepancy_note=(
                        f"Tax head swap: GST reported Integrated Tax (IGST ₹{gst_igst:,.2f}) while "
                        f"ERP entered Intra-State Tax (CGST ₹{erp_record.cgst_amount:,.2f} + SGST ₹{erp_record.sgst_amount:,.2f})."
                    )
                )
            )
        else:
            # Individual tax head checks
            if gst_record.cgst_amount != erp_record.cgst_amount:
                cgst_diff = abs(gst_record.cgst_amount - erp_record.cgst_amount)
                discrepancies.append(
                    FieldDiscrepancy(
                        field_name="cgst_amount",
                        gst_value=str(gst_record.cgst_amount),
                        erp_value=str(erp_record.cgst_amount),
                        variance_amount=cgst_diff,
                        discrepancy_note=f"CGST mismatch: GST ₹{gst_record.cgst_amount:,.2f} vs ERP ₹{erp_record.cgst_amount:,.2f}."
                    )
                )
            if gst_record.sgst_amount != erp_record.sgst_amount:
                sgst_diff = abs(gst_record.sgst_amount - erp_record.sgst_amount)
                discrepancies.append(
                    FieldDiscrepancy(
                        field_name="sgst_amount",
                        gst_value=str(gst_record.sgst_amount),
                        erp_value=str(erp_record.sgst_amount),
                        variance_amount=sgst_diff,
                        discrepancy_note=f"SGST mismatch: GST ₹{gst_record.sgst_amount:,.2f} vs ERP ₹{erp_record.sgst_amount:,.2f}."
                    )
                )
            if gst_record.igst_amount != erp_record.igst_amount:
                igst_diff = abs(gst_record.igst_amount - erp_record.igst_amount)
                discrepancies.append(
                    FieldDiscrepancy(
                        field_name="igst_amount",
                        gst_value=str(gst_record.igst_amount),
                        erp_value=str(erp_record.igst_amount),
                        variance_amount=igst_diff,
                        discrepancy_note=f"IGST mismatch: GST ₹{gst_record.igst_amount:,.2f} vs ERP ₹{erp_record.igst_amount:,.2f}."
                    )
                )

        # 6. Cess Amount difference
        if gst_record.cess_amount != erp_record.cess_amount:
            cess_diff = abs(gst_record.cess_amount - erp_record.cess_amount)
            discrepancies.append(
                FieldDiscrepancy(
                    field_name="cess_amount",
                    gst_value=str(gst_record.cess_amount),
                    erp_value=str(erp_record.cess_amount),
                    variance_amount=cess_diff,
                    discrepancy_note=f"Cess mismatch: GST ₹{gst_record.cess_amount:,.2f} vs ERP ₹{erp_record.cess_amount:,.2f}."
                )
            )

        return discrepancies
