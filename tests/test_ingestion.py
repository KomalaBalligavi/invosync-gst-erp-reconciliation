"""Unit tests for IngestionService."""

import io
import pandas as pd
import pytest
from app.models.canonical import SourceType
from app.models.upload import FileFormat
from app.services.ingestion_service import IngestionService


def test_ingest_csv_utf8():
    """Test parsing a valid UTF-8 CSV buffer."""
    csv_data = "GSTIN of Supplier,Invoice number,Total\n27AABCU9603R1ZM,INV001,118000.00\n29AADCB2212P1ZT,INV002,295000.00"
    preview, records = IngestionService.parse_file(
        file_bytes=csv_data.encode("utf-8"),
        file_name="test.csv",
        source_type=SourceType.GST,
        file_id="test_id"
    )
    assert preview.file_format == FileFormat.CSV
    assert preview.total_rows == 2
    assert len(preview.columns) == 3
    assert preview.columns == ["GSTIN of Supplier", "Invoice number", "Total"]
    assert len(records) == 2
    assert records[0].raw_data["Invoice number"] == "INV001"
    assert records[1].raw_data["GSTIN of Supplier"] == "29AADCB2212P1ZT"


def test_ingest_excel_xlsx():
    """Test parsing an Excel (.xlsx) file buffer."""
    df = pd.DataFrame({
        "Vendor_GSTIN": ["27AABCU9603R1ZM", "29AADCB2212P1ZT"],
        "Bill_No": ["B01", "B02"],
        "Amount": [1000, 2000]
    })
    buf = io.BytesIO()
    df.to_excel(buf, index=False)
    
    preview, records = IngestionService.parse_file(
        file_bytes=buf.getvalue(),
        file_name="test.xlsx",
        source_type=SourceType.ERP,
        file_id="erp_test"
    )
    assert preview.file_format == FileFormat.XLSX
    assert preview.total_rows == 2
    assert len(records) == 2
    assert records[0].raw_data["Bill_No"] == "B01"


def test_ingest_empty_rows_cleaned():
    """Test that empty trailing rows/columns are cleaned properly."""
    csv_data = "Col1,Col2\nA,1\nB,2\n,\n,"
    preview, records = IngestionService.parse_file(
        file_bytes=csv_data.encode("utf-8"),
        file_name="trailing.csv",
        source_type=SourceType.GST,
        file_id="t1"
    )
    assert preview.total_rows == 2
    assert len(records) == 2
