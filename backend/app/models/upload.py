"""File upload and inspection schemas for InvoSync."""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from .canonical import SourceType


class FileFormat(str, Enum):
    """Supported tabular file formats."""
    CSV = "csv"
    XLSX = "xlsx"
    XLS = "xls"


class FilePreviewInfo(BaseModel):
    """Metadata and preview rows for an uploaded invoice file."""
    file_id: str = Field(description="Unique identifier for uploaded file session")
    file_name: str = Field(description="Original uploaded file name")
    file_format: FileFormat = Field(description="Detected format (CSV, XLSX, XLS)")
    file_size_bytes: int = Field(description="File size in bytes")
    source_type: SourceType = Field(description="GST Portal or ERP source")
    total_rows: int = Field(description="Total data rows detected (excluding header)")
    columns: List[str] = Field(description="List of detected source column headers")
    preview_rows: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="First 5 sample rows for UI display and preview"
    )


class FileUploadResponse(BaseModel):
    """API response payload after uploading GST and/or ERP files."""
    success: bool = Field(default=True, description="Indicates if upload and parsing succeeded")
    message: str = Field(description="Status message or error details")
    gst_file: Optional[FilePreviewInfo] = Field(default=None, description="GST Portal file preview info")
    erp_file: Optional[FilePreviewInfo] = Field(default=None, description="ERP invoices file preview info")
