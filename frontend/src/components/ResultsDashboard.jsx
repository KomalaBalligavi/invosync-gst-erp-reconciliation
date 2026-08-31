import React, { useState } from 'react';
import {
  CheckCircle2,
  AlertTriangle,
  FileQuestion,
  Search,
  SlidersHorizontal,
  ChevronRight,
  TrendingUp,
  AlertCircle,
  FileSpreadsheet
} from 'lucide-react';
import ReportExport from './ReportExport';
import DiscrepancyModal from './DiscrepancyModal';

export default function ResultsDashboard({ reconciliationData, sessionId }) {
  const [activeTab, setActiveTab] = useState('ALL');
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedRecord, setSelectedRecord] = useState(null);

  if (!reconciliationData) return null;

  const summary = reconciliationData.summary || {};
  const records = reconciliationData.records || [];

  // Filter records by Tab and Search Term
  const filteredRecords = records.filter((rec) => {
    // Status Filter
    if (activeTab === 'EXACT' && rec.status !== 'EXACT_MATCH') return false;
    if (activeTab === 'PARTIAL' && rec.status !== 'PARTIAL_MATCH') return false;
    if (activeTab === 'UNMATCHED' && rec.status !== 'UNMATCHED') return false;

    // Search Term Filter
    if (searchTerm.trim()) {
      const q = searchTerm.toLowerCase();
      const gst = rec.gst_record;
      const erp = rec.erp_record;

      const gstInv = gst ? gst.invoice_number_raw.toLowerCase() : '';
      const erpInv = erp ? erp.invoice_number_raw.toLowerCase() : '';
      const gstin = (gst?.gstin_supplier || erp?.gstin_supplier || '').toLowerCase();
      const supp = (gst?.supplier_name || erp?.supplier_name || '').toLowerCase();

      return gstInv.includes(q) || erpInv.includes(q) || gstin.includes(q) || supp.includes(q);
    }

    return true;
  });

  const getStatusBadge = (status) => {
    if (status === 'EXACT_MATCH') return <span className="badge badge-exact">Exact Match</span>;
    if (status === 'PARTIAL_MATCH') return <span className="badge badge-partial">Partial Match</span>;
    return <span className="badge badge-unmatched">Unmatched</span>;
  };

  const getMethodBadge = (method) => {
    if (method === 'EXACT_RULE') return <span className="badge badge-heuristic">Exact Rule</span>;
    if (method === 'FUZZY_RULE') return <span className="badge badge-heuristic">Fuzzy / Tolerance</span>;
    if (method === 'AI_CONTEXTUAL') return <span className="badge badge-ai">AI Contextual</span>;
    return <span className="badge" style={{ background: 'rgba(100, 116, 139, 0.15)', color: '#94a3b8' }}>None</span>;
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      {/* 1. Executive Summary KPI Metric Cards */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
        gap: '1.25rem',
      }}>
        {/* Exact Matches KPI */}
        <div className="card" style={{
          background: 'var(--status-exact-bg)',
          borderColor: 'var(--status-exact-border)',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <span style={{ fontSize: '0.825rem', color: 'var(--status-exact-text)', fontWeight: '600' }}>
              EXACT MATCHES (A)
            </span>
            <CheckCircle2 size={20} color="var(--status-exact-text)" />
          </div>
          <div style={{ display: 'flex', alignItems: 'baseline', gap: '0.5rem', marginTop: '0.75rem' }}>
            <span style={{ fontSize: '2rem', fontWeight: '700', color: 'var(--text-primary)' }}>
              {summary.exact_matches_count || 0}
            </span>
            <span style={{ fontSize: '0.9rem', color: 'var(--status-exact-text)' }}>
              ({summary.exact_match_percentage || 0}%)
            </span>
          </div>
          <p style={{ fontSize: '0.775rem', color: 'var(--text-muted)', marginTop: '0.35rem' }}>
            100% precision on identifiers & amounts
          </p>
        </div>

        {/* Partial Matches KPI */}
        <div className="card" style={{
          background: 'var(--status-partial-bg)',
          borderColor: 'var(--status-partial-border)',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <span style={{ fontSize: '0.825rem', color: 'var(--status-partial-text)', fontWeight: '600' }}>
              PARTIAL MATCHES (B)
            </span>
            <AlertTriangle size={20} color="var(--status-partial-text)" />
          </div>
          <div style={{ display: 'flex', alignItems: 'baseline', gap: '0.5rem', marginTop: '0.75rem' }}>
            <span style={{ fontSize: '2rem', fontWeight: '700', color: 'var(--text-primary)' }}>
              {summary.partial_matches_count || 0}
            </span>
            <span style={{ fontSize: '0.9rem', color: 'var(--status-partial-text)' }}>
              ({summary.partial_match_percentage || 0}%)
            </span>
          </div>
          <p style={{ fontSize: '0.775rem', color: 'var(--text-muted)', marginTop: '0.35rem' }}>
            Tolerances, fuzzy numbers, or tax swaps
          </p>
        </div>

        {/* Unmatched KPI */}
        <div className="card" style={{
          background: 'var(--status-unmatched-bg)',
          borderColor: 'var(--status-unmatched-border)',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <span style={{ fontSize: '0.825rem', color: 'var(--status-unmatched-text)', fontWeight: '600' }}>
              UNMATCHED / DISCREPANCY (C)
            </span>
            <FileQuestion size={20} color="var(--status-unmatched-text)" />
          </div>
          <div style={{ display: 'flex', alignItems: 'baseline', gap: '0.5rem', marginTop: '0.75rem' }}>
            <span style={{ fontSize: '2rem', fontWeight: '700', color: 'var(--text-primary)' }}>
              {(summary.unmatched_gst_count || 0) + (summary.unmatched_erp_count || 0)}
            </span>
            <span style={{ fontSize: '0.9rem', color: 'var(--status-unmatched-text)' }}>
              ({summary.unmatched_percentage || 0}%)
            </span>
          </div>
          <p style={{ fontSize: '0.775rem', color: 'var(--text-muted)', marginTop: '0.35rem' }}>
            Missing in GST or ERP / Amount Mismatch
          </p>
        </div>

        {/* Financial Value Summary Card */}
        <div className="card" style={{
          background: 'rgba(124, 82, 51, 0.05)',
          borderColor: 'var(--border-subtle)',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <span style={{ fontSize: '0.825rem', color: 'var(--brand-primary)', fontWeight: '600' }}>
              RECONCILED FINANCIAL VALUE
            </span>
            <TrendingUp size={20} color="var(--brand-primary)" />
          </div>
          <div style={{ marginTop: '0.75rem' }}>
            <div style={{ fontSize: '1.25rem', fontWeight: '700', color: 'var(--text-primary)' }}>
              ₹{parseFloat(summary.matched_value || 0).toLocaleString('en-IN', { minimumFractionDigits: 2 })}
            </div>
            <p style={{ fontSize: '0.775rem', color: 'var(--text-muted)', marginTop: '0.35rem' }}>
              Discrepancy: <strong style={{ color: 'var(--status-unmatched-text)' }}>₹{parseFloat(summary.discrepancy_value || 0).toLocaleString('en-IN', { minimumFractionDigits: 2 })}</strong>
            </p>
          </div>
        </div>
      </div>

      {/* 2. Export Bar */}
      <ReportExport sessionId={sessionId} totalRecords={records.length} />

      {/* 3. Toolbar & Status Filter Tabs */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexWrap: 'wrap',
        gap: '1rem',
      }}>
        {/* Status Tabs */}
        <div style={{
          display: 'flex',
          gap: '0.5rem',
          background: 'var(--bg-card-muted)',
          padding: '0.35rem',
          borderRadius: 'var(--radius-md)',
          border: '1px solid var(--border-subtle)',
        }}>
          <button
            onClick={() => setActiveTab('ALL')}
            className={`btn ${activeTab === 'ALL' ? 'btn-primary' : 'btn-outline'}`}
            style={{ fontSize: '0.825rem', padding: '0.4rem 0.85rem' }}
          >
            All Invoices ({records.length})
          </button>
          <button
            onClick={() => setActiveTab('EXACT')}
            className={`btn ${activeTab === 'EXACT' ? 'btn-primary' : 'btn-outline'}`}
            style={{ fontSize: '0.825rem', padding: '0.4rem 0.85rem' }}
          >
            Exact ({summary.exact_matches_count || 0})
          </button>
          <button
            onClick={() => setActiveTab('PARTIAL')}
            className={`btn ${activeTab === 'PARTIAL' ? 'btn-primary' : 'btn-outline'}`}
            style={{ fontSize: '0.825rem', padding: '0.4rem 0.85rem' }}
          >
            Partial ({summary.partial_matches_count || 0})
          </button>
          <button
            onClick={() => setActiveTab('UNMATCHED')}
            className={`btn ${activeTab === 'UNMATCHED' ? 'btn-primary' : 'btn-outline'}`}
            style={{ fontSize: '0.825rem', padding: '0.4rem 0.85rem' }}
          >
            Unmatched ({(summary.unmatched_gst_count || 0) + (summary.unmatched_erp_count || 0)})
          </button>
        </div>

        {/* Search Input */}
        <div style={{ display: 'flex', alignItems: 'center', position: 'relative', width: '320px' }}>
          <Search size={16} color="var(--text-muted)" style={{ position: 'absolute', left: '0.75rem' }} />
          <input
            type="text"
            placeholder="Search GSTIN, Invoice #, Supplier..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            style={{ paddingLeft: '2.25rem', fontSize: '0.85rem' }}
          />
        </div>
      </div>

      {/* 4. Side-by-Side Reconciliation Table */}
      <div className="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>Status</th>
              <th>Pathway</th>
              <th>Supplier GSTIN & Name</th>
              <th>GST Portal (Inv # • Date • Value)</th>
              <th>ERP System (Bill # • Date • Value)</th>
              <th>Variance</th>
              <th>Discrepancies</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {filteredRecords.map((rec) => {
              const gst = rec.gst_record;
              const erp = rec.erp_record;

              const gstin = gst?.gstin_supplier || erp?.gstin_supplier || '-';
              const supp = gst?.supplier_name || erp?.supplier_name || '-';

              const gstTotal = gst ? parseFloat(gst.total_invoice_value) : null;
              const erpTotal = erp ? parseFloat(erp.total_invoice_value) : null;
              const variance = (gstTotal !== null && erpTotal !== null)
                ? Math.abs(gstTotal - erpTotal)
                : (gstTotal || erpTotal || 0);

              const discCount = rec.discrepancies?.length || 0;

              return (
                <tr key={rec.reconciliation_id}>
                  <td>{getStatusBadge(rec.status)}</td>
                  <td>{getMethodBadge(rec.match_method)}</td>
                  <td>
                    <div>
                      <strong className="mono" style={{ fontSize: '0.85rem' }}>{gstin}</strong>
                      <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{supp}</p>
                    </div>
                  </td>
                  <td>
                    {gst ? (
                      <div>
                        <span className="mono" style={{ fontWeight: '600' }}>{gst.invoice_number_raw}</span>
                        <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                          {gst.invoice_date} • <strong style={{ color: 'var(--brand-primary)' }}>₹{gstTotal.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</strong>
                        </p>
                      </div>
                    ) : (
                      <span style={{ color: 'var(--text-muted)', fontStyle: 'italic', fontSize: '0.8rem' }}>Missing in GST</span>
                    )}
                  </td>
                  <td>
                    {erp ? (
                      <div>
                        <span className="mono" style={{ fontWeight: '600' }}>{erp.invoice_number_raw}</span>
                        <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                          {erp.invoice_date} • <strong style={{ color: 'var(--brand-secondary)' }}>₹{erpTotal.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</strong>
                        </p>
                      </div>
                    ) : (
                      <span style={{ color: 'var(--text-muted)', fontStyle: 'italic', fontSize: '0.8rem' }}>Missing in ERP</span>
                    )}
                  </td>
                  <td>
                    <span className="mono" style={{
                      fontWeight: '600',
                      color: variance > 1.0 ? 'var(--status-unmatched-text)' : (variance > 0 ? 'var(--status-partial-text)' : 'var(--status-exact-text)'),
                    }}>
                      ₹{variance.toLocaleString('en-IN', { minimumFractionDigits: 2 })}
                    </span>
                  </td>
                  <td>
                    {discCount > 0 ? (
                      <span className="badge badge-partial" style={{ fontSize: '0.725rem' }}>
                        {discCount} Discrepanc{discCount === 1 ? 'y' : 'ies'}
                      </span>
                    ) : (
                      <span className="badge badge-exact" style={{ fontSize: '0.725rem' }}>
                        0 Variances
                      </span>
                    )}
                  </td>
                  <td>
                    <button
                      onClick={() => setSelectedRecord(rec)}
                      className="btn btn-outline"
                      style={{ fontSize: '0.775rem', padding: '0.35rem 0.65rem' }}
                    >
                      Inspect <ChevronRight size={14} />
                    </button>
                  </td>
                </tr>
              );
            })}

            {filteredRecords.length === 0 && (
              <tr>
                <td colSpan={8} style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>
                  No invoice records match the selected filter criteria.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {/* 5. Discrepancy Inspection Modal */}
      {selectedRecord && (
        <DiscrepancyModal
          record={selectedRecord}
          onClose={() => setSelectedRecord(null)}
        />
      )}
    </div>
  );
}
