"""In-memory session store for InvoSync (No database required).

Stores uploaded file data, raw records, confirmed mappings, and reconciliation results
keyed by a unique session UUID.
"""

from typing import Any, Dict, List, Optional
from app.models.canonical import CanonicalInvoiceRecord, RawInvoiceRecord
from app.models.mapping import CanonicalField, FileSchemaMapping
from app.models.reconciliation import ReconciliationResponse


class InvoSyncSession:
    """Represents the in-memory state of an active reconciliation session."""

    def __init__(self, session_id: str):
        self.session_id: str = session_id
        
        # Raw Data (Immutable)
        self.gst_raw_records: List[RawInvoiceRecord] = []
        self.erp_raw_records: List[RawInvoiceRecord] = []
        
        # Detected Schemas
        self.gst_schema: Optional[FileSchemaMapping] = None
        self.erp_schema: Optional[FileSchemaMapping] = None
        
        # Confirmed Mappings
        self.gst_confirmed_mapping: Dict[str, Optional[CanonicalField]] = {}
        self.erp_confirmed_mapping: Dict[str, Optional[CanonicalField]] = {}
        
        # Normalized Records
        self.gst_canonical_records: List[CanonicalInvoiceRecord] = []
        self.erp_canonical_records: List[CanonicalInvoiceRecord] = []
        
        # Reconciliation Output
        self.reconciliation_result: Optional[ReconciliationResponse] = None
        self.generated_reports: Dict[str, bytes] = {}  # format -> file bytes


class SessionStore:
    """Singleton in-memory store for active sessions."""

    def __init__(self):
        self._sessions: Dict[str, InvoSyncSession] = {}

    def get_or_create(self, session_id: str) -> InvoSyncSession:
        if session_id not in self._sessions:
            self._sessions[session_id] = InvoSyncSession(session_id)
        return self._sessions[session_id]

    def get(self, session_id: str) -> Optional[InvoSyncSession]:
        return self._sessions.get(session_id)

    def delete(self, session_id: str) -> bool:
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False

    def clear(self):
        self._sessions.clear()


# Global Singleton Session Store
session_store = SessionStore()
