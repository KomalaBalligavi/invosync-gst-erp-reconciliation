import React, { useState } from 'react';
import { UploadCloud, FileText, CheckCircle2, AlertCircle, ArrowRight, Sparkles, Database } from 'lucide-react';
import { uploadFiles } from '../services/api';

// Embedded sample raw CSV data for 1-click instant demo loading
const SAMPLE_GST_CSV = `GSTIN of Supplier,Trade/Legal Name,Invoice number,Invoice type,Invoice Date,Invoice Value,Place of supply,Taxable Value,Integrated Tax,Central Tax,State/UT Tax,Cess
27AABCU9603R1ZM,Apex Industrial Solutions Pvt Ltd,INV/2026/001,Regular,02-07-2026,118000.00,27-Maharashtra,100000.00,0.00,9000.00,9000.00,0.00
29AADCB2212P1ZT,Zenith Cloud Technologies LLP,2026-BLR-045,Regular,05-07-2026,295000.00,29-Karnataka,250000.00,45000.00,0.00,0.00,0.00
07AAACL1234D1ZE,Lumina Electricals Ltd,CRN/26-27/012,Credit Note,08-07-2026,17700.00,07-Delhi,15000.00,0.00,1350.00,1350.00,0.00
27AAECB4455F1ZK,Bharat Auto Components Ltd,MUM/2026/899,Regular,10-07-2026,650000.00,27-Maharashtra,500000.00,0.00,70000.00,70000.00,10000.00
36AAACG6789K1ZS,Delta Logistics India Ltd,HYD/2026/102,Regular,11-07-2026,94400.00,36-Telangana,80000.00,14400.00,0.00,0.00,0.00
07AAACK8899L1ZU,Vortex Software Corp,DEL-2026-554,Regular,15-07-2026,53100.00,07-Delhi,45000.00,0.00,4050.00,4050.00,0.00
24AAACR5566T1ZV,Reliance Polymac India,INV-000452,Regular,18-07-2026,141600.00,24-Gujarat,120000.00,21600.00,0.00,0.00,0.00
19AABCK3344M1ZW,Eastern Packaging Works,KOL/26/091,Regular,20-07-2026,70800.00,19-West Bengal,60000.00,0.00,5400.00,5400.00,0.00
33AAACS7788P1ZX,Southern Metal Works,TN-2026-331,Regular,22-07-2026,88901.80,33-Tamil Nadu,75340.50,0.00,6780.65,6780.65,0.00
27AAACN9900Q1ZY,Pune Precision Tools,PUN/JUL/014,Regular,23-07-2026,37760.00,27-Maharashtra,32000.00,0.00,2880.00,2880.00,0.00
06AAACV1122N1ZB,Haryana Petrochemicals Ltd,INV/2026/780,Regular,25-07-2026,236000.00,06-Haryana,200000.00,0.00,18000.00,18000.00,0.00
08AAACM4433R1ZC,Rajasthan Marbles & Tiles,RAJ-26-440,Regular,26-07-2026,118000.00,08-Rajasthan,100000.00,0.00,9000.00,9000.00,0.00
33AABCT9988S1ZD,Chennai Logistics Hub,GST-ONLY-101,Regular,27-07-2026,49560.00,33-Tamil Nadu,42000.00,7560.00,0.00,0.00,0.00
27AAACW5544K1ZE,Godrej Security Systems,GST-ONLY-102,Regular,28-07-2026,100300.00,27-Maharashtra,85000.00,0.00,7650.00,7650.00,0.00
27AAACD8877P1ZH,Tata Steel Distributors,DUP-INV-888,Regular,31-07-2026,177000.00,27-Maharashtra,150000.00,0.00,13500.00,13500.00,0.00
27AAACD8877P1ZH,Tata Steel Distributors,DUP-INV-888,Regular,31-07-2026,177000.00,27-Maharashtra,150000.00,0.00,13500.00,13500.00,0.00
24AAACE9988Q1ZJ,Gujarat Chemicals Ltd,DUP-ERP-999,Regular,31-07-2026,106200.00,24-Gujarat,90000.00,0.00,8100.00,8100.00,0.00
29AAACP1122Q1ZK,Infosys BPO Services,INF-2026-901,Regular,31-07-2026,59000.00,29-Karnataka,50000.00,9000.00,0.00,0.00,0.00`;

