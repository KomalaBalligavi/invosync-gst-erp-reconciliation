import React, { useState } from 'react';
import Navbar from './components/Navbar';
import Stepper from './components/Stepper';
import FileUpload from './components/FileUpload';
import MappingReview from './components/MappingReview';
import MatchingConfig from './components/MatchingConfig';
import ResultsDashboard from './components/ResultsDashboard';

export default function App() {
  const [currentStep, setCurrentStep] = useState(1);
  const [sessionId, setSessionId] = useState(null);
  const [uploadResult, setUploadResult] = useState(null);
  const [confirmedMappings, setConfirmedMappings] = useState(null);
  const [reconciliationResult, setReconciliationResult] = useState(null);

  const handleUploadSuccess = (result) => {
    // Generate or extract session ID
    const sid = result.gst_file?.file_id?.replace('_gst', '') ||
                result.erp_file?.file_id?.replace('_erp', '') ||
                `session_${Date.now()}`;
    setSessionId(sid);
    setUploadResult(result);
    setCurrentStep(2);
  };

  const handleMappingConfirmed = (mappings) => {
    setConfirmedMappings(mappings);
    setCurrentStep(3);
  };

  const handleReconcileSuccess = (response) => {
    setReconciliationResult(response);
    setCurrentStep(4);
  };

  const handleReset = () => {
    setCurrentStep(1);
    setSessionId(null);
    setUploadResult(null);
    setConfirmedMappings(null);
    setReconciliationResult(null);
  };

  return (
    <div className="app-layout">
      {/* Top Navigation */}
      <Navbar
        sessionId={sessionId}
        currentStep={currentStep}
        onReset={handleReset}
      />

      {/* Main Container */}
      <main className="main-container">
        {/* Step Indicator */}
        <Stepper
          currentStep={currentStep}
          onStepClick={(step) => {
            if (step < currentStep) setCurrentStep(step);
          }}
        />

        {/* Dynamic Workflow Views */}
        {currentStep === 1 && (
          <FileUpload
            sessionId={sessionId}
            onUploadSuccess={handleUploadSuccess}
          />
        )}

        {currentStep === 2 && (
          <MappingReview
            sessionId={sessionId}
            onMappingConfirmed={handleMappingConfirmed}
            onBack={() => setCurrentStep(1)}
          />
        )}

        {currentStep === 3 && (
          <MatchingConfig
            sessionId={sessionId}
            onReconcileSuccess={handleReconcileSuccess}
            onBack={() => setCurrentStep(2)}
          />
        )}

        {currentStep === 4 && (
          <ResultsDashboard
            reconciliationData={reconciliationResult}
            sessionId={sessionId}
          />
        )}
      </main>

      {/* Footer */}
      <footer style={{
        textAlign: 'center',
        padding: '1.5rem',
        fontSize: '0.8rem',
        color: 'var(--text-muted)',
        borderTop: '1px solid var(--border-subtle)',
      }}>
        InvoSync • AI-Powered GST & ERP Invoice Reconciliation Platform • Built to SDD Specification
      </footer>
    </div>
  );
}
