import React, { useState } from 'react';
import { Download, FileSpreadsheet, FileText, CheckCircle2, RefreshCw } from 'lucide-react';
import { exportReport, getReportDownloadUrl } from '../services/api';

export default function ReportExport({ sessionId, totalRecords }) {
  const [isExporting, setIsExporting] = useState(false);
  const [exportSuccess, setExportSuccess] = useState(null);
  const [statusFilter, setStatusFilter] = useState('ALL');

  const handleExport = async (format) => {
    setIsExporting(true);
    setExportSuccess(null);

    const filters = statusFilter === 'ALL' ? null : { status_filter: [statusFilter] };

    try {
      const result = await exportReport(sessionId, format, filters);
      if (result.success) {
        // Trigger browser file download
        const downloadUrl = getReportDownloadUrl(sessionId, format);
        const a = document.createElement('a');
        a.href = downloadUrl;
        a.download = result.file_name || `InvoSync_Reconciliation_Report.${format}`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);

        setExportSuccess(`${format.toUpperCase()} report downloaded successfully (${result.total_records_exported} records).`);
      }
    } catch (err) {
      alert(`Export failed: ${err.message}`);
    } finally {
      setIsExporting(false);
    }
  };

  return (
    <div className="card" style={{
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      flexWrap: 'wrap',
      gap: '1.25rem',
      background: 'linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.95) 100%)',
    }}>
      <div>
        <h3 style={{ fontSize: '1.1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <FileSpreadsheet size={20} color="#10b981" /> Export Audit & Reconciliation Reports
        </h3>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginTop: '0.25rem' }}>
          Download 3-Tab Excel Workbook (Executive Summary, Details, Discrepancies Log) or flat CSV.
        </p>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
        {/* Status Filter Selector */}
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          style={{ width: 'auto', fontSize: '0.85rem', padding: '0.5rem 0.85rem' }}
        >
          <option value="ALL">Export All Statuses</option>
          <option value="EXACT_MATCH">Exact Matches Only</option>
          <option value="PARTIAL_MATCH">Partial Matches Only</option>
          <option value="UNMATCHED">Unmatched Discrepancies Only</option>
        </select>

        {/* Excel Button */}
        <button
          onClick={() => handleExport('xlsx')}
          disabled={isExporting}
          className="btn btn-primary"
          style={{ background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)' }}
        >
          {isExporting ? <RefreshCw size={16} className="animate-spin" /> : <FileSpreadsheet size={16} />}
          Download Multi-Tab Excel (.xlsx)
        </button>

        {/* CSV Button */}
        <button
          onClick={() => handleExport('csv')}
          disabled={isExporting}
          className="btn btn-secondary"
        >
          <FileText size={16} /> Download CSV (.csv)
        </button>
      </div>

      {exportSuccess && (
        <div style={{
          width: '100%',
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem',
          color: '#34d399',
          fontSize: '0.85rem',
          paddingTop: '0.5rem',
          borderTop: '1px solid var(--border-subtle)',
        }}>
          <CheckCircle2 size={16} />
          <span>{exportSuccess}</span>
        </div>
      )}
    </div>
  );
}
