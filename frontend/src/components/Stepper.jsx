import React from 'react';
import { UploadCloud, SplitSquareVertical, Sliders, CheckCircle2 } from 'lucide-react';

const STEPS = [
  { id: 1, label: 'Upload Files', icon: UploadCloud },
  { id: 2, label: 'Column Mapping', icon: SplitSquareVertical },
  { id: 3, label: 'Matching Rules', icon: Sliders },
  { id: 4, label: 'Reconciliation Results', icon: CheckCircle2 },
];

export default function Stepper({ currentStep, onStepClick }) {
  return (
    <div style={{
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      margin: '1.5rem 0 2.5rem 0',
      position: 'relative',
    }}>
      <div style={{
        display: 'flex',
        alignItems: 'center',
        gap: '0.75rem',
        maxWidth: '850px',
        width: '100%',
        justifyContent: 'space-between',
        position: 'relative',
      }}>
        {/* Step Track Line */}
        <div style={{
          position: 'absolute',
          top: '20px',
          left: '40px',
          right: '40px',
          height: '2px',
          background: 'var(--border-subtle)',
          zIndex: 1,
        }} />

        {STEPS.map((step) => {
          const Icon = step.icon;
          const isCompleted = currentStep > step.id;
          const isCurrent = currentStep === step.id;
          const isClickable = step.id < currentStep;

          return (
            <div
              key={step.id}
              onClick={() => isClickable && onStepClick && onStepClick(step.id)}
              style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: '0.5rem',
                zIndex: 2,
                cursor: isClickable ? 'pointer' : 'default',
              }}
            >
              {/* Circle Icon */}
              <div style={{
                width: '42px',
                height: '42px',
                borderRadius: '50%',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                background: isCurrent
                  ? 'var(--brand-primary)'
                  : isCompleted
                  ? 'var(--status-exact-text)'
                  : 'var(--bg-card)',
                color: isCurrent || isCompleted ? '#ffffff' : 'var(--text-muted)',
                border: isCurrent
                  ? '2px solid var(--brand-primary)'
                  : isCompleted
                  ? '2px solid var(--status-exact-text)'
                  : '2px solid var(--border-subtle)',
                boxShadow: isCurrent ? 'var(--brand-glow)' : 'none',
                transition: 'all 0.3s ease',
              }}>
                <Icon size={18} />
              </div>

              {/* Label */}
              <span style={{
                fontSize: '0.825rem',
                fontWeight: isCurrent ? '600' : '500',
                color: isCurrent
                  ? 'var(--text-primary)'
                  : isCompleted
                  ? 'var(--text-secondary)'
                  : 'var(--text-muted)',
              }}>
                {step.label}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
