"""Reporting and export service for InvoSync.

Generates multi-tab Excel (.xlsx) workbooks and CSV reconciliation reports.
"""

import io
from datetime import datetime, timezone
from typing import List, Optional
import pandas as pd
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from app.models.reconciliation import (
    MatchStatus,
    ReconciliationRecord,
    ReconciliationResponse,
    ReconciliationSummary,
)
from app.models.reports import ReportExportFilter, ReportFormat


class ReportingService:
    """Service to produce Excel and CSV reconciliation reports."""

    @classmethod
    def filter_records(
        cls,
        records: List[ReconciliationRecord],
        filters: Optional[ReportExportFilter]
    ) -> List[ReconciliationRecord]:
        """Applies status, GSTIN, and search keyword filters to records."""
        if not filters:
            return records

        filtered = records

        if filters.status_filter:
            filtered = [r for r in filtered if r.status in filters.status_filter]

        if filters.supplier_gstin:
            target_gstin = filters.supplier_gstin.upper()
            filtered = [
                r for r in filtered
                if (r.gst_record and r.gst_record.gstin_supplier.upper() == target_gstin)
                or (r.erp_record and r.erp_record.gstin_supplier.upper() == target_gstin)
            ]

        if filters.search_term:
            term = filters.search_term.lower()
            filtered = [
                r for r in filtered
                if (r.gst_record and (term in r.gst_record.invoice_number_raw.lower() or (r.gst_record.supplier_name and term in r.gst_record.supplier_name.lower())))
                or (r.erp_record and (term in r.erp_record.invoice_number_raw.lower() or (r.erp_record.supplier_name and term in r.erp_record.supplier_name.lower())))
            ]

        return filtered

    @classmethod
    def generate_excel_report(
        cls,
        reconciliation_data: ReconciliationResponse,
        filters: Optional[ReportExportFilter] = None
    ) -> bytes:
        """Generates a professional 3-tab Excel reconciliation workbook."""
        summary = reconciliation_data.summary
        records = cls.filter_records(reconciliation_data.records, filters)

        wb = openpyxl.Workbook()
        # Remove default sheet
        default_sheet = wb.active
        if default_sheet is not None:
            wb.remove(default_sheet)

        # Style definitions
        header_fill_navy = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
        header_fill_teal = PatternFill(start_color="008080", end_color="008080", fill_type="solid")
        header_font_white = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        title_font = Font(name="Calibri", size=14, bold=True, color="1F4E79")
        bold_font = Font(name="Calibri", size=10, bold=True)
        regular_font = Font(name="Calibri", size=10)
        
        status_exact_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")  # Light green
        status_partial_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")  # Light yellow
        status_unmatched_fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")  # Light red

        thin_border = Border(
            left=Side(style="thin", color="D9D9D9"),
            right=Side(style="thin", color="D9D9D9"),
            top=Side(style="thin", color="D9D9D9"),
            bottom=Side(style="thin", color="D9D9D9"),
        )

        # ==========================================
        # TAB 1: Summary & Executive KPIs
        # ==========================================
        ws_summary = wb.create_sheet(title="Executive Summary")
        ws_summary.views.sheetView[0].showGridLines = True

        ws_summary.cell(row=1, column=1, value="InvoSync — GST & ERP Reconciliation Executive Summary").font = title_font
        ws_summary.cell(row=2, column=1, value=f"Generated on: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}").font = regular_font

        # KPI Table Header
        ws_summary.cell(row=4, column=1, value="Reconciliation Metric").font = header_font_white
        ws_summary.cell(row=4, column=1).fill = header_fill_navy
        ws_summary.cell(row=4, column=2, value="Value / Count").font = header_font_white
        ws_summary.cell(row=4, column=2).fill = header_fill_navy
        ws_summary.cell(row=4, column=3, value="Percentage / Financial (₹)").font = header_font_white
        ws_summary.cell(row=4, column=3).fill = header_fill_navy

        summary_rows = [
            ("Total GST Portal Invoices Processed", summary.total_gst_records, f"₹{summary.total_gst_value:,.2f}"),
            ("Total ERP Invoices Processed", summary.total_erp_records, f"₹{summary.total_erp_value:,.2f}"),
            ("Exact Matches (100% precision)", summary.exact_matches_count, f"{summary.exact_match_percentage}%"),
            ("Partial Matches (Tolerances / Discrepancies)", summary.partial_matches_count, f"{summary.partial_match_percentage}%"),
            ("Unmatched Records (Missing in ERP)", summary.unmatched_gst_count, f"₹{summary.discrepancy_value:,.2f}"),
            ("Unmatched Records (Missing in GST)", summary.unmatched_erp_count, "-"),
            ("Total Matched Financial Value", "-", f"₹{summary.matched_value:,.2f}"),
            ("Total Discrepancy / Unreconciled Value", "-", f"₹{summary.discrepancy_value:,.2f}"),
        ]

        for i, (metric, count_val, pct_val) in enumerate(summary_rows, start=5):
            c1 = ws_summary.cell(row=i, column=1, value=metric)
            c2 = ws_summary.cell(row=i, column=2, value=count_val)
            c3 = ws_summary.cell(row=i, column=3, value=pct_val)
            for cell in [c1, c2, c3]:
                cell.font = regular_font
                cell.border = thin_border

        # ==========================================
        # TAB 2: Reconciliation Details
        # ==========================================
        ws_details = wb.create_sheet(title="Reconciliation Details")
        ws_details.views.sheetView[0].showGridLines = True

        detail_headers = [
            "Match Status", "Match Method", "Confidence",
            "GSTIN", "Supplier Name",
            "GST Inv No", "ERP Bill No",
            "GST Date", "ERP Date",
            "GST Total (₹)", "ERP Total (₹)", "Variance (₹)",
            "Discrepancies", "AI Remarks", "Audit Remarks"
        ]

        for col_idx, h in enumerate(detail_headers, 1):
            cell = ws_details.cell(row=1, column=col_idx, value=h)
            cell.font = header_font_white
            cell.fill = header_fill_navy
            cell.alignment = Alignment(horizontal="center", vertical="center")

        for row_idx, rec in enumerate(records, 2):
            gst = rec.gst_record
            erp = rec.erp_record

            gstin = (gst.gstin_supplier if gst else (erp.gstin_supplier if erp else ""))
            supp_name = (gst.supplier_name if gst and gst.supplier_name else (erp.supplier_name if erp and erp.supplier_name else ""))
            gst_inv = gst.invoice_number_raw if gst else "-"
            erp_inv = erp.invoice_number_raw if erp else "-"
            gst_date = gst.invoice_date if gst else "-"
            erp_date = erp.invoice_date if erp else "-"
            gst_tot = float(gst.total_invoice_value) if gst else 0.0
            erp_tot = float(erp.total_invoice_value) if erp else 0.0
            var_tot = abs(gst_tot - erp_tot) if gst and erp else (gst_tot or erp_tot)
            disc_count = len(rec.discrepancies)

            row_cells = [
                ws_details.cell(row=row_idx, column=1, value=rec.status.value),
                ws_details.cell(row=row_idx, column=2, value=rec.match_method.value),
                ws_details.cell(row=row_idx, column=3, value=f"{rec.match_confidence:.0%}"),
                ws_details.cell(row=row_idx, column=4, value=gstin),
                ws_details.cell(row=row_idx, column=5, value=supp_name),
                ws_details.cell(row=row_idx, column=6, value=gst_inv),
                ws_details.cell(row=row_idx, column=7, value=erp_inv),
                ws_details.cell(row=row_idx, column=8, value=gst_date),
                ws_details.cell(row=row_idx, column=9, value=erp_date),
                ws_details.cell(row=row_idx, column=10, value=gst_tot),
                ws_details.cell(row=row_idx, column=11, value=erp_tot),
                ws_details.cell(row=row_idx, column=12, value=var_tot),
                ws_details.cell(row=row_idx, column=13, value=disc_count),
                ws_details.cell(row=row_idx, column=14, value=rec.ai_remarks or ""),
                ws_details.cell(row=row_idx, column=15, value=rec.audit_remarks or ""),
            ]

            status_cell = row_cells[0]
            if rec.status == MatchStatus.EXACT_MATCH:
                status_cell.fill = status_exact_fill
            elif rec.status == MatchStatus.PARTIAL_MATCH:
                status_cell.fill = status_partial_fill
            else:
                status_cell.fill = status_unmatched_fill

            for cell in row_cells:
                cell.font = regular_font
                cell.border = thin_border

        # ==========================================
        # TAB 3: Field Discrepancies Log
        # ==========================================
        ws_disc = wb.create_sheet(title="Discrepancies Log")
        ws_disc.views.sheetView[0].showGridLines = True

        disc_headers = [
            "Reconciliation ID", "Status", "GST Invoice #", "ERP Bill #",
            "Field Name", "GST Value", "ERP Value", "Variance Amount (₹)", "Discrepancy Description"
        ]

        for col_idx, h in enumerate(disc_headers, 1):
            cell = ws_disc.cell(row=1, column=col_idx, value=h)
            cell.font = header_font_white
            cell.fill = header_fill_teal
            cell.alignment = Alignment(horizontal="center", vertical="center")

        d_row_idx = 2
        for rec in records:
            if rec.discrepancies:
                for disc in rec.discrepancies:
                    d_cells = [
                        ws_disc.cell(row=d_row_idx, column=1, value=rec.reconciliation_id),
                        ws_disc.cell(row=d_row_idx, column=2, value=rec.status.value),
                        ws_disc.cell(row=d_row_idx, column=3, value=rec.gst_record.invoice_number_raw if rec.gst_record else "-"),
                        ws_disc.cell(row=d_row_idx, column=4, value=rec.erp_record.invoice_number_raw if rec.erp_record else "-"),
                        ws_disc.cell(row=d_row_idx, column=5, value=disc.field_name),
                        ws_disc.cell(row=d_row_idx, column=6, value=str(disc.gst_value or "-")),
                        ws_disc.cell(row=d_row_idx, column=7, value=str(disc.erp_value or "-")),
                        ws_disc.cell(row=d_row_idx, column=8, value=float(disc.variance_amount) if disc.variance_amount else 0.0),
                        ws_disc.cell(row=d_row_idx, column=9, value=disc.discrepancy_note),
                    ]
                    for c in d_cells:
                        c.font = regular_font
                        c.border = thin_border
                    d_row_idx += 1

        # Auto-adjust column widths across all sheets
        for sheet in wb.worksheets:
            for col in sheet.columns:
                max_len = 0
                col_letter = get_column_letter(col[0].column)
                for cell in col:
                    val_str = str(cell.value or "")
                    if len(val_str) > max_len and len(val_str) < 60:
                        max_len = len(val_str)
                sheet.column_dimensions[col_letter].width = max(max_len + 3, 12)

        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()

    @classmethod
    def generate_csv_report(
        cls,
        reconciliation_data: ReconciliationResponse,
        filters: Optional[ReportExportFilter] = None
    ) -> bytes:
        """Generates a flat CSV reconciliation report."""
        records = cls.filter_records(reconciliation_data.records, filters)

        rows = []
        for rec in records:
            gst = rec.gst_record
            erp = rec.erp_record
            rows.append({
                "Status": rec.status.value,
                "Match_Method": rec.match_method.value,
                "Confidence": rec.match_confidence,
                "GSTIN": gst.gstin_supplier if gst else (erp.gstin_supplier if erp else ""),
                "Supplier_Name": gst.supplier_name if gst and gst.supplier_name else (erp.supplier_name if erp and erp.supplier_name else ""),
                "GST_Invoice_No": gst.invoice_number_raw if gst else "",
                "ERP_Bill_No": erp.invoice_number_raw if erp else "",
                "GST_Invoice_Date": gst.invoice_date if gst else "",
                "ERP_Posting_Date": erp.invoice_date if erp else "",
                "GST_Total_Value": float(gst.total_invoice_value) if gst else 0.0,
                "ERP_Total_Value": float(erp.total_invoice_value) if erp else 0.0,
                "Variance": float(abs((gst.total_invoice_value if gst else 0) - (erp.total_invoice_value if erp else 0))),
                "Discrepancies_Count": len(rec.discrepancies),
                "AI_Remarks": rec.ai_remarks or "",
                "Audit_Remarks": rec.audit_remarks or ""
            })

        df = pd.DataFrame(rows)
        buffer = io.StringIO()
        df.to_csv(buffer, index=False)
        return buffer.getvalue().encode("utf-8")
