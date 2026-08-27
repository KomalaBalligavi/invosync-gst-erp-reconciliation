"""Canonical invoice schemas for InvoSync.

Defines the standardized representations of GST Portal and ERP invoice records
after ingestion and normalization.
"""

from decimal import Decimal
from enum import Enum
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class SourceType(str, Enum):
    """Source file type indicator."""
    GST = "GST"
    ERP = "ERP"


class InvoiceType(str, Enum):
    """Standardized invoice classification."""
    REGULAR = "REGULAR"
    CREDIT_NOTE = "CREDIT_NOTE"
    DEBIT_NOTE = "DEBIT_NOTE"


class RawInvoiceRecord(BaseModel):
    """Immutable representation of original raw source row."""
    row_index: int
    source_type: SourceType
    raw_data: Dict[str, Any]


class CanonicalInvoiceRecord(BaseModel):
    """Standardized, normalized invoice record used across all matching tiers."""
    record_id: str = Field(description="Unique internal UUID for this record")
    row_index: int = Field(description="Original row index in source file")
    source_type: SourceType = Field(description="GST Portal or ERP source")
    
    # Identifiers
    gstin_supplier: str = Field(description="15-character uppercase GSTIN of the supplier")
    gstin_recipient: Optional[str] = Field(default=None, description="GSTIN of the recipient if present")
    supplier_name: Optional[str] = Field(default=None, description="Supplier business name")
    invoice_number_raw: str = Field(description="Original unedited invoice number string")
    invoice_number_normalized: str = Field(description="Normalized alphanumeric comparison key")
    
    # Date & Type
    invoice_date: str = Field(description="Standardized date string in ISO-8601 YYYY-MM-DD format")
    invoice_type: InvoiceType = Field(default=InvoiceType.REGULAR, description="Document type")
    
    # Financial Values (Fixed decimal precision)
    taxable_value: Decimal = Field(default=Decimal("0.00"), description="Total taxable amount")
    cgst_amount: Decimal = Field(default=Decimal("0.00"), description="Central GST amount")
    sgst_amount: Decimal = Field(default=Decimal("0.00"), description="State GST amount")
    igst_amount: Decimal = Field(default=Decimal("0.00"), description="Integrated GST amount")
    cess_amount: Decimal = Field(default=Decimal("0.00"), description="Cess amount if applicable")
    total_invoice_value: Decimal = Field(description="Total gross invoice value inclusive of tax")
    
    # Additional Context
    pos_state_code: Optional[str] = Field(default=None, description="2-digit Place of Supply state code")
    raw_reference: Dict[str, Any] = Field(default_factory=dict, description="Preserved raw source fields for immutability")
