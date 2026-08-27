"""Reconciliation execution API router for InvoSync (Gemini-First)."""

import logging
from decimal import Decimal
from fastapi import APIRouter, HTTPException, status
from app.models.reconciliation import (
    ReconciliationRequest,
    ReconciliationResponse,
    ReconciliationSummary,
)
from app.services.exceptions import GeminiServiceError
from app.services.matching_engine.orchestrator import MatchingOrchestrator
from app.services.normalization_service import NormalizationService
from app.services.session_store import session_store

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/reconcile", tags=["Reconciliation Execution"])


@router.post(
    "",
    response_model=ReconciliationResponse,
    status_code=status.HTTP_200_OK,
    summary="Execute Gemini AI GST-ERP invoice reconciliation",
    description="Runs Gemini-agentic reconciliation based on user-configured guidelines and AI instructions with zero heuristic fallback."
)
async def execute_reconciliation(
    payload: ReconciliationRequest
) -> ReconciliationResponse:
    """Executes Gemini-agentic matching and returns three-tier match results and discrepancy analysis."""
    session = session_store.get(payload.session_id) if payload.session_id else None

    gst_records = []
    erp_records = []

    if session:
        # If mappings provided in request or already confirmed in session
        if payload.gst_mappings and session.gst_raw_records:
            gst_records = [
                NormalizationService.transform_record(raw, payload.gst_mappings)
                for raw in session.gst_raw_records
            ]
        else:
            gst_records = session.gst_canonical_records

        if payload.erp_mappings and session.erp_raw_records:
            erp_records = [
                NormalizationService.transform_record(raw, payload.erp_mappings)
                for raw in session.erp_raw_records
            ]
        else:
            erp_records = session.erp_canonical_records

    # If records are available in session, run Gemini MatchingOrchestrator
    if gst_records or erp_records:
        try:
            reconciliation_response = MatchingOrchestrator.reconcile(
                gst_records=gst_records,
                erp_records=erp_records,
                config=payload.config
            )
            if session:
                session.reconciliation_result = reconciliation_response
            return reconciliation_response
        except GeminiServiceError as ge:
            logger.error(f"GeminiServiceError in /reconcile: {ge.message}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=ge.message
            )
        except Exception as e:
            logger.error(f"Unexpected error in /reconcile: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Reconciliation execution failed: {str(e)}"
            )

    # Empty response if no records loaded in session
    return ReconciliationResponse(
        success=True,
        message="No session records found. Ready to reconcile once files are uploaded.",
        summary=ReconciliationSummary(),
        records=[]
    )
