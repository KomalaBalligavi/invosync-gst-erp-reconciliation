"""Report export schemas for InvoSync."""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field
from .reconciliation import MatchStatus


class ReportFormat(str, Enum):
    """Supported export formats for reconciliation reports."""
    XLSX = "xlsx"
    CSV = "csv"


class ReportExportFilter(BaseModel):
    """Filter criteria applied to generated report records."""
    status_filter: Optional[List[MatchStatus]] = Field(
        default=None,
        description="Filter records by match status (e.g. ['PARTIAL_MATCH', 'UNMATCHED'])"
    )
    supplier_gstin: Optional[str] = Field(
        default=None,
        description="Filter records by supplier GSTIN"
    )
    search_term: Optional[str] = Field(
        default=None,
        description="General search query on invoice number or supplier name"
    )


class ReportExportRequest(BaseModel):
    """Request payload to export reconciliation reports."""
    session_id: Optional[str] = Field(default=None, description="Reconciliation session ID")
    format: ReportFormat = Field(default=ReportFormat.XLSX, description="Export file format ('xlsx' or 'csv')")
    include_summary_sheet: bool = Field(default=True, description="Include summary KPI sheet in Excel")
    include_discrepancies_sheet: bool = Field(default=True, description="Include dedicated discrepancy tab in Excel")
    filters: Optional[ReportExportFilter] = Field(default=None, description="Optional filters to apply before exporting")


class ReportExportResponse(BaseModel):
    """Metadata response if report is generated asynchronously or as a download descriptor."""
    success: bool = Field(default=True, description="Whether report export was prepared")
    file_name: str = Field(description="Generated report filename")
    download_url: Optional[str] = Field(default=None, description="URL endpoint or static path to download generated report")
    format: ReportFormat = Field(description="Export format")
    total_records_exported: int = Field(description="Count of records included in export")
    message: str = Field(default="Report generated successfully", description="Status message")
