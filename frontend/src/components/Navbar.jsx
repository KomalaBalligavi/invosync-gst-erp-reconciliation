import React from 'react';
import { Layers, Sparkles, RotateCcw, ShieldCheck, Cpu } from 'lucide-react';

export default function Navbar({ sessionId, currentStep, onReset }) {
  return (
    <header style={{
      borderBottom: '1px solid var(--border-subtle)',
      background: 'rgba(252, 251, 250, 0.9)',
      backdropFilter: 'blur(8px)',
      position: 'sticky',
      top: 0,
      zIndex: 40,
      padding: '0.85rem 1.5rem',
    }}>
      <div style={{
        maxWidth: '1400px',
        margin: '0 auto',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
      }}>
        {/* Logo & Brand */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
          <div style={{
            background: 'var(--brand-gradient)',
            width: '38px',
            height: '38px',
            borderRadius: '10px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: 'var(--brand-glow)',
          }}>
            <Layers size={22} color="#ffffff" />
          </div>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span style={{ fontSize: '1.2rem', fontWeight: '700', letterSpacing: '-0.03em' }}>
                InvoSync
              </span>
              <span className="badge badge-ai" style={{ display: 'inline-flex', alignItems: 'center', gap: '0.25rem' }}>
                <Cpu size={12} /> Gemini 3.6 Flash Agentic Engine
              </span>
            </div>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
              AI-Agentic GST Portal & ERP Invoice Reconciliation
            </p>
          </div>
        </div>

        {/* Right Actions & Status */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          {sessionId && (
            <div style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              fontSize: '0.775rem',
              color: 'var(--text-muted)',
              background: 'var(--bg-card-muted)',
              padding: '0.35rem 0.75rem',
              borderRadius: '9999px',
              border: '1px solid var(--border-subtle)',
            }}>
              <ShieldCheck size={14} color="var(--status-exact-text)" />
              <span>Session: <strong className="mono" style={{ color: 'var(--text-secondary)' }}>{sessionId.slice(0, 8)}...</strong></span>
            </div>
          )}

          {currentStep > 1 && (
            <button
              onClick={onReset}
              className="btn btn-outline"
              style={{ fontSize: '0.825rem', padding: '0.45rem 0.85rem' }}
              title="Start New Reconciliation"
            >
              <RotateCcw size={14} /> New Run
            </button>
          )}
        </div>
      </div>
    </header>
  );
}
