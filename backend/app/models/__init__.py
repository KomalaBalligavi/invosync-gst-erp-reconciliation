"""Data models and schemas for InvoSync."""

from .canonical import (
    CanonicalInvoiceRecord,
    InvoiceType,
    RawInvoiceRecord,
    SourceType,
)
from .config import (
    AIInstructions,
    MatchingTolerances,
    ReconciliationConfig,
)
from .mapping import (
    CanonicalField,
    ESSENTIAL_CANONICAL_FIELDS,
    FieldMappingDetail,
    FileSchemaMapping,
    MappingSuggestionRequest,
    MappingSuggestionResponse,
    SchemaMappingConfirmationRequest,
    SchemaMappingConfirmationResponse,
)
from .reconciliation import (
    FieldDiscrepancy,
    MatchMethod,
    MatchStatus,
    ReconciliationRecord,
    ReconciliationRequest,
    ReconciliationResponse,
    ReconciliationSummary,
)
from .reports import (
    ReportExportFilter,
    ReportExportRequest,
    ReportExportResponse,
    ReportFormat,
)
from .upload import (
    FileFormat,
    FilePreviewInfo,
    FileUploadResponse,
)

__all__ = [
    # Canonical
    "SourceType",
    "InvoiceType",
    "RawInvoiceRecord",
    "CanonicalInvoiceRecord",
    # Upload
    "FileFormat",
    "FilePreviewInfo",
    "FileUploadResponse",
    # Mapping
    "CanonicalField",
    "ESSENTIAL_CANONICAL_FIELDS",
    "FieldMappingDetail",
    "FileSchemaMapping",
    "MappingSuggestionRequest",
    "MappingSuggestionResponse",
    "SchemaMappingConfirmationRequest",
    "SchemaMappingConfirmationResponse",
    # Config
    "MatchingTolerances",
    "AIInstructions",
    "ReconciliationConfig",
    # Reconciliation
    "MatchStatus",
    "MatchMethod",
    "FieldDiscrepancy",
    "ReconciliationRecord",
    "ReconciliationRequest",
    "ReconciliationResponse",
    "ReconciliationSummary",
    # Reports
    "ReportFormat",
    "ReportExportFilter",
    "ReportExportRequest",
    "ReportExportResponse",
]