const SAMPLE_ERP_CSV = `Vendor_GSTIN,Vendor_Name,Bill_No,Doc_Type,Posting_Date,Net_Taxable_Amt,CGST_Amt,SGST_Amt,IGST_Amt,Cess_Amt,Total_Amount,POS
27AABCU9603R1ZM,Apex Industrial Solutions Pvt Ltd,INV/2026/001,INV,2026-07-02,100000.00,9000.00,9000.00,0.00,0.00,118000.00,27
29AADCB2212P1ZT,Zenith Cloud Technologies LLP,2026-BLR-045,INV,2026-07-05,250000.00,0.00,0.00,45000.00,0.00,295000.00,29
07AAACL1234D1ZE,Lumina Electricals Ltd,CRN/26-27/012,CN,2026-07-08,15000.00,1350.00,1350.00,0.00,0.00,17700.00,07
27AAECB4455F1ZK,Bharat Auto Components Ltd,MUM/2026/899,INV,2026-07-10,500000.00,70000.00,70000.00,0.00,10000.00,650000.00,27
36AAACG6789K1ZS,Delta Logistics India Ltd,HYD/2026/102,INV,2026-07-11,80000.00,7200.00,7200.00,0.00,0.00,94400.00,36
07AAACK8899L1ZU,Vortex Software Corp,DEL-2026-554,INV,2026-07-17,45000.00,4050.00,4050.00,0.00,0.00,53100.00,07
24AAACR5566T1ZV,Reliance Polymac India,INV452,INV,2026-07-18,120000.00,0.00,0.00,21600.00,0.00,141600.00,24
19AABCK3344M1ZW,Eastern Packaging Works,KOL-26-091,INV,2026-07-20,60000.00,5400.00,5400.00,0.00,0.00,70800.00,19
33AAACS7788P1ZX,Southern Metal Works,TN-2026-331,INV,2026-07-22,75340.00,6780.60,6780.60,0.00,0.00,88901.20,33
27AAACN9900Q1ZY,Pune Precision Tools,PUN-JUL-014,INV,2026-07-24,32000.00,2880.00,2880.00,0.00,0.00,37760.00,27
06AAACV1122N1ZB,Haryana Petrochemicals Ltd,INV/2026/780,INV,2026-07-25,150000.00,13500.00,13500.00,0.00,0.00,177000.00,06
08AAACM4433R1ZC,Rajasthan Marbles & Tiles,RAJ-26-440,INV,2026-07-26,100000.00,6000.00,6000.00,0.00,0.00,112000.00,08
29AAACF6655L1ZF,Bangalore IT Infra Pvt Ltd,ERP-ONLY-201,INV,2026-07-29,65000.00,5850.00,5850.00,0.00,0.00,76700.00,29
07AAACG7766M1ZG,Delhi Printing Press,ERP-ONLY-202,INV,2026-07-30,28000.00,2520.00,2520.00,0.00,0.00,33040.00,07
27AAACD8877P1ZH,Tata Steel Distributors,DUP-INV-888,INV,2026-07-31,150000.00,13500.00,13500.00,0.00,0.00,177000.00,27
24AAACE9988Q1ZJ,Gujarat Chemicals Ltd,DUP-ERP-999,INV,2026-07-31,90000.00,8100.00,8100.00,0.00,0.00,106200.00,24
24AAACE9988Q1ZJ,Gujarat Chemicals Ltd,DUP-ERP-999,INV,2026-07-31,90000.00,8100.00,8100.00,0.00,0.00,106200.00,24
29AAACP1122Q1ZK,Infosys BPO Services,INF-2026-901,INV,2026-07-31,50000.00,0.00,0.00,9000.00,0.00,59000.00,29`;

