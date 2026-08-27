"""AI review and audit remarks generation service for InvoSync.

Generates evidence-grounded AI explanations and structured audit notes for all reconciled
and unmatched invoice records.
"""

from datetime import datetime, timezone
import logging
from typing import List, Optional
from app.config import settings
from app.models.canonical import CanonicalInvoiceRecord
from app.models.reconciliation import (
    FieldDiscrepancy,
    MatchMethod,
    MatchStatus,
)

logger = logging.getLogger(__name__)


class AIReviewService:
    """Service to generate evidence-based AI remarks and timestamped audit logs."""

    @classmethod
    def generate_audit_remarks(
        cls,
        status: MatchStatus,
        match_method: MatchMethod,
        discrepancies: List[FieldDiscrepancy],
        is_duplicate: bool = False,
        duplicate_source: Optional[str] = None
    ) -> str:
        """Constructs a deterministic, structured audit log string."""
        now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
        
        if is_duplicate:
            return f"[{now_utc}] [AUDIT_DUPLICATE_ENTRY] Duplicate invoice record detected in {duplicate_source}. Record flagged for accounting review."

        if status == MatchStatus.EXACT_MATCH:
            return f"[{now_utc}] [AUDIT_EXACT_MATCH] Pathway: {match_method.value}. All identifiers, dates, and financial tax heads matched with 100% precision."

        if status == MatchStatus.PARTIAL_MATCH:
            discrepancy_tags = ", ".join([d.field_name for d in discrepancies]) or "secondary field variation"
            return f"[{now_utc}] [AUDIT_PARTIAL_MATCH] Pathway: {match_method.value}. Primary record match established; field variances detected in [{discrepancy_tags}]."

        # UNMATCHED
        if not discrepancies:
            return f"[{now_utc}] [AUDIT_UNMATCHED] No matching counterpart record found in dataset."
        
        primary_disc = discrepancies[0].discrepancy_note
        return f"[{now_utc}] [AUDIT_UNMATCHED] Discrepancy: {primary_disc}"

    @classmethod
    def generate_ai_remarks(
        cls,
        status: MatchStatus,
        match_method: MatchMethod,
        gst_record: Optional[CanonicalInvoiceRecord],
        erp_record: Optional[CanonicalInvoiceRecord],
        discrepancies: List[FieldDiscrepancy],
        is_duplicate: bool = False,
        duplicate_source: Optional[str] = None
    ) -> str:
        """Generates evidence-grounded AI review remarks for business users."""
        if is_duplicate:
            return f"Duplicate invoice record detected in {duplicate_source} export (Invoice #{gst_record.invoice_number_raw if gst_record else (erp_record.invoice_number_raw if erp_record else 'N/A')}). Requires review to prevent double claim."

        if status == MatchStatus.EXACT_MATCH:
            return "Complete exact match verified across supplier GSTIN, invoice number, billing date, and all tax breakdown components."

        if status == MatchStatus.PARTIAL_MATCH:
            notes = [d.discrepancy_note for d in discrepancies]
            if notes:
                return "Partial match established: " + " | ".join(notes)
            return "Partial match established within configured tolerances."

        # UNMATCHED
        if gst_record is not None and erp_record is None:
            return (
                f"Invoice #{gst_record.invoice_number_raw} (GSTIN: {gst_record.gstin_supplier}, Amount: ₹{gst_record.total_invoice_value:,.2f}) "
                f"is present in GST Portal export but missing in ERP records. Action: Verify if vendor bill was received or booked in AP ledger."
            )

        if erp_record is not None and gst_record is None:
            return (
                f"Invoice #{erp_record.invoice_number_raw} (Supplier GSTIN: {erp_record.gstin_supplier}, Amount: ₹{erp_record.total_invoice_value:,.2f}) "
                f"is booked in ERP but missing in GST Portal export. Action: Contact supplier to ensure GSTR-1 filing for Input Tax Credit eligibility."
            )

        if gst_record is not None and erp_record is not None:
            notes = [d.discrepancy_note for d in discrepancies]
            summary_notes = " | ".join(notes) if notes else "Total amount difference beyond allowable tolerance."
            return (
                f"Core identifiers matched (GSTIN: {gst_record.gstin_supplier}, Inv: {gst_record.invoice_number_raw}), "
                f"but significant discrepancies exist: {summary_notes}"
            )

        return "Unmatched invoice record requiring manual inspection."
