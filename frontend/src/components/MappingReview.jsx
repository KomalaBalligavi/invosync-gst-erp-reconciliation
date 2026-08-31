import React, { useState, useEffect } from 'react';
import { SplitSquareVertical, Sparkles, Check, AlertCircle, ArrowRight, ArrowLeft, RefreshCw, CheckCircle2, Cpu } from 'lucide-react';
import { getMappingSuggestions, confirmMappings } from '../services/api';

const CANONICAL_OPTIONS = [
  { value: 'gstin_supplier', label: 'Supplier GSTIN (Mandatory)' },
  { value: 'gstin_recipient', label: 'Recipient GSTIN' },
  { value: 'supplier_name', label: 'Supplier / Vendor Name' },
  { value: 'invoice_number', label: 'Invoice / Bill Number (Mandatory)' },
  { value: 'invoice_date', label: 'Invoice Date (Mandatory)' },
  { value: 'invoice_type', label: 'Document Type (INV / CRN / DBN)' },
  { value: 'taxable_value', label: 'Taxable Base Amount (₹)' },
  { value: 'cgst_amount', label: 'Central Tax / CGST (₹)' },
  { value: 'sgst_amount', label: 'State Tax / SGST (₹)' },
  { value: 'igst_amount', label: 'Integrated Tax / IGST (₹)' },
  { value: 'cess_amount', label: 'Cess Amount (₹)' },
  { value: 'total_invoice_value', label: 'Total Invoice Value (Mandatory) (₹)' },
  { value: 'pos_state_code', label: 'Place of Supply (POS)' },
];

const ESSENTIAL_FIELDS = ['gstin_supplier', 'invoice_number', 'invoice_date', 'total_invoice_value'];

