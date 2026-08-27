"""File upload API router for InvoSync."""

import uuid
from typing import Optional
from fastapi import APIRouter, File, HTTPException, UploadFile, status
from app.models.canonical import SourceType
from app.models.upload import FileUploadResponse
from app.services.ingestion_service import IngestionService
from app.services.session_store import session_store

router = APIRouter(prefix="/upload", tags=["File Ingestion"])


@router.post(
    "",
    response_model=FileUploadResponse,
    status_code=status.HTTP_200_OK,
    summary="Upload GST Portal and ERP invoice files",
    description="Accepts Excel (.xlsx, .xls) and CSV (.csv) files for GST Portal and ERP records."
)
async def upload_files(
    gst_file: Optional[UploadFile] = File(default=None, description="GST Portal export file (.xlsx, .csv)"),
    erp_file: Optional[UploadFile] = File(default=None, description="ERP invoice export file (.xlsx, .csv)"),
    session_id: Optional[str] = None
) -> FileUploadResponse:
    """Ingests uploaded GST and ERP tabular files and returns schema preview metadata."""
    if not gst_file and not erp_file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one file (GST Portal file or ERP file) must be provided."
        )

    active_session_id = session_id or str(uuid.uuid4())
    session = session_store.get_or_create(active_session_id)

    gst_preview = None
    erp_preview = None

    if gst_file:
        content = await gst_file.read()
        if not content:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="GST file is empty.")
        gst_preview, raw_gst_records = IngestionService.parse_file(
            file_bytes=content,
            file_name=gst_file.filename or "gst_portal_export.csv",
            source_type=SourceType.GST,
            file_id=f"{active_session_id}_gst"
        )
        session.gst_raw_records = raw_gst_records

    if erp_file:
        content = await erp_file.read()
        if not content:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="ERP file is empty.")
        erp_preview, raw_erp_records = IngestionService.parse_file(
            file_bytes=content,
            file_name=erp_file.filename or "erp_invoices_export.csv",
            source_type=SourceType.ERP,
            file_id=f"{active_session_id}_erp"
        )
        session.erp_raw_records = raw_erp_records

    return FileUploadResponse(
        success=True,
        message=f"Files uploaded successfully for session {active_session_id}. Ready for column mapping.",
        gst_file=gst_preview,
        erp_file=erp_preview
    )
