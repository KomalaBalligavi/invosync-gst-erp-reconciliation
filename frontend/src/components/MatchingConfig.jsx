import React, { useState } from 'react';
import { Sliders, Sparkles, Zap, Cpu, ArrowRight, ArrowLeft, AlertCircle } from 'lucide-react';
import { runReconciliation } from '../services/api';

const PROMPT_PRESETS = [
  'Treat minor prefix/suffix differences in invoice numbers as partial matches.',
  'Allow up to 5 days date variance for month-end invoices.',
  'Classify tax head differences (IGST vs CGST+SGST) as Partial Match if total amounts match.',
  'Strict exact matching on supplier GSTIN; evaluate invoice numbers with contextual reasoning.',
];

export default function MatchingConfig({ sessionId, onReconcileSuccess, onBack }) {
  // Matching Tolerances State (Passed as contextual guidelines to Gemini)
  const [amountTolerance, setAmountTolerance] = useState(1.00);
  const [dateToleranceDays, setDateToleranceDays] = useState(3);
  const [fuzzyThreshold, setFuzzyThreshold] = useState(85.0);
  const [enableTaxSwap, setEnableTaxSwap] = useState(true);

  // AI Instructions State
  const [instructionsText, setInstructionsText] = useState(
    'Perform rigorous contextual reconciliation across candidate pairs, identifying exact matches, permissible partial variances, and isolated unmatched invoices.'
  );

  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState(null);

  const handleRunReconciliation = async () => {
    setIsRunning(true);
    setError(null);

    const config = {
      tolerances: {
        amount_tolerance: parseFloat(amountTolerance),
        date_tolerance_days: parseInt(dateToleranceDays, 10),
        fuzzy_similarity_threshold: parseFloat(fuzzyThreshold),
        enable_tax_head_swap_partial: Boolean(enableTaxSwap),
      },
      ai_instructions: {
        instructions_text: instructionsText.trim(),
        enable_ai_candidate_matching: true,
        ai_confidence_cutoff: 0.75,
      },
    };

    try {
      const response = await runReconciliation(sessionId, config);
      if (response.success && onReconcileSuccess) {
        onReconcileSuccess(response);
      } else {
        setError(response.message || 'Reconciliation failed');
      }
    } catch (err) {
      setError(err.message || 'Gemini AI reconciliation failed. Please ensure GEMINI_API_KEY is configured.');
    } finally {
      setIsRunning(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      {/* Header */}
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
            <Cpu size={22} color="var(--brand-primary)" /> Gemini Agentic Reconciliation Guidelines
          </h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginTop: '0.25rem' }}>
            Configure the decision parameters and domain instructions provided to Google Gemini.
          </p>
        </div>

        <span className="badge badge-ai" style={{ fontSize: '0.825rem', padding: '0.35rem 0.85rem' }}>
          <Sparkles size={14} /> Model: Gemini 3.5 Flash
        </span>
      </div>

      {error && (
        <div style={{
          padding: '1rem 1.25rem',
          background: 'rgba(239, 68, 68, 0.12)',
          border: '1px solid rgba(239, 68, 68, 0.3)',
          borderRadius: 'var(--radius-md)',
          color: '#fca5a5',
          fontSize: '0.9rem',
          display: 'flex',
          alignItems: 'center',
          gap: '0.75rem',
        }}>
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      {/* 2-Column Config Layout */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(440px, 1fr))',
        gap: '1.5rem',
      }}>
        {/* Card 1: Tolerance Guidelines for AI Agent */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.75rem' }}>
            <Zap size={20} color="var(--brand-secondary)" />
            <h3 style={{ fontSize: '1.1rem' }}>Tolerance Guidelines for Gemini Reasoning</h3>
          </div>

          {/* Amount Tolerance */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.9rem' }}>
              <label><strong>Amount Variance Guideline:</strong></label>
              <span className="mono" style={{ color: 'var(--brand-primary)', fontWeight: '600' }}>₹{amountTolerance}</span>
            </div>
            <input
              type="range"
              min="0.00"
              max="10.00"
              step="0.10"
              value={amountTolerance}
              onChange={(e) => setAmountTolerance(e.target.value)}
            />
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
              Permissible rounding difference between GST portal and accounting records.
            </span>
          </div>

          {/* Date Tolerance */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.9rem' }}>
              <label><strong>Date Variance Guideline:</strong></label>
              <span className="mono" style={{ color: 'var(--brand-primary)', fontWeight: '600' }}>±{dateToleranceDays} calendar days</span>
            </div>
            <input
              type="range"
              min="0"
              max="15"
              step="1"
              value={dateToleranceDays}
              onChange={(e) => setDateToleranceDays(e.target.value)}
            />
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
              Permissible drift between vendor invoice date and ERP booking date.
            </span>
          </div>

          {/* Fuzzy String Similarity */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.9rem' }}>
              <label><strong>Invoice Number Similarity Guideline:</strong></label>
              <span className="mono" style={{ color: 'var(--brand-primary)', fontWeight: '600' }}>{fuzzyThreshold}%</span>
            </div>
            <input
              type="range"
              min="50"
              max="100"
              step="1"
              value={fuzzyThreshold}
              onChange={(e) => setFuzzyThreshold(e.target.value)}
            />
          </div>

          {/* Tax Head Swap Toggle */}
          <label style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.75rem',
            background: 'var(--bg-input)',
            padding: '0.85rem 1rem',
            borderRadius: 'var(--radius-md)',
            border: '1px solid var(--border-subtle)',
            cursor: 'pointer',
          }}>
            <input
              type="checkbox"
              checked={enableTaxSwap}
              onChange={(e) => setEnableTaxSwap(e.target.checked)}
              style={{ width: '18px', height: '18px' }}
            />
            <div>
              <strong style={{ fontSize: '0.9rem' }}>Enable Tax Head Swap Partial Classification</strong>
              <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                Instructs Gemini to classify IGST vs CGST+SGST tax head differences as Partial Match.
              </p>
            </div>
          </label>
        </div>

        {/* Card 2: Custom AI Agent Instructions */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.75rem' }}>
            <Sparkles size={20} color="var(--brand-primary)" />
            <h3 style={{ fontSize: '1.1rem' }}>Custom Agentic Instructions</h3>
          </div>

          {/* AI Matching Instructions Textarea */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            <label><strong>Reconciliation Directives for Gemini:</strong></label>
            <textarea
              rows={4}
              value={instructionsText}
              onChange={(e) => setInstructionsText(e.target.value)}
              placeholder="Direct Gemini on how to handle edge cases, delimiters, or multi-branch variations..."
            />
          </div>

          {/* Quick Presets */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Quick Instruction Directives:</span>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
              {PROMPT_PRESETS.map((preset, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => setInstructionsText(preset)}
                  className="badge badge-heuristic"
                  style={{ cursor: 'pointer', border: '1px solid var(--border-subtle)', background: 'var(--bg-input)' }}
                >
                  + {preset.slice(0, 48)}...
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Actions Footer */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '1.25rem 1.5rem',
        background: 'var(--bg-card)',
        border: '1px solid var(--border-subtle)',
        borderRadius: 'var(--radius-lg)',
      }}>
        <button onClick={onBack} className="btn btn-secondary">
          <ArrowLeft size={16} /> Back to Mapping
        </button>

        <button
          onClick={handleRunReconciliation}
          disabled={isRunning}
          className="btn btn-primary"
          style={{ padding: '0.85rem 2rem', fontSize: '1rem' }}
        >
          {isRunning ? (
            <>Gemini AI Agent Reconciling Records...</>
          ) : (
            <>
              Execute Gemini AI Reconciliation <ArrowRight size={18} />
            </>
          )}
        </button>
      </div>
    </div>
  );
}
