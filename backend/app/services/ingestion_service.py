"""Tabular file ingestion service for InvoSync.

Handles reading and parsing of Excel (.xlsx, .xls) and CSV (.csv) files while preserving
raw source data immutability.
"""

import io
from typing import Any, Dict, List, Tuple
import pandas as pd
from app.models.canonical import RawInvoiceRecord, SourceType
from app.models.upload import FileFormat, FilePreviewInfo


class IngestionService:
    """Service to ingest tabular GST Portal and ERP invoice files."""

    @staticmethod
    def parse_file(
        file_bytes: bytes,
        file_name: str,
        source_type: SourceType,
        file_id: str
    ) -> Tuple[FilePreviewInfo, List[RawInvoiceRecord]]:
        """Parses an uploaded file buffer into preview metadata and immutable raw records.
        
        Args:
            file_bytes: Raw binary content of the file.
            file_name: Name of the uploaded file.
            source_type: SourceType.GST or SourceType.ERP.
            file_id: Unique identifier for this file.
            
        Returns:
            Tuple of (FilePreviewInfo, List[RawInvoiceRecord]).
        """
        ext = file_name.split(".")[-1].lower() if "." in file_name else "csv"
        
        if ext == "xlsx":
            fmt = FileFormat.XLSX
            df = pd.read_excel(io.BytesIO(file_bytes), engine="openpyxl")
        elif ext == "xls":
            fmt = FileFormat.XLS
            df = pd.read_excel(io.BytesIO(file_bytes))
        else:
            fmt = FileFormat.CSV
            # Handle possible encoding differences (UTF-8, UTF-8-sig, Latin-1)
            try:
                df = pd.read_csv(io.BytesIO(file_bytes), encoding="utf-8")
            except UnicodeDecodeError:
                try:
                    df = pd.read_csv(io.BytesIO(file_bytes), encoding="utf-8-sig")
                except UnicodeDecodeError:
                    df = pd.read_csv(io.BytesIO(file_bytes), encoding="latin1")

        # Clean empty columns & empty rows
        df = df.dropna(how="all", axis=0).dropna(how="all", axis=1)
        
        # Standardize column headers (strip whitespace from header strings)
        df.columns = [str(c).strip() for c in df.columns]
        
        # Replace NaN with empty string or None for JSON serialization
        df = df.where(pd.notnull(df), None)
        
        columns = [str(col) for col in df.columns.tolist()]
        total_rows = len(df)
        
        # Create immutable RawInvoiceRecord items
        raw_records: List[RawInvoiceRecord] = []
        for idx, row in df.iterrows():
            row_dict: Dict[str, Any] = {}
            for col in columns:
                val = row[col]
                # Convert pandas timestamp/float to clean serializable types
                if hasattr(val, "isoformat"):
                    row_dict[col] = val.isoformat()
                elif isinstance(val, float) and pd.isna(val):
                    row_dict[col] = None
                else:
                    row_dict[col] = val
            raw_records.append(
                RawInvoiceRecord(
                    row_index=int(idx) + 1,
                    source_type=source_type,
                    raw_data=row_dict
                )
            )

        # Generate sample preview rows (up to first 5 rows)
        preview_rows = [record.raw_data for record in raw_records[:5]]

        preview_info = FilePreviewInfo(
            file_id=file_id,
            file_name=file_name,
            file_format=fmt,
            file_size_bytes=len(file_bytes),
            source_type=source_type,
            total_rows=total_rows,
            columns=columns,
            preview_rows=preview_rows
        )

        return preview_info, raw_records