export default function MappingReview({ sessionId, onMappingConfirmed, onBack }) {
  const [gstMappings, setGstMappings] = useState({});
  const [erpMappings, setErpMappings] = useState({});
  const [gstSchema, setGstSchema] = useState(null);
  const [erpSchema, setErpSchema] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isConfirming, setIsConfirming] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchSuggestions();
  }, [sessionId]);

  const fetchSuggestions = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await getMappingSuggestions(sessionId);
      if (data.gst_schema) {
        setGstSchema(data.gst_schema);
        const gMap = {};
        data.gst_schema.mappings.forEach((m) => {
          gMap[m.source_column] = m.target_field;
        });
        setGstMappings(gMap);
      }
      if (data.erp_schema) {
        setErpSchema(data.erp_schema);
        const eMap = {};
        data.erp_schema.mappings.forEach((m) => {
          eMap[m.source_column] = m.target_field;
        });
        setErpMappings(eMap);
      }
    } catch (err) {
      setError(err.message || 'Gemini AI column mapping failed. Please verify GEMINI_API_KEY is configured.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleGstChange = (col, val) => {
    setGstMappings((prev) => ({
      ...prev,
      [col]: val === '' ? null : val,
    }));
  };

  const handleErpChange = (col, val) => {
    setErpMappings((prev) => ({
      ...prev,
      [col]: val === '' ? null : val,
    }));
  };

  const mappedGstValues = Object.values(gstMappings).filter(Boolean);
  const mappedErpValues = Object.values(erpMappings).filter(Boolean);

  const missingGstEssential = ESSENTIAL_FIELDS.filter((f) => !mappedGstValues.includes(f));
  const missingErpEssential = ESSENTIAL_FIELDS.filter((f) => !mappedErpValues.includes(f));

  const isValid = missingGstEssential.length === 0 && missingErpEssential.length === 0;

  const handleConfirm = async () => {
    if (!isValid) {
      setError('Please map all essential fields (Supplier GSTIN, Invoice #, Date, Total Value) for both files.');
      return;
    }

    setIsConfirming(true);
    setError(null);
    try {
      const result = await confirmMappings(sessionId, gstMappings, erpMappings);
      if (result.success && onMappingConfirmed) {
        onMappingConfirmed({ gstMappings, erpMappings });
      } else {
        setError(result.message || 'Validation failed');
      }
    } catch (err) {
      setError(err.message || 'Failed to confirm mappings');
    } finally {
      setIsConfirming(false);
    }
  };

  if (isLoading) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '4rem 2rem' }}>
        <RefreshCw size={36} color="var(--brand-primary)" className="animate-pulse-glow" style={{ animation: 'spin 1.5s linear infinite' }} />
        <h3 style={{ marginTop: '1.25rem' }}>Google Gemini AI Analyzing Headers & Proposing Schema Mappings...</h3>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginTop: '0.5rem' }}>
          Gemini 3.6 Flash is mapping GST Portal and ERP column headers to canonical invoice fields with zero heuristic fallback.
        </p>
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      {/* Header & Re-scan Actions */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexWrap: 'wrap',
        gap: '1rem',
        padding: '1.25rem 1.5rem',
        background: 'var(--bg-card-muted)',
        border: '1px solid var(--border-subtle)',
        borderRadius: 'var(--radius-lg)',
      }}>
        <div>
          <h2 style={{ fontSize: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <SplitSquareVertical size={22} color="var(--brand-primary)" /> Gemini AI Column Mapping Review
          </h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginTop: '0.25rem' }}>
            Google Gemini has inferred field semantics. You can review, modify, or fine-tune mappings before reconciliation.
          </p>
        </div>

        <button
          onClick={fetchSuggestions}
          className="btn btn-secondary"
          style={{ fontSize: '0.825rem' }}
        >
          <Sparkles size={14} color="var(--brand-primary)" /> Re-run Gemini AI Mapping
        </button>
      </div>

      {error && (
        <div style={{
          padding: '1rem 1.25rem',
          background: 'rgba(239, 68, 68, 0.12)',
          border: '1px solid rgba(239, 68, 68, 0.3)',
          borderRadius: 'var(--radius-md)',
          color: '#fca5a5',
          display: 'flex',
          alignItems: 'center',
          gap: '0.75rem',
          fontSize: '0.9rem',
        }}>
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      {/* Side-by-Side Mapping Tables */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(480px, 1fr))',
        gap: '1.5rem',
      }}>
        {/* GST Schema Card */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.75rem' }}>
            <h3 style={{ fontSize: '1.05rem', color: 'var(--brand-primary)' }}>GST Portal Export Schema</h3>
            <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
              {gstSchema ? `${gstSchema.mappings.length} columns detected` : ''}
            </span>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
            {gstSchema && gstSchema.mappings.map((m) => {
              const currentVal = gstMappings[m.source_column] || '';
              return (
                <div
                  key={m.source_column}
                  style={{
                    padding: '0.75rem 1rem',
                    background: 'var(--bg-input)',
                    border: '1px solid var(--border-subtle)',
                    borderRadius: 'var(--radius-md)',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '0.4rem',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <strong style={{ fontSize: '0.9rem' }}>{m.source_column}</strong>
                    <span className="badge badge-ai">
                      AI Inferred ({(m.confidence_score * 100).toFixed(0)}%)
                    </span>
                  </div>

                  <select
                    value={currentVal}
                    onChange={(e) => handleGstChange(m.source_column, e.target.value)}
                  >
                    <option value="">-- Ignore / Not Mapped --</option>
                    {CANONICAL_OPTIONS.map((opt) => (
                      <option key={opt.value} value={opt.value}>
                        {opt.label}
                      </option>
                    ))}
                  </select>

                  {m.sample_values && m.sample_values.length > 0 && (
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      Samples: {m.sample_values.slice(0, 2).join(', ')}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>

        {/* ERP Schema Card */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.75rem' }}>
            <h3 style={{ fontSize: '1.05rem', color: 'var(--brand-secondary)' }}>ERP Invoices Register Schema</h3>
            <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
              {erpSchema ? `${erpSchema.mappings.length} columns detected` : ''}
            </span>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
            {erpSchema && erpSchema.mappings.map((m) => {
              const currentVal = erpMappings[m.source_column] || '';
              return (
                <div
                  key={m.source_column}
                  style={{
                    padding: '0.75rem 1rem',
                    background: 'var(--bg-input)',
                    border: '1px solid var(--border-subtle)',
                    borderRadius: 'var(--radius-md)',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '0.4rem',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <strong style={{ fontSize: '0.9rem' }}>{m.source_column}</strong>
                    <span className="badge badge-ai">
                      AI Inferred ({(m.confidence_score * 100).toFixed(0)}%)
                    </span>
                  </div>

                  <select
                    value={currentVal}
                    onChange={(e) => handleErpChange(m.source_column, e.target.value)}
                  >
                    <option value="">-- Ignore / Not Mapped --</option>
                    {CANONICAL_OPTIONS.map((opt) => (
                      <option key={opt.value} value={opt.value}>
                        {opt.label}
                      </option>
                    ))}
                  </select>

                  {m.sample_values && m.sample_values.length > 0 && (
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      Samples: {m.sample_values.slice(0, 2).join(', ')}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Validation & Actions Footer */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexWrap: 'wrap',
        gap: '1rem',
        padding: '1.25rem 1.5rem',
        background: 'var(--bg-card)',
        border: '1px solid var(--border-subtle)',
        borderRadius: 'var(--radius-lg)',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          {isValid ? (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--status-exact-text)', fontSize: '0.9rem' }}>
              <CheckCircle2 size={18} />
              <span>All mandatory canonical fields mapped for GST and ERP.</span>
            </div>
          ) : (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--status-partial-text)', fontSize: '0.9rem' }}>
              <AlertCircle size={18} />
              <span>
                Missing mandatory fields:{' '}
                {[...new Set([...missingGstEssential, ...missingErpEssential])].join(', ')}
              </span>
            </div>
          )}
        </div>

        <div style={{ display: 'flex', gap: '1rem' }}>
          <button onClick={onBack} className="btn btn-secondary">
            <ArrowLeft size={16} /> Back to Upload
          </button>
          <button
            onClick={handleConfirm}
            disabled={!isValid || isConfirming}
            className="btn btn-primary"
            style={{ padding: '0.75rem 1.75rem' }}
          >
            {isConfirming ? 'Validating & Normalizing...' : <>Confirm Mappings & Next <ArrowRight size={16} /></>}
          </button>
        </div>
      </div>
    </div>
  );
}
