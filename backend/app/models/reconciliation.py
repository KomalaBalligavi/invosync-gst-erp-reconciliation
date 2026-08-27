"""Reconciliation result models and report schemas."""

from decimal import Decimal
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from .canonical import CanonicalInvoiceRecord
from .config import ReconciliationConfig
from .mapping import CanonicalField


class MatchStatus(str, Enum):
    """Standardized three-tier match classification."""
    EXACT_MATCH = "EXACT_MATCH"
    PARTIAL_MATCH = "PARTIAL_MATCH"
    UNMATCHED = "UNMATCHED"


class MatchMethod(str, Enum):
    """Pathway that established the match decision."""
    EXACT_RULE = "EXACT_RULE"
    FUZZY_RULE = "FUZZY_RULE"
    AI_CONTEXTUAL = "AI_CONTEXTUAL"
    NONE = "NONE"


class FieldDiscrepancy(BaseModel):
    """Detailed discrepancy on a specific invoice attribute."""
    field_name: str = Field(description="Name of the attribute that mismatches")
    gst_value: Any = Field(description="Value from GST Portal record")
    erp_value: Any = Field(description="Value from ERP invoice record")
    variance_amount: Optional[Decimal] = Field(default=None, description="Numerical difference if numeric")
    discrepancy_note: str = Field(description="Concise description of the discrepancy")


class ReconciliationRecord(BaseModel):
    """Reconciled pairing or isolated unmatched record."""
    reconciliation_id: str = Field(description="Unique ID for this reconciled record pair")
    status: MatchStatus = Field(description="EXACT_MATCH, PARTIAL_MATCH, or UNMATCHED")
    match_method: MatchMethod = Field(description="Method that produced the match")
    match_confidence: float = Field(default=1.0, ge=0.0, le=1.0, description="Match confidence score")
    
    # Associated records
    gst_record: Optional[CanonicalInvoiceRecord] = Field(default=None, description="GST Portal invoice")
    erp_record: Optional[CanonicalInvoiceRecord] = Field(default=None, description="ERP system invoice")
    
    # Discrepancy details
    discrepancies: List[FieldDiscrepancy] = Field(default_factory=list, description="Field-level discrepancies")
    
    # Remarks
    ai_remarks: Optional[str] = Field(default=None, description="Grounded natural-language AI explanation")
    audit_remarks: str = Field(description="Structured audit log tag and timestamped reason")


class ReconciliationSummary(BaseModel):
    """High-level summary metrics of the reconciliation run."""
    total_gst_records: int = 0
    total_erp_records: int = 0
    total_reconciled_pairs: int = 0
    
    exact_matches_count: int = 0
    partial_matches_count: int = 0
    unmatched_gst_count: int = 0
    unmatched_erp_count: int = 0
    
    total_gst_value: Decimal = Decimal("0.00")
    total_erp_value: Decimal = Decimal("0.00")
    matched_value: Decimal = Decimal("0.00")
    discrepancy_value: Decimal = Decimal("0.00")
    
    exact_match_percentage: float = 0.0
    partial_match_percentage: float = 0.0
    unmatched_percentage: float = 0.0


class ReconciliationRequest(BaseModel):
    """Request payload to initiate or configure reconciliation execution."""
    session_id: Optional[str] = Field(default=None, description="Upload session identifier")
    config: ReconciliationConfig = Field(default_factory=ReconciliationConfig, description="Reconciliation parameters & AI instructions")
    gst_mappings: Optional[Dict[str, Optional[CanonicalField]]] = Field(
        default=None,
        description="Confirmed GST column-to-canonical mapping"
    )
    erp_mappings: Optional[Dict[str, Optional[CanonicalField]]] = Field(
        default=None,
        description="Confirmed ERP column-to-canonical mapping"
    )


class ReconciliationResponse(BaseModel):
    """API response payload returning reconciliation results."""
    success: bool = Field(default=True, description="Whether reconciliation finished successfully")
    message: str = Field(default="Reconciliation executed successfully", description="Status message")
    summary: ReconciliationSummary
    records: List[ReconciliationRecord]
