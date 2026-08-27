"""Column mapping data models for InvoSync."""

from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class CanonicalField(str, Enum):
    """Standard target fields required for invoice reconciliation."""
    GSTIN_SUPPLIER = "gstin_supplier"
    GSTIN_RECIPIENT = "gstin_recipient"
    SUPPLIER_NAME = "supplier_name"
    INVOICE_NUMBER = "invoice_number"
    INVOICE_DATE = "invoice_date"
    INVOICE_TYPE = "invoice_type"
    TAXABLE_VALUE = "taxable_value"
    CGST_AMOUNT = "cgst_amount"
    SGST_AMOUNT = "sgst_amount"
    IGST_AMOUNT = "igst_amount"
    CESS_AMOUNT = "cess_amount"
    TOTAL_INVOICE_VALUE = "total_invoice_value"
    POS_STATE_CODE = "pos_state_code"


# Essential fields that are required for reconciliation
ESSENTIAL_CANONICAL_FIELDS: List[CanonicalField] = [
    CanonicalField.GSTIN_SUPPLIER,
    CanonicalField.INVOICE_NUMBER,
    CanonicalField.INVOICE_DATE,
    CanonicalField.TOTAL_INVOICE_VALUE,
]


class FieldMappingDetail(BaseModel):
    """Mapping detail for a single source column."""
    source_column: str = Field(description="Column header in source file")
    target_field: Optional[CanonicalField] = Field(default=None, description="Mapped canonical field")
    confidence_score: float = Field(default=1.0, ge=0.0, le=1.0, description="Confidence score (0.0 to 1.0)")
    sample_values: List[str] = Field(default_factory=list, description="Sample values from source file")
    mapping_source: str = Field(default="AI", description="Source of mapping: 'AI', 'HEURISTIC', or 'USER'")


class FileSchemaMapping(BaseModel):
    """Full schema mapping for an uploaded file."""
    source_type: str = Field(description="GST or ERP")
    file_name: str = Field(description="Original file name")
    total_rows: int = Field(description="Total rows detected")
    columns: List[str] = Field(description="List of detected source headers")
    mappings: List[FieldMappingDetail] = Field(description="Column-to-field mapping list")
    is_confirmed: bool = Field(default=False, description="Whether user reviewed and confirmed")


class MappingSuggestionRequest(BaseModel):
    """Request payload to request AI/heuristic mapping suggestions."""
    session_id: Optional[str] = Field(default=None, description="Optional upload session identifier")
    force_heuristic: bool = Field(default=False, description="Whether to bypass AI and force heuristic mapping")


class MappingSuggestionResponse(BaseModel):
    """Response payload containing proposed column mappings for GST and ERP files."""
    success: bool = Field(default=True, description="Whether suggestions were generated successfully")
    message: str = Field(default="Mapping suggestions generated successfully", description="Status message")
    gst_schema: Optional[FileSchemaMapping] = Field(default=None, description="Suggested GST column mappings")
    erp_schema: Optional[FileSchemaMapping] = Field(default=None, description="Suggested ERP column mappings")


class SchemaMappingConfirmationRequest(BaseModel):
    """Request payload when user confirms or overrides column mappings."""
    session_id: Optional[str] = Field(default=None, description="Upload session identifier")
    gst_mappings: Dict[str, Optional[CanonicalField]] = Field(
        description="Map of source column -> canonical field for GST file"
    )
    erp_mappings: Dict[str, Optional[CanonicalField]] = Field(
        description="Map of source column -> canonical field for ERP file"
    )


class SchemaMappingConfirmationResponse(BaseModel):
    """Response payload returned upon confirming column mappings."""
    success: bool = Field(default=True, description="Whether confirmation was accepted")
    is_valid: bool = Field(description="True if all essential canonical fields are mapped")
    message: str = Field(description="Validation status or error explanation")
    mapped_fields_gst: List[CanonicalField] = Field(default_factory=list, description="Mapped canonical fields for GST")
    mapped_fields_erp: List[CanonicalField] = Field(default_factory=list, description="Mapped canonical fields for ERP")
    missing_essential_fields_gst: List[CanonicalField] = Field(
        default_factory=list,
        description="Essential fields missing in GST mapping"
    )
    missing_essential_fields_erp: List[CanonicalField] = Field(
        default_factory=list,
        description="Essential fields missing in ERP mapping"
    )
