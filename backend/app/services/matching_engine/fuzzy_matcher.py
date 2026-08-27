"""Pass 2: Configurable fuzzy and tolerance matching engine for InvoSync.

Applies user-configured tolerances for amount rounding, date variances, RapidFuzz string similarity,
and tax head classification differences.
"""

from datetime import datetime
from decimal import Decimal
from typing import List, Optional, Set, Tuple
from rapidfuzz import fuzz
from app.models.canonical import CanonicalInvoiceRecord
from app.models.config import MatchingTolerances
from app.models.reconciliation import MatchMethod, MatchStatus, ReconciliationRecord
from app.services.ai_review_service import AIReviewService
from app.services.discrepancy_service import DiscrepancyService


class FuzzyMatcher:
    """Pass 2 Matcher: Configurable rule & fuzzy matching."""

    @classmethod
    def _calculate_date_difference(cls, date_str1: str, date_str2: str) -> Optional[int]:
        """Returns the absolute difference in days between two ISO date strings."""
        if not date_str1 or not date_str2:
            return None
        try:
            d1 = datetime.strptime(date_str1, "%Y-%m-%d")
            d2 = datetime.strptime(date_str2, "%Y-%m-%d")
            return abs((d1 - d2).days)
        except Exception:
            return None

    @classmethod
    def _calculate_inv_similarity(cls, inv1_raw: str, inv1_norm: str, inv2_raw: str, inv2_norm: str) -> float:
        """Calculates string similarity percentage between two invoice numbers."""
        if inv1_norm and inv2_norm and inv1_norm == inv2_norm:
            return 100.0
        
        sim_norm = fuzz.ratio(inv1_norm, inv2_norm)
        sim_raw = fuzz.ratio(inv1_raw.upper(), inv2_raw.upper())
        sim_token = fuzz.token_sort_ratio(inv1_raw.upper(), inv2_raw.upper())
        
        return max(sim_norm, sim_raw, sim_token)

    @classmethod
    def match(
        cls,
        gst_records: List[CanonicalInvoiceRecord],
        erp_records: List[CanonicalInvoiceRecord],
        tolerances: MatchingTolerances
    ) -> Tuple[List[ReconciliationRecord], List[CanonicalInvoiceRecord], List[CanonicalInvoiceRecord]]:
        """Executes Pass 2 Fuzzy and Tolerance Matching.
        
        Returns:
            Tuple of (matched_records, remaining_gst_records, remaining_erp_records)
        """
        matched_results: List[ReconciliationRecord] = []
        matched_gst_ids: Set[str] = set()
        matched_erp_ids: Set[str] = set()

        for gst in gst_records:
            if gst.record_id in matched_gst_ids:
                continue

            best_match: Optional[CanonicalInvoiceRecord] = None
            highest_score = 0.0

            for erp in erp_records:
                if erp.record_id in matched_erp_ids:
                    continue

                # 1. GSTIN Check (Must match)
                if not (gst.gstin_supplier and erp.gstin_supplier and gst.gstin_supplier == erp.gstin_supplier):
                    continue

                # 2. Invoice Number Similarity
                inv_sim = cls._calculate_inv_similarity(
                    gst.invoice_number_raw, gst.invoice_number_normalized,
                    erp.invoice_number_raw, erp.invoice_number_normalized
                )
                
                if inv_sim < tolerances.fuzzy_similarity_threshold and (gst.invoice_number_normalized != erp.invoice_number_normalized):
                    continue

                # 3. Total Value Tolerance Check
                amount_diff = abs(gst.total_invoice_value - erp.total_invoice_value)
                if amount_diff > tolerances.amount_tolerance:
                    # Amount differs beyond tolerance -> Not a candidate for Partial Match in Pass 2
                    continue

                # 4. Date Tolerance Check
                day_diff = cls._calculate_date_difference(gst.invoice_date, erp.invoice_date)
                if day_diff is not None and day_diff > tolerances.date_tolerance_days:
                    continue

                # Candidate score evaluation
                score = (inv_sim * 0.5) + (100.0 - float(amount_diff) * 10.0) * 0.3 + (100.0 - (day_diff or 0) * 10.0) * 0.2
                if score > highest_score:
                    highest_score = score
                    best_match = erp

            if best_match is not None:
                erp = best_match
                discrepancies = DiscrepancyService.detect_discrepancies(gst, erp, tolerances.amount_tolerance)
                
                # If there are any discrepancies, classify as PARTIAL_MATCH
                status = MatchStatus.PARTIAL_MATCH if len(discrepancies) > 0 else MatchStatus.EXACT_MATCH
                
                audit_remarks = AIReviewService.generate_audit_remarks(
                    status, MatchMethod.FUZZY_RULE, discrepancies
                )
                ai_remarks = AIReviewService.generate_ai_remarks(
                    status, MatchMethod.FUZZY_RULE, gst, erp, discrepancies
                )

                matched_results.append(
                    ReconciliationRecord(
                        reconciliation_id=f"rec_fuzzy_{gst.record_id}_{erp.record_id}",
                        status=status,
                        match_method=MatchMethod.FUZZY_RULE,
                        match_confidence=round(min(highest_score / 100.0, 0.99), 2),
                        gst_record=gst,
                        erp_record=erp,
                        discrepancies=discrepancies,
                        ai_remarks=ai_remarks,
                        audit_remarks=audit_remarks
                    )
                )
                matched_gst_ids.add(gst.record_id)
                matched_erp_ids.add(erp.record_id)

        remaining_gst = [r for r in gst_records if r.record_id not in matched_gst_ids]
        remaining_erp = [r for r in erp_records if r.record_id not in matched_erp_ids]

        return matched_results, remaining_gst, remaining_erp
