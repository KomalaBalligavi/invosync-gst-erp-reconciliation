"""Pass 1: Exact matching engine for InvoSync.

Performs strict equality checks across identifiers, dates, and all financial tax heads.
"""

from typing import List, Set, Tuple
from app.models.canonical import CanonicalInvoiceRecord
from app.models.reconciliation import MatchMethod, MatchStatus, ReconciliationRecord
from app.services.ai_review_service import AIReviewService
from app.services.discrepancy_service import DiscrepancyService


class ExactMatcher:
    """Pass 1 Matcher: Strict multi-field exact matching."""

    @classmethod
    def match(
        cls,
        gst_records: List[CanonicalInvoiceRecord],
        erp_records: List[CanonicalInvoiceRecord]
    ) -> Tuple[List[ReconciliationRecord], List[CanonicalInvoiceRecord], List[CanonicalInvoiceRecord]]:
        """Executes Pass 1 Exact Matching.
        
        Returns:
            Tuple of (matched_records, remaining_gst_records, remaining_erp_records)
        """
        matched_results: List[ReconciliationRecord] = []
        matched_gst_ids: Set[str] = set()
        matched_erp_ids: Set[str] = set()

        for gst in gst_records:
            if gst.record_id in matched_gst_ids:
                continue

            for erp in erp_records:
                if erp.record_id in matched_erp_ids:
                    continue

                # 1. Identifiers check (Strict raw invoice number match)
                if (gst.gstin_supplier and erp.gstin_supplier and 
                    gst.gstin_supplier == erp.gstin_supplier and
                    gst.invoice_number_raw and erp.invoice_number_raw and
                    gst.invoice_number_raw.strip().upper() == erp.invoice_number_raw.strip().upper()):
                    
                    # 2. Date check
                    if gst.invoice_date == erp.invoice_date:
                        # 3. Financial breakdown check
                        if (gst.total_invoice_value == erp.total_invoice_value and
                            gst.taxable_value == erp.taxable_value and
                            gst.cgst_amount == erp.cgst_amount and
                            gst.sgst_amount == erp.sgst_amount and
                            gst.igst_amount == erp.igst_amount and
                            gst.cess_amount == erp.cess_amount):
                            
                            # Perfect Exact Match found
                            discrepancies = DiscrepancyService.detect_discrepancies(gst, erp)
                            audit_remarks = AIReviewService.generate_audit_remarks(
                                MatchStatus.EXACT_MATCH, MatchMethod.EXACT_RULE, discrepancies
                            )
                            ai_remarks = AIReviewService.generate_ai_remarks(
                                MatchStatus.EXACT_MATCH, MatchMethod.EXACT_RULE, gst, erp, discrepancies
                            )

                            matched_results.append(
                                ReconciliationRecord(
                                    reconciliation_id=f"rec_exact_{gst.record_id}_{erp.record_id}",
                                    status=MatchStatus.EXACT_MATCH,
                                    match_method=MatchMethod.EXACT_RULE,
                                    match_confidence=1.0,
                                    gst_record=gst,
                                    erp_record=erp,
                                    discrepancies=discrepancies,
                                    ai_remarks=ai_remarks,
                                    audit_remarks=audit_remarks
                                )
                            )
                            matched_gst_ids.add(gst.record_id)
                            matched_erp_ids.add(erp.record_id)
                            break

        remaining_gst = [r for r in gst_records if r.record_id not in matched_gst_ids]
        remaining_erp = [r for r in erp_records if r.record_id not in matched_erp_ids]

        return matched_results, remaining_gst, remaining_erp
