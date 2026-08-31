"""Pass 3: AI-Assisted Candidate Matching Engine for InvoSync.

Applies Gemini AI contextual reasoning to evaluate ambiguous or complex candidate pairs,
enforcing anti-hallucination validation and deterministic fallback.
"""

import json
import logging
from typing import Any, Dict, List, Optional, Set, Tuple
from app.config import settings
from app.models.canonical import CanonicalInvoiceRecord
from app.models.config import AIInstructions, MatchingTolerances
from app.models.reconciliation import MatchMethod, MatchStatus, ReconciliationRecord
from app.services.ai_review_service import AIReviewService
from app.services.discrepancy_service import DiscrepancyService
from app.services.exceptions import GeminiServiceError

logger = logging.getLogger(__name__)


class AIMatcher:
    """Pass 3 Matcher: AI-assisted contextual matching with deterministic fallback."""

    @classmethod
    def _deterministic_candidate_matching(
        cls,
        gst_records: List[CanonicalInvoiceRecord],
        erp_records: List[CanonicalInvoiceRecord],
        tolerances: MatchingTolerances,
        instructions: AIInstructions
    ) -> Tuple[List[ReconciliationRecord], List[CanonicalInvoiceRecord], List[CanonicalInvoiceRecord]]:
        """Fallback deterministic matching for candidate records with shared supplier or invoice features."""
        matched_results: List[ReconciliationRecord] = []
        matched_gst_ids: Set[str] = set()
        matched_erp_ids: Set[str] = set()

        for gst in gst_records:
            if gst.record_id in matched_gst_ids:
                continue

            for erp in erp_records:
                if erp.record_id in matched_erp_ids:
                    continue

                # Match if GSTIN matches and invoice normalized is identical even if amount variance is present
                if (gst.gstin_supplier and erp.gstin_supplier and
                    gst.gstin_supplier == erp.gstin_supplier and
                    gst.invoice_number_normalized and erp.invoice_number_normalized and
                    gst.invoice_number_normalized == erp.invoice_number_normalized):
                    
                    discrepancies = DiscrepancyService.detect_discrepancies(gst, erp, tolerances.amount_tolerance)
                    
                    # If total invoice value differs significantly, it is classified as UNMATCHED with discrepancy details
                    amount_diff = abs(gst.total_invoice_value - erp.total_invoice_value)
                    status = MatchStatus.PARTIAL_MATCH if amount_diff <= tolerances.amount_tolerance else MatchStatus.UNMATCHED
                    
                    audit_remarks = AIReviewService.generate_audit_remarks(
                        status, MatchMethod.EXACT_RULE if status == MatchStatus.PARTIAL_MATCH else MatchMethod.NONE, discrepancies
                    )
                    ai_remarks = AIReviewService.generate_ai_remarks(
                        status, MatchMethod.EXACT_RULE if status == MatchStatus.PARTIAL_MATCH else MatchMethod.NONE, gst, erp, discrepancies
                    )

                    matched_results.append(
                        ReconciliationRecord(
                            reconciliation_id=f"rec_det_{gst.record_id}_{erp.record_id}",
                            status=status,
                            match_method=MatchMethod.EXACT_RULE if status == MatchStatus.PARTIAL_MATCH else MatchMethod.NONE,
                            match_confidence=0.85,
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

    @classmethod
    def match(
        cls,
        gst_records: List[CanonicalInvoiceRecord],
        erp_records: List[CanonicalInvoiceRecord],
        tolerances: MatchingTolerances,
        instructions: AIInstructions
    ) -> Tuple[List[ReconciliationRecord], List[CanonicalInvoiceRecord], List[CanonicalInvoiceRecord]]:
        """Executes Pass 3 AI-Assisted Matching."""
        if not instructions.enable_ai_candidate_matching or not settings.GEMINI_API_KEY:
            logger.info("AI matching skipped or API key not present. Executing deterministic candidate matching.")
            return cls._deterministic_candidate_matching(gst_records, erp_records, tolerances, instructions)

        if not gst_records or not erp_records:
            return [], gst_records, erp_records

        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=settings.GEMINI_API_KEY)

            # Prepare candidate payloads
            gst_payload = [
                {
                    "record_id": r.record_id,
                    "gstin": r.gstin_supplier,
                    "supplier_name": r.supplier_name,
                    "inv_no_raw": r.invoice_number_raw,
                    "inv_no_norm": r.invoice_number_normalized,
                    "date": r.invoice_date,
                    "total": float(r.total_invoice_value),
                    "taxable": float(r.taxable_value),
                    "cgst": float(r.cgst_amount),
                    "sgst": float(r.sgst_amount),
                    "igst": float(r.igst_amount),
                }
                for r in gst_records
            ]

            erp_payload = [
                {
                    "record_id": r.record_id,
                    "gstin": r.gstin_supplier,
                    "supplier_name": r.supplier_name,
                    "inv_no_raw": r.invoice_number_raw,
                    "inv_no_norm": r.invoice_number_normalized,
                    "date": r.invoice_date,
                    "total": float(r.total_invoice_value),
                    "taxable": float(r.taxable_value),
                    "cgst": float(r.cgst_amount),
                    "sgst": float(r.sgst_amount),
                    "igst": float(r.igst_amount),
                }
                for r in erp_records
            ]

            custom_instructions = instructions.instructions_text or "Match corresponding invoices based on supplier, invoice number patterns, and amounts."

            prompt = f"""
You are an expert tax audit AI assistant reconciling unmatched GST Portal invoices with ERP invoice records.

User Instructions:
{custom_instructions}

Unmatched GST Invoices:
{json.dumps(gst_payload, indent=2)}

Unmatched ERP Invoices:
{json.dumps(erp_payload, indent=2)}

Evaluate whether any pairs represent the same underlying business invoice transaction (e.g. slight invoice number variations, date drift, or tax head swaps).
Confidence score must be between 0.0 and 1.0.

CRITICAL ANTI-HALLUCINATION REQUIREMENT:
- You MUST only use existing record_id values provided in the lists above.
- Never invent records or IDs.

Return JSON in this format:
{{
  "matches": [
    {{
      "gst_record_id": "<exact record_id from GST list>",
      "erp_record_id": "<exact record_id from ERP list>",
      "confidence": 0.88,
      "reasoning": "Detailed explanation of match rationale"
    }}
  ]
}}
"""

            system_instruction = (
                "You are an expert tax audit AI assistant reconciling unmatched GST Portal invoices with ERP invoice records. "
                "Evaluate whether any pairs represent the same underlying business invoice transaction. Return only a valid "
                "JSON object matching the requested schema and follow strict anti-hallucination guidelines."
            )

            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    response_mime_type="application/json",
                    temperature=0.1
                )
            )

            if not response or not response.text:
                raise GeminiServiceError("Empty response received from Gemini API during candidate matching.")

            result_data = json.loads(response.text)
            matches_list = result_data.get("matches", [])

            gst_map = {r.record_id: r for r in gst_records}
            erp_map = {r.record_id: r for r in erp_records}

            matched_results: List[ReconciliationRecord] = []
            matched_gst_ids: Set[str] = set()
            matched_erp_ids: Set[str] = set()

            for item in matches_list:
                gid = item.get("gst_record_id")
                eid = item.get("erp_record_id")
                conf = float(item.get("confidence", 0.0))
                reason = str(item.get("reasoning", ""))

                # Anti-hallucination validation
                if gid in gst_map and eid in erp_map and gid not in matched_gst_ids and eid not in matched_erp_ids:
                    if conf >= instructions.ai_confidence_cutoff:
                        gst = gst_map[gid]
                        erp = erp_map[eid]
                        discrepancies = DiscrepancyService.detect_discrepancies(gst, erp, tolerances.amount_tolerance)
                        
                        amount_diff = abs(gst.total_invoice_value - erp.total_invoice_value)
                        status = MatchStatus.PARTIAL_MATCH if amount_diff <= tolerances.amount_tolerance else MatchStatus.UNMATCHED

                        audit_remarks = AIReviewService.generate_audit_remarks(
                            status, MatchMethod.AI_CONTEXTUAL, discrepancies
                        )
                        ai_remarks = f"AI Match (Confidence: {conf:.0%}): {reason}"

                        matched_results.append(
                            ReconciliationRecord(
                                reconciliation_id=f"rec_ai_{gid}_{eid}",
                                status=status,
                                match_method=MatchMethod.AI_CONTEXTUAL,
                                match_confidence=conf,
                                gst_record=gst,
                                erp_record=erp,
                                discrepancies=discrepancies,
                                ai_remarks=ai_remarks,
                                audit_remarks=audit_remarks
                            )
                        )
                        matched_gst_ids.add(gid)
                        matched_erp_ids.add(eid)

            remaining_gst = [r for r in gst_records if r.record_id not in matched_gst_ids]
            remaining_erp = [r for r in erp_records if r.record_id not in matched_erp_ids]

            # Run deterministic check on remaining
            if remaining_gst and remaining_erp:
                det_matches, rem_gst2, rem_erp2 = cls._deterministic_candidate_matching(
                    remaining_gst, remaining_erp, tolerances, instructions
                )
                matched_results.extend(det_matches)
                return matched_results, rem_gst2, rem_erp2

            return matched_results, remaining_gst, remaining_erp

        except Exception as e:
            logger.warning(f"AI candidate matching failed: {e}. Falling back to deterministic matching.")
            return cls._deterministic_candidate_matching(gst_records, erp_records, tolerances, instructions)
