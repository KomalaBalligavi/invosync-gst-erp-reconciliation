"""Report export API router for InvoSync."""

from fastapi import APIRouter, HTTPException, Response, status
from fastapi.responses import StreamingResponse
import io
from app.models.reports import (
    ReportExportRequest,
    ReportExportResponse,
    ReportFormat,
)
from app.services.reporting_service import ReportingService
from app.services.session_store import session_store

router = APIRouter(prefix="/reports", tags=["Reporting & Export"])


@router.post(
    "/export",
    response_model=ReportExportResponse,
    status_code=status.HTTP_200_OK,
    summary="Export reconciliation report (Excel / CSV)",
    description="Generates downloadable reconciliation summary, detail, and discrepancy reports in Excel (.xlsx) or CSV format."
)
async def export_reconciliation_report(
    payload: ReportExportRequest
) -> ReportExportResponse:
    """Exports reconciliation results and field discrepancies according to configured filters and format."""
    session = session_store.get(payload.session_id) if payload.session_id else None

    if not session or not session.reconciliation_result:
        # If no active session result exists, create a default report descriptor
        ext = "xlsx" if payload.format == ReportFormat.XLSX else "csv"
        return ReportExportResponse(
            success=True,
            file_name=f"InvoSync_Reconciliation_Report.{ext}",
            download_url=f"/api/v1/reports/download/{payload.session_id or 'default'}?format={payload.format.value}",
            format=payload.format,
            total_records_exported=0,
            message="Report descriptor created. Upload files and run reconciliation to export live data."
        )

    # Generate real report content
    if payload.format == ReportFormat.XLSX:
        file_bytes = ReportingService.generate_excel_report(
            session.reconciliation_result, filters=payload.filters
        )
        ext = "xlsx"
    else:
        file_bytes = ReportingService.generate_csv_report(
            session.reconciliation_result, filters=payload.filters
        )
        ext = "csv"

    session.generated_reports[payload.format.value] = file_bytes
    filtered_records = ReportingService.filter_records(session.reconciliation_result.records, payload.filters)

    return ReportExportResponse(
        success=True,
        file_name=f"InvoSync_Reconciliation_Report.{ext}",
        download_url=f"/api/v1/reports/download/{payload.session_id}?format={payload.format.value}",
        format=payload.format,
        total_records_exported=len(filtered_records),
        message=f"Reconciliation {payload.format.value.upper()} report generated with {len(filtered_records)} records."
    )


@router.get(
    "/download/{session_id}",
    summary="Download generated Excel / CSV reconciliation report file",
    description="Streams the binary Excel (.xlsx) or CSV file for download."
)
async def download_report(
    session_id: str,
    format: str = "xlsx"
):
    """Downloads the generated report file for a session."""
    session = session_store.get(session_id)
    if not session or format not in session.generated_reports:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Generated report not found for this session. Please call /export first."
        )

    file_bytes = session.generated_reports[format]
    media_type = (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        if format == "xlsx"
        else "text/csv"
    )
    filename = f"InvoSync_Reconciliation_Report.{format}"

    return Response(
        content=file_bytes,
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
