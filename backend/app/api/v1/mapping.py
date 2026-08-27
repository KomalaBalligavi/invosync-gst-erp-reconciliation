"""Column mapping API router for InvoSync (Gemini-First)."""

import logging
from fastapi import APIRouter, HTTPException, status
from app.models.canonical import SourceType
from app.models.mapping import (
    CanonicalField,
    ESSENTIAL_CANONICAL_FIELDS,
    MappingSuggestionRequest,
    MappingSuggestionResponse,
    SchemaMappingConfirmationRequest,
    SchemaMappingConfirmationResponse,
)
from app.services.exceptions import GeminiServiceError
from app.services.mapping_service import MappingService
from app.services.normalization_service import NormalizationService
from app.services.session_store import session_store

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/mapping", tags=["Schema & Column Mapping"])


@router.post(
    "/suggest",
    response_model=MappingSuggestionResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Gemini AI column mapping suggestions",
    description="Uses Google Gemini API to analyze column headers and sample data, proposing canonical mappings with zero heuristic fallback."
)
async def suggest_mappings(
    request: MappingSuggestionRequest = MappingSuggestionRequest()
) -> MappingSuggestionResponse:
    """Returns Gemini AI proposed column mappings for GST and ERP datasets."""
    session = session_store.get(request.session_id) if request.session_id else None

    gst_schema = None
    erp_schema = None

    try:
        if session and session.gst_raw_records:
            gst_cols = list(session.gst_raw_records[0].raw_data.keys())
            gst_samples = [r.raw_data for r in session.gst_raw_records[:5]]
            gst_schema = MappingService.generate_ai_mappings(
                columns=gst_cols,
                sample_rows=gst_samples,
                source_type=SourceType.GST,
                file_name="gst_portal_export.csv",
                total_rows=len(session.gst_raw_records)
            )
            session.gst_schema = gst_schema

        if session and session.erp_raw_records:
            erp_cols = list(session.erp_raw_records[0].raw_data.keys())
            erp_samples = [r.raw_data for r in session.erp_raw_records[:5]]
            erp_schema = MappingService.generate_ai_mappings(
                columns=erp_cols,
                sample_rows=erp_samples,
                source_type=SourceType.ERP,
                file_name="erp_invoices_export.csv",
                total_rows=len(session.erp_raw_records)
            )
            session.erp_schema = erp_schema

        # If no active session with files, generate for standard schemas via Gemini
        if not gst_schema and not erp_schema:
            default_gst_cols = ["GSTIN of Supplier", "Invoice number", "Invoice Date", "Invoice Value", "Taxable Value", "Central Tax", "State/UT Tax", "Integrated Tax"]
            default_erp_cols = ["Vendor_GSTIN", "Bill_No", "Posting_Date", "Total_Amount", "Net_Taxable_Amt", "CGST_Amt", "SGST_Amt", "IGST_Amt"]
            gst_schema = MappingService.generate_ai_mappings(default_gst_cols, [], SourceType.GST, "gst_sample.csv", 0)
            erp_schema = MappingService.generate_ai_mappings(default_erp_cols, [], SourceType.ERP, "erp_sample.csv", 0)

        return MappingSuggestionResponse(
            success=True,
            message="Gemini AI proposed mappings generated successfully.",
            gst_schema=gst_schema,
            erp_schema=erp_schema
        )

    except GeminiServiceError as ge:
        logger.error(f"GeminiServiceError in /mapping/suggest: {ge.message}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=ge.message
        )
    except Exception as e:
        logger.error(f"Unexpected error in /mapping/suggest: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Mapping suggestion failed: {str(e)}"
        )


@router.post(
    "/confirm",
    response_model=SchemaMappingConfirmationResponse,
    status_code=status.HTTP_200_OK,
    summary="Confirm or override column mappings",
    description="Validates user-confirmed column mappings to ensure all mandatory canonical invoice fields are present and normalizes records."
)
async def confirm_mappings(
    payload: SchemaMappingConfirmationRequest
) -> SchemaMappingConfirmationResponse:
    """Validates and confirms user-approved column-to-field mappings."""
    mapped_gst = [f for f in payload.gst_mappings.values() if f is not None]
    mapped_erp = [f for f in payload.erp_mappings.values() if f is not None]

    missing_gst = [f for f in ESSENTIAL_CANONICAL_FIELDS if f not in mapped_gst]
    missing_erp = [f for f in ESSENTIAL_CANONICAL_FIELDS if f not in mapped_erp]

    is_valid = len(missing_gst) == 0 and len(missing_erp) == 0

    if not is_valid:
        return SchemaMappingConfirmationResponse(
            success=False,
            is_valid=False,
            message="Essential canonical fields are missing from mapping. Required: GSTIN, Invoice Number, Date, Total Value.",
            mapped_fields_gst=mapped_gst,
            mapped_fields_erp=mapped_erp,
            missing_essential_fields_gst=missing_gst,
            missing_essential_fields_erp=missing_erp
        )

    # If session exists, store confirmed mappings and normalize records
    if payload.session_id:
        session = session_store.get(payload.session_id)
        if session:
            session.gst_confirmed_mapping = payload.gst_mappings
            session.erp_confirmed_mapping = payload.erp_mappings

            # Transform raw records into canonical normalized records (Deterministic utility)
            session.gst_canonical_records = [
                NormalizationService.transform_record(raw, payload.gst_mappings)
                for raw in session.gst_raw_records
            ]
            session.erp_canonical_records = [
                NormalizationService.transform_record(raw, payload.erp_mappings)
                for raw in session.erp_raw_records
            ]

    return SchemaMappingConfirmationResponse(
        success=True,
        is_valid=True,
        message="Column mappings validated, confirmed, and records normalized successfully.",
        mapped_fields_gst=mapped_gst,
        mapped_fields_erp=mapped_erp,
        missing_essential_fields_gst=[],
        missing_essential_fields_erp=[]
    )
