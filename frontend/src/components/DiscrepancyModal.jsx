import React, { useEffect } from 'react';
import { X, Sparkles, ShieldCheck, AlertTriangle, CheckCircle2, FileQuestion } from 'lucide-react';

export default function DiscrepancyModal({ record, onClose }) {
  if (!record) return null;

  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [onClose]);

  const gst = record.gst_record;
  const erp = record.erp_record;

  const getStatusBadge = (status) => {
    if (status === 'EXACT_MATCH') return <span className="badge badge-exact">Exact Match</span>;
    if (status === 'PARTIAL_MATCH') return <span className="badge badge-partial">Partial Match</span>;
    return <span className="badge badge-unmatched">Unmatched / Discrepancy</span>;
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        {/* Modal Header */}
        <div style={{
          padding: '1.25rem 1.5rem',
          borderBottom: '1px solid var(--border-subtle)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          background: 'var(--bg-card-muted)',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <h3 style={{ fontSize: '1.15rem' }}>Invoice Reconciliation Inspection</h3>
            {getStatusBadge(record.status)}
            <span className="badge badge-heuristic">Pathway: {record.match_method}</span>
          </div>

          <button
            onClick={onClose}
            style={{
              background: 'transparent',
              border: 'none',
              color: 'var(--text-secondary)',
              cursor: 'pointer',
              padding: '0.25rem',
              display: 'flex',
            }}
          >
            <X size={20} />
          </button>
        </div>

        {/* Modal Body */}
        <div style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {/* Side-by-Side Metadata Cards */}
          <div style={{
            display: 'grid',
            gridTemplateColumns: '1fr 1fr',
            gap: '1rem',
          }}>
            {/* GST Record Details */}
            <div style={{
              background: 'var(--bg-input)',
              border: '1px solid var(--border-subtle)',
              borderRadius: 'var(--radius-md)',
              padding: '1rem',
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem' }}>
                <span style={{ fontSize: '0.8rem', fontWeight: '700', color: 'var(--brand-primary)' }}>GST PORTAL RECORD</span>
                {gst ? <CheckCircle2 size={14} color="var(--status-exact-text)" /> : <FileQuestion size={14} color="var(--status-unmatched-text)" />}
              </div>
              {gst ? (
                <div style={{ fontSize: '0.85rem', display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
                  <div><strong>Invoice #:</strong> <span className="mono">{gst.invoice_number_raw}</span></div>
                  <div><strong>GSTIN:</strong> <span className="mono">{gst.gstin_supplier}</span></div>
                  <div><strong>Supplier:</strong> {gst.supplier_name || '-'}</div>
                  <div><strong>Date:</strong> <span className="mono">{gst.invoice_date}</span></div>
                  <div><strong>Taxable Value:</strong> <span className="mono">₹{parseFloat(gst.taxable_value).toLocaleString('en-IN', { minimumFractionDigits: 2 })}</span></div>
                  <div><strong>Total Invoice Value:</strong> <strong className="mono" style={{ color: 'var(--brand-primary)' }}>₹{parseFloat(gst.total_invoice_value).toLocaleString('en-IN', { minimumFractionDigits: 2 })}</strong></div>
                </div>
              ) : (
                <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', fontStyle: 'italic' }}>
                  Not found in GST Portal export data.
                </p>
              )}
            </div>

            {/* ERP Record Details */}
            <div style={{
              background: 'var(--bg-input)',
              border: '1px solid var(--border-subtle)',
              borderRadius: 'var(--radius-md)',
              padding: '1rem',
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem' }}>
                <span style={{ fontSize: '0.8rem', fontWeight: '700', color: 'var(--brand-secondary)' }}>ERP AP REGISTER</span>
                {erp ? <CheckCircle2 size={14} color="var(--status-exact-text)" /> : <FileQuestion size={14} color="var(--status-unmatched-text)" />}
              </div>
              {erp ? (
                <div style={{ fontSize: '0.85rem', display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
                  <div><strong>Bill #:</strong> <span className="mono">{erp.invoice_number_raw}</span></div>
                  <div><strong>Vendor GSTIN:</strong> <span className="mono">{erp.gstin_supplier}</span></div>
                  <div><strong>Vendor Name:</strong> {erp.supplier_name || '-'}</div>
                  <div><strong>Posting Date:</strong> <span className="mono">{erp.invoice_date}</span></div>
                  <div><strong>Taxable Value:</strong> <span className="mono">₹{parseFloat(erp.taxable_value).toLocaleString('en-IN', { minimumFractionDigits: 2 })}</span></div>
                  <div><strong>Total Amount:</strong> <strong className="mono" style={{ color: 'var(--brand-secondary)' }}>₹{parseFloat(erp.total_invoice_value).toLocaleString('en-IN', { minimumFractionDigits: 2 })}</strong></div>
                </div>
              ) : (
                <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', fontStyle: 'italic' }}>
                  Not found in ERP invoices register.
                </p>
              )}
            </div>
          </div>

          {/* AI Remarks Box */}
          <div style={{
            background: 'rgba(124, 82, 51, 0.04)',
            border: '1px solid rgba(124, 82, 51, 0.12)',
            borderRadius: 'var(--radius-md)',
            padding: '1rem 1.25rem',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.5rem',
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--brand-primary)', fontWeight: '600', fontSize: '0.875rem' }}>
              <Sparkles size={16} /> AI Evidence-Based Remarks
            </div>
            <p style={{ fontSize: '0.875rem', color: 'var(--text-primary)', lineHeight: '1.6' }}>
              {record.ai_remarks || 'No specific discrepancy remarks generated.'}
            </p>
          </div>

          {/* Structured Audit Trail Box */}
          <div style={{
            background: 'var(--bg-input)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '0.85rem 1.25rem',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.35rem',
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-secondary)', fontWeight: '600', fontSize: '0.8rem' }}>
              <ShieldCheck size={15} color="var(--status-exact-text)" /> Structured Audit Trail Log
            </div>
            <code className="mono" style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
              {record.audit_remarks}
            </code>
          </div>

          {/* Field-Level Discrepancy Drilldown Table */}
          <div>
            <h4 style={{ fontSize: '0.95rem', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <AlertTriangle size={16} color="#f59e0b" /> Field-Level Discrepancies ({record.discrepancies.length})
            </h4>

            {record.discrepancies.length > 0 ? (
              <div className="table-wrapper">
                <table>
                  <thead>
                    <tr>
                      <th>Field</th>
                      <th>GST Portal Value</th>
                      <th>ERP Value</th>
                      <th>Variance (₹)</th>
                      <th>Discrepancy Description</th>
                    </tr>
                  </thead>
                  <tbody>
                    {record.discrepancies.map((d, idx) => (
                      <tr key={idx}>
                        <td><strong className="mono">{d.field_name}</strong></td>
                        <td className="mono" style={{ color: 'var(--brand-primary)' }}>{String(d.gst_value || '-')}</td>
                        <td className="mono" style={{ color: 'var(--brand-secondary)' }}>{String(d.erp_value || '-')}</td>
                        <td className="mono" style={{ fontWeight: '600', color: d.variance_amount ? 'var(--status-unmatched-text)' : 'var(--text-muted)' }}>
                          {d.variance_amount ? `₹${parseFloat(d.variance_amount).toLocaleString('en-IN', { minimumFractionDigits: 2 })}` : '-'}
                        </td>
                        <td style={{ fontSize: '0.825rem' }}>{d.discrepancy_note}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', fontStyle: 'italic' }}>
                Zero field-level discrepancies detected. Exact match verified with 100% precision.
              </p>
            )}
          </div>
        </div>

        {/* Modal Footer */}
        <div style={{
          padding: '1rem 1.5rem',
          borderTop: '1px solid var(--border-subtle)',
          display: 'flex',
          justifyContent: 'flex-end',
          background: 'var(--bg-card-muted)',
        }}>
          <button onClick={onClose} className="btn btn-secondary">
            Close Inspection
          </button>
        </div>
      </div>
    </div>
  );
}