export default function FileUpload({ onUploadSuccess, sessionId }) {
  const [gstFile, setGstFile] = useState(null);
  const [erpFile, setErpFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadPreview, setUploadPreview] = useState(null);
  const [error, setError] = useState(null);

  const handleFileChange = (e, type) => {
    const file = e.target.files[0];
    if (file) {
      if (type === 'GST') setGstFile(file);
      else setErpFile(file);
      setError(null);
    }
  };

  const handleLoadSampleData = () => {
    const gstBlob = new Blob([SAMPLE_GST_CSV], { type: 'text/csv' });
    const erpBlob = new Blob([SAMPLE_ERP_CSV], { type: 'text/csv' });

    const gstSampleFile = new File([gstBlob], 'gst_portal_sample.csv', { type: 'text/csv' });
    const erpSampleFile = new File([erpBlob], 'erp_invoices_sample.csv', { type: 'text/csv' });

    setGstFile(gstSampleFile);
    setErpFile(erpSampleFile);
    setError(null);
  };

  const handleUpload = async () => {
    if (!gstFile && !erpFile) {
      setError('Please select both GST Portal and ERP invoice files to continue.');
      return;
    }

    setIsUploading(true);
    setError(null);

    try {
      const result = await uploadFiles(gstFile, erpFile, sessionId);
      setUploadPreview(result);
      if (onUploadSuccess) {
        onUploadSuccess(result);
      }
    } catch (err) {
      setError(err.message || 'Failed to upload files. Please ensure the backend server is running.');
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      {/* Intro & 1-Click Demo Action */}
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
            <UploadCloud size={22} color="#0ea5e9" /> Ingest Invoice Datasets
          </h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginTop: '0.25rem' }}>
            Upload GSTR-2B/2A export file and ERP AP Register (.xlsx, .xls, .csv).
          </p>
        </div>

        <button
          onClick={handleLoadSampleData}
          className="btn btn-secondary"
          style={{
            borderColor: 'var(--brand-primary)',
            color: 'var(--brand-primary)',
            background: 'rgba(14, 165, 233, 0.1)',
          }}
        >
          <Sparkles size={16} /> Quick Load 18-Record Sample Dataset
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

      {/* Dual Dropzones */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))',
        gap: '1.5rem',
      }}>
        {/* GST Portal Dropzone */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <h3 style={{ fontSize: '1.05rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Database size={18} color="#0ea5e9" /> 1. GST Portal Export Data
            </h3>
            <span className="badge badge-ai">GSTR-2B / 2A</span>
          </div>

          <label style={{
            border: '2px dashed var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '2.5rem 1.5rem',
            textAlign: 'center',
            cursor: 'pointer',
            background: gstFile ? 'rgba(16, 185, 129, 0.05)' : 'var(--bg-input)',
            borderColor: gstFile ? '#10b981' : 'var(--border-subtle)',
            transition: 'all 0.2s ease',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: '0.75rem',
          }}>
            <input
              type="file"
              accept=".csv,.xlsx,.xls"
              onChange={(e) => handleFileChange(e, 'GST')}
              style={{ display: 'none' }}
            />
            {gstFile ? (
              <>
                <CheckCircle2 size={36} color="#10b981" />
                <div>
                  <p style={{ fontWeight: '600', color: 'var(--text-primary)' }}>{gstFile.name}</p>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                    {(gstFile.size / 1024).toFixed(1)} KB • Ready to Ingest
                  </p>
                </div>
              </>
            ) : (
              <>
                <FileText size={36} color="#64748b" />
                <div>
                  <p style={{ fontWeight: '500' }}>Drop GST Portal file or click to browse</p>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Supports Excel (.xlsx, .xls) and CSV</p>
                </div>
              </>
            )}
          </label>
        </div>

        {/* ERP Invoices Dropzone */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <h3 style={{ fontSize: '1.05rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Database size={18} color="#6366f1" /> 2. ERP Invoices Register
            </h3>
            <span className="badge badge-heuristic">SAP / Tally / Zoho</span>
          </div>

          <label style={{
            border: '2px dashed var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '2.5rem 1.5rem',
            textAlign: 'center',
            cursor: 'pointer',
            background: erpFile ? 'rgba(16, 185, 129, 0.05)' : 'var(--bg-input)',
            borderColor: erpFile ? '#10b981' : 'var(--border-subtle)',
            transition: 'all 0.2s ease',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: '0.75rem',
          }}>
            <input
              type="file"
              accept=".csv,.xlsx,.xls"
              onChange={(e) => handleFileChange(e, 'ERP')}
              style={{ display: 'none' }}
            />
            {erpFile ? (
              <>
                <CheckCircle2 size={36} color="#10b981" />
                <div>
                  <p style={{ fontWeight: '600', color: 'var(--text-primary)' }}>{erpFile.name}</p>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                    {(erpFile.size / 1024).toFixed(1)} KB • Ready to Ingest
                  </p>
                </div>
              </>
            ) : (
              <>
                <FileText size={36} color="#64748b" />
                <div>
                  <p style={{ fontWeight: '500' }}>Drop ERP Invoice file or click to browse</p>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Supports Excel (.xlsx, .xls) and CSV</p>
                </div>
              </>
            )}
          </label>
        </div>
      </div>

      {/* Upload Action Button */}
      <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '1rem' }}>
        <button
          onClick={handleUpload}
          disabled={!gstFile || !erpFile || isUploading}
          className="btn btn-primary"
          style={{ padding: '0.85rem 2rem', fontSize: '1rem' }}
        >
          {isUploading ? (
            <>Ingesting Files & Analyzing Schemas...</>
          ) : (
            <>
              Ingest & Proceed to Schema Mapping <ArrowRight size={18} />
            </>
          )}
        </button>
      </div>
    </div>
  );
}
