"""Gemini-First AI-Agentic Reconciliation Orchestrator for InvoSync.

Google Gemini API is the REQUIRED primary intelligence layer for evaluating,
pairing, and classifying GST and ERP invoice records.
Zero heuristic or deterministic fallback is permitted.
"""

import json
import logging
from decimal import Decimal
from typing import Dict, List, Optional, Set
from app.config import settings
from app.models.canonical import CanonicalInvoiceRecord
from app.models.config import ReconciliationConfig
from app.models.reconciliation import (
    MatchMethod,
    MatchStatus,
    ReconciliationRecord,
    ReconciliationResponse,
    ReconciliationSummary,
)
from app.services.ai_review_service import AIReviewService
from app.services.discrepancy_service import DiscrepancyService
from app.services.exceptions import GeminiServiceError

logger = logging.getLogger(__name__)


class MatchingOrchestrator:
    """Orchestrates Gemini-First AI-agentic invoice reconciliation."""

    @classmethod
    def reconcile(
        cls,
        gst_records: List[CanonicalInvoiceRecord],
        erp_records: List[CanonicalInvoiceRecord],
        config: Optional[ReconciliationConfig] = None
    ) -> ReconciliationResponse:
        """Executes Gemini-agentic reconciliation over GST and ERP invoice sets.
        
        Requires GEMINI_API_KEY. Stops and raises GeminiServiceError if unavailable or on error.
        """
        if not settings.GEMINI_API_KEY:
            logger.error("Gemini API key is not configured for reconciliation.")
            raise GeminiServiceError(
                "Google Gemini API is required for InvoSync AI-agentic reconciliation. Please configure a valid GEMINI_API_KEY in your environment."
            )

        if not gst_records and not erp_records:
            return ReconciliationResponse(
                success=True,
                summary=ReconciliationSummary(
                    total_gst_records=0,
                    total_erp_records=0,
                    total_reconciled_pairs=0,
                    exact_matches_count=0,
                    partial_matches_count=0,
                    unmatched_gst_count=0,
                    unmatched_erp_count=0,
                    total_gst_value=Decimal("0.00"),
                    total_erp_value=Decimal("0.00"),
                    matched_value=Decimal("0.00"),
                    discrepancy_value=Decimal("0.00"),
                    exact_match_percentage=0.0,
                    partial_match_percentage=0.0,
                    unmatched_percentage=0.0
                ),
                records=[]
            )

        tolerances = config.tolerances if config else None
        ai_instructions = config.ai_instructions if config else None

        logger.info(
            f"Starting Gemini AI reconciliation: {len(gst_records)} GST records, {len(erp_records)} ERP records."
        )

        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=settings.GEMINI_API_KEY)

            # Build sanitized record maps for Gemini prompt
            gst_map: Dict[str, CanonicalInvoiceRecord] = {r.record_id: r for r in gst_records}
            erp_map: Dict[str, CanonicalInvoiceRecord] = {r.record_id: r for r in erp_records}

            # Serialize records for Gemini context (sanitized)
            gst_payload = [
                {
                    "record_id": r.record_id,
                    "gstin_supplier": r.gstin_supplier,
                    "invoice_number": r.invoice_number_raw,
                    "invoice_date": r.invoice_date,
                    "taxable_value": str(r.taxable_value),
                    "cgst": str(r.cgst_amount),
                    "sgst": str(r.sgst_amount),
                    "igst": str(r.igst_amount),
                    "cess": str(r.cess_amount),
                    "total_value": str(r.total_invoice_value),
                }
                for r in gst_records
            ]

            erp_payload = [
                {
                    "record_id": r.record_id,
                    "gstin_supplier": r.gstin_supplier,
                    "invoice_number": r.invoice_number_raw,
                    "invoice_date": r.invoice_date,
                    "taxable_value": str(r.taxable_value),
                    "cgst": str(r.cgst_amount),
                    "sgst": str(r.sgst_amount),
                    "igst": str(r.igst_amount),
                    "cess": str(r.cess_amount),
                    "total_value": str(r.total_invoice_value),
                }
                for r in erp_records
            ]

            tolerance_context = {
                "amount_tolerance": str(tolerances.amount_tolerance) if tolerances else "1.00",
                "date_tolerance_days": tolerances.date_tolerance_days if tolerances else 3,
                "fuzzy_similarity_threshold": tolerances.fuzzy_similarity_threshold if tolerances else 85.0,
                "enable_tax_head_swap_partial": tolerances.enable_tax_head_swap_partial if tolerances else True,
            }

            custom_instructions = ai_instructions.instructions_text if ai_instructions else ""

            prompt = f"""
You are an expert Indian GST & ERP Invoice Reconciliation Agent.
Analyze the following two sets of invoice records: GST Portal records and ERP AP Register records.
Reconcile and pair corresponding records, or isolate unmatched records, according to these classification rules:

1. EXACT_MATCH: Complete agreement on supplier GSTIN, raw invoice number, date, tax breakdown, and total invoice value.
2. PARTIAL_MATCH: Identifiable invoice pair meeting tolerance guidelines:
   - Date variance within {tolerance_context['date_tolerance_days']} days.
   - Total amount variance within ₹{tolerance_context['amount_tolerance']}.
   - Minor invoice number alphanumeric differences (e.g. delimiters / leading zeros).
   - Tax head swap (IGST charged in GST vs CGST+SGST in ERP) when total values match.
3. UNMATCHED: Records with no corresponding match in the other set, or with significant irreconcilable discrepancies.

Tolerance Guidelines:
{json.dumps(tolerance_context, indent=2)}

User Custom AI Instructions:
{custom_instructions or "Perform rigorous contextual reconciliation."}

GST Records:
{json.dumps(gst_payload, indent=2)}

ERP Records:
{json.dumps(erp_payload, indent=2)}

Return ONLY a valid JSON object matching this schema:
{{
  "decisions": [
    {{
      "status": "EXACT_MATCH" | "PARTIAL_MATCH" | "UNMATCHED",
      "gst_record_id": "string record_id or null",
      "erp_record_id": "string record_id or null",
      "confidence": 0.95,
      "reasoning": "Clear explanation of match decision or discrepancy cause"
    }}
  ]
}}
"""

            system_instruction = (
                "You are an expert Indian GST & ERP Invoice Reconciliation Agent. Your task is to analyze GST Portal records "
                "and ERP AP Register records to pair matching records or isolate unmatched records. Return only a valid "
                "JSON object matching the requested schema."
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
                raise GeminiServiceError("Empty response received from Gemini API during reconciliation.")

            result_json = json.loads(response.text)
            decisions_list = result_json.get("decisions", [])

            reconciliation_records: List[ReconciliationRecord] = []
            used_gst_ids: Set[str] = set()
            used_erp_ids: Set[str] = set()

            for idx, item in enumerate(decisions_list, start=1):
                raw_status = item.get("status", "UNMATCHED")
                gst_id = item.get("gst_record_id")
                erp_id = item.get("erp_record_id")
                confidence = float(item.get("confidence", 0.9))
                reasoning = item.get("reasoning", "")

                # Anti-Hallucination Validation: Check ID validity
                gst_record = gst_map.get(gst_id) if gst_id else None
                erp_record = erp_map.get(erp_id) if erp_id else None

                if not gst_record and not erp_record:
                    continue

                if gst_record:
                    used_gst_ids.add(gst_record.record_id)
                if erp_record:
                    used_erp_ids.add(erp_record.record_id)

                try:
                    match_status = MatchStatus(raw_status)
                except ValueError:
                    match_status = MatchStatus.UNMATCHED

                # Determine match method
                if match_status == MatchStatus.EXACT_MATCH:
                    method = MatchMethod.EXACT_RULE
                elif match_status == MatchStatus.PARTIAL_MATCH:
                    method = MatchMethod.AI_CONTEXTUAL
                else:
                    method = MatchMethod.NONE

                # Deterministic discrepancy calculation for pairs
                discrepancies = []
                if gst_record and erp_record:
                    discrepancies = DiscrepancyService.detect_discrepancies(gst_record, erp_record)

                audit_remarks = AIReviewService.generate_audit_remarks(
                    match_status, method, discrepancies
                )

                rec_id = f"rec_{idx}_{gst_record.record_id if gst_record else 'none'}_{erp_record.record_id if erp_record else 'none'}"

                reconciliation_records.append(
                    ReconciliationRecord(
                        reconciliation_id=rec_id,
                        status=match_status,
                        match_method=method,
                        match_confidence=confidence,
                        gst_record=gst_record,
                        erp_record=erp_record,
                        discrepancies=discrepancies,
                        ai_remarks=reasoning,
                        audit_remarks=audit_remarks
                    )
                )

            # Check for any unhandled isolated records
            for gst in gst_records:
                if gst.record_id not in used_gst_ids:
                    reconciliation_records.append(
                        ReconciliationRecord(
                            reconciliation_id=f"rec_unmatched_gst_{gst.record_id}",
                            status=MatchStatus.UNMATCHED,
                            match_method=MatchMethod.NONE,
                            match_confidence=1.0,
                            gst_record=gst,
                            erp_record=None,
                            discrepancies=[],
                            ai_remarks="Invoice present in GST Portal but absent in ERP AP register.",
                            audit_remarks=AIReviewService.generate_audit_remarks(MatchStatus.UNMATCHED, MatchMethod.NONE, [])
                        )
                    )

            for erp in erp_records:
                if erp.record_id not in used_erp_ids:
                    reconciliation_records.append(
                        ReconciliationRecord(
                            reconciliation_id=f"rec_unmatched_erp_{erp.record_id}",
                            status=MatchStatus.UNMATCHED,
                            match_method=MatchMethod.NONE,
                            match_confidence=1.0,
                            gst_record=None,
                            erp_record=erp,
                            discrepancies=[],
                            ai_remarks="Invoice booked in ERP AP register but absent in GST Portal.",
                            audit_remarks=AIReviewService.generate_audit_remarks(MatchStatus.UNMATCHED, MatchMethod.NONE, [])
                        )
                    )

            # Deterministic Summary Calculations
            exact_count = sum(1 for r in reconciliation_records if r.status == MatchStatus.EXACT_MATCH)
            partial_count = sum(1 for r in reconciliation_records if r.status == MatchStatus.PARTIAL_MATCH)
            unmatched_gst = sum(1 for r in reconciliation_records if r.status == MatchStatus.UNMATCHED and r.gst_record and not r.erp_record)
            unmatched_erp = sum(1 for r in reconciliation_records if r.status == MatchStatus.UNMATCHED and r.erp_record and not r.gst_record)
            unmatched_mismatch = sum(1 for r in reconciliation_records if r.status == MatchStatus.UNMATCHED and r.gst_record and r.erp_record)

            total_pairs = len(reconciliation_records)
            total_gst_val = sum((r.total_invoice_value for r in gst_records), Decimal("0.00"))
            total_erp_val = sum((r.total_invoice_value for r in erp_records), Decimal("0.00"))

            matched_val = Decimal("0.00")
            for r in reconciliation_records:
                if r.status in (MatchStatus.EXACT_MATCH, MatchStatus.PARTIAL_MATCH):
                    if r.gst_record:
                        matched_val += r.gst_record.total_invoice_value
                    elif r.erp_record:
                        matched_val += r.erp_record.total_invoice_value

            discrepancy_val = abs(total_gst_val - total_erp_val)

            exact_pct = round((exact_count / total_pairs * 100), 1) if total_pairs > 0 else 0.0
            partial_pct = round((partial_count / total_pairs * 100), 1) if total_pairs > 0 else 0.0
            unmatched_pct = round(((unmatched_gst + unmatched_erp + unmatched_mismatch) / total_pairs * 100), 1) if total_pairs > 0 else 0.0

            summary = ReconciliationSummary(
                total_gst_records=len(gst_records),
                total_erp_records=len(erp_records),
                total_reconciled_pairs=total_pairs,
                exact_matches_count=exact_count,
                partial_matches_count=partial_count,
                unmatched_gst_count=unmatched_gst + unmatched_mismatch,
                unmatched_erp_count=unmatched_erp,
                total_gst_value=total_gst_val,
                total_erp_value=total_erp_val,
                matched_value=matched_val,
                discrepancy_value=discrepancy_val,
                exact_match_percentage=exact_pct,
                partial_match_percentage=partial_pct,
                unmatched_percentage=unmatched_pct
            )

            logger.info(f"Gemini AI reconciliation completed: {exact_count} exact, {partial_count} partial, {unmatched_gst + unmatched_erp + unmatched_mismatch} unmatched.")

            return ReconciliationResponse(
                success=True,
                summary=summary,
                records=reconciliation_records
            )

        except GeminiServiceError:
            raise
        except Exception as e:
            logger.error(f"Gemini AI reconciliation execution failed: {type(e).__name__}")
            raise GeminiServiceError(f"Gemini AI reconciliation failed: {str(e)}")
