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


from fastapi.responses import FileResponse
import os

@router.get(
    "/sample-files/{filename}",
    summary="Download sample invoice reconciliation dataset files",
    description="Download sample dataset files (erp_invoices.csv, erp-invoices.xlsx, gst_portal_sample.csv, gst_portal_sample.xlsx)"
)
async def download_sample_file(filename: str):
    """Serves the generated sample dataset files to be downloaded from the frontend."""
    current_dir = os.path.abspath(os.path.dirname(__file__))
    sample_data_dir = None
    for _ in range(5):
        candidate = os.path.join(current_dir, "sample_data")
        if os.path.isdir(candidate):
            sample_data_dir = candidate
            break
        current_dir = os.path.dirname(current_dir)
        
    if not sample_data_dir:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Sample data directory not found."
        )
        
    file_path = os.path.join(sample_data_dir, filename)
    if not os.path.exists(file_path):
        try:
            from sample_data.generate_samples import generate_datasets
            generate_datasets()
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Could not regenerate sample datasets: {str(e)}"
            )
            
    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Requested sample file '{filename}' does not exist."
        )
        
    media_type = "text/csv" if filename.endswith(".csv") else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type=media_type
    )

