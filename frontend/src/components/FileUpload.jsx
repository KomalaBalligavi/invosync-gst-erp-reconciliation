import React, { useState } from 'react';
import { UploadCloud, FileText, CheckCircle2, AlertCircle, ArrowRight, Sparkles, Database } from 'lucide-react';
import { uploadFiles } from '../services/api';

const SAMPLE_GST_CSV = `GSTIN of Supplier,Trade/Legal Name,Invoice number,Invoice type,Invoice Date,Invoice Value,Place of supply,Taxable Value,Integrated Tax,Central Tax,State/UT Tax,Cess
27AABCU9603R1ZM,Apex Industrial Solutions Pvt Ltd,INV/2026/001,Regular,02-07-2026,118000.0,27-Maharashtra,100000.0,0.0,9000.0,9000.0,0.0
29AADCB2212P1ZT,Zenith Cloud Technologies LLP,2026-BLR-045,Regular,05-07-2026,295000.0,29-Karnataka,250000.0,45000.0,0.0,0.0,0.0
07AAACL1234D1ZE,Lumina Electricals Ltd,CRN/26-27/012,Credit Note,08-07-2026,17700.0,07-Delhi,15000.0,0.0,1350.0,1350.0,0.0
27AAECB4455F1ZK,Bharat Auto Components Ltd,MUM/2026/899,Regular,10-07-2026,650000.0,27-Maharashtra,500000.0,0.0,70000.0,70000.0,10000.0
36AAACG6789K1ZS,Delta Logistics India Ltd,HYD/2026/102,Regular,11-07-2026,94400.0,36-Telangana,80000.0,14400.0,0.0,0.0,0.0
07AAACK8899L1ZU,Vortex Software Corp,DEL-2026-554,Regular,15-07-2026,53100.0,07-Delhi,45000.0,0.0,4050.0,4050.0,0.0
24AAACR5566T1ZV,Reliance Polymac India,INV-000452,Regular,18-07-2026,141600.0,24-Gujarat,120000.0,21600.0,0.0,0.0,0.0
19AABCK3344M1ZW,Eastern Packaging Works,KOL/26/091,Regular,20-07-2026,70800.0,19-West Bengal,60000.0,0.0,5400.0,5400.0,0.0
33AAACS7788P1ZX,Southern Metal Works,TN-2026-331,Regular,22-07-2026,88901.8,33-Tamil Nadu,75340.5,0.0,6780.65,6780.65,0.0
27AAACN9900Q1ZY,Pune Precision Tools,PUN/JUL/014,Regular,23-07-2026,37760.0,27-Maharashtra,32000.0,0.0,2880.0,2880.0,0.0
06AAACV1122N1ZB,Haryana Petrochemicals Ltd,INV/2026/780,Regular,25-07-2026,236000.0,06-Haryana,200000.0,0.0,18000.0,18000.0,0.0
08AAACM4433R1ZC,Rajasthan Marbles & Tiles,RAJ-26-440,Regular,26-07-2026,118000.0,08-Rajasthan,100000.0,0.0,9000.0,9000.0,0.0
33AABCT9988S1ZD,Chennai Logistics Hub,GST-ONLY-101,Regular,27-07-2026,49560.0,33-Tamil Nadu,42000.0,7560.0,0.0,0.0,0.0
27AAACW5544K1ZE,Godrej Security Systems,GST-ONLY-102,Regular,28-07-2026,100300.0,27-Maharashtra,85000.0,0.0,7650.0,7650.0,0.0
27AAACD8877P1ZH,Tata Steel Distributors,DUP-INV-888,Regular,31-07-2026,177000.0,27-Maharashtra,150000.0,0.0,13500.0,13500.0,0.0
27AAACD8877P1ZH,Tata Steel Distributors,DUP-INV-888,Regular,31-07-2026,177000.0,27-Maharashtra,150000.0,0.0,13500.0,13500.0,0.0
24AAACE9988Q1ZJ,Gujarat Chemicals Ltd,DUP-ERP-999,Regular,31-07-2026,106200.0,24-Gujarat,90000.0,0.0,8100.0,8100.0,0.0
29AAACP1122Q1ZK,Infosys BPO Services,INF-2026-901,Regular,31-07-2026,59000.0,29-Karnataka,50000.0,9000.0,0.0,0.0,0.0
27AAACN1122M1ZX,Alpha Traders,INV-2026-902,Regular,31-07-2026,11800.0,27-Maharashtra,10000.0,0.0,900.0,900.0,0.0
07AAACL5566K1ZY,Beta Industries,BETA/2026/088,Regular,31-07-2026,59000.0,07-Delhi,50000.0,0.0,4500.0,4500.0,0.0`;

const SAMPLE_ERP_CSV = `Vendor_GSTIN,Vendor_Name,Bill_No,Doc_Type,Posting_Date,Net_Taxable_Amt,CGST_Amt,SGST_Amt,IGST_Amt,Cess_Amt,Total_Amount,POS
27AABCU9603R1ZM,Apex Industrial Solutions Pvt Ltd,INV/2026/001,INV,2026-07-02,100000.0,9000.0,9000.0,0.0,0.0,118000.0,27
29AADCB2212P1ZT,Zenith Cloud Technologies LLP,2026-BLR-045,INV,2026-07-05,250000.0,0.0,0.0,45000.0,0.0,295000.0,29
07AAACL1234D1ZE,Lumina Electricals Ltd,CRN/26-27/012,CN,2026-07-08,15000.0,1350.0,1350.0,0.0,0.0,17700.0,07
27AAECB4455F1ZK,Bharat Auto Components Ltd,MUM/2026/899,INV,2026-07-10,500000.0,70000.0,70000.0,0.0,10000.0,650000.0,27
36AAACG6789K1ZS,Delta Logistics India Ltd,HYD/2026/102,INV,2026-07-11,80000.0,7200.0,7200.0,0.0,0.0,94400.0,36
07AAACK8899L1ZU,Vortex Software Corp,DEL-2026-554,INV,2026-07-17,45000.0,4050.0,4050.0,0.0,0.0,53100.0,07
24AAACR5566T1ZV,Reliance Polymac India,INV452,INV,2026-07-18,120000.0,0.0,0.0,21600.0,0.0,141600.0,24
19AABCK3344M1ZW,Eastern Packaging Works,KOL-26-091,INV,2026-07-20,60000.0,5400.0,5400.0,0.0,0.0,70800.0,19
33AAACS7788P1ZX,Southern Metal Works,TN-2026-331,INV,2026-07-22,75340.0,6780.6,6780.6,0.0,0.0,88901.2,33
27AAACN9900Q1ZY,Pune Precision Tools,PUN-JUL-014,INV,2026-07-24,32000.0,2880.0,2880.0,0.0,0.0,37760.0,27
06AAACV1122N1ZB,Haryana Petrochemicals Ltd,INV/2026/780,INV,2026-07-25,150000.0,13500.0,13500.0,0.0,0.0,177000.0,06
08AAACM4433R1ZC,Rajasthan Marbles & Tiles,RAJ-26-440,INV,2026-07-26,100000.0,6000.0,6000.0,0.0,0.0,112000.0,08
29AAACF6655L1ZF,Bangalore IT Infra Pvt Ltd,ERP-ONLY-201,INV,2026-07-29,65000.0,5850.0,5850.0,0.0,0.0,76700.0,29
07AAACG7766M1ZG,Delhi Printing Press,ERP-ONLY-202,INV,2026-07-30,28000.0,2520.0,2520.0,0.0,0.0,33040.0,07
27AAACD8877P1ZH,Tata Steel Distributors,DUP-INV-888,INV,2026-07-31,150000.0,13500.0,13500.0,0.0,0.0,177000.0,27
24AAACE9988Q1ZJ,Gujarat Chemicals Ltd,DUP-ERP-999,INV,2026-07-31,90000.0,8100.0,8100.0,0.0,0.0,106200.0,24
24AAACE9988Q1ZJ,Gujarat Chemicals Ltd,DUP-ERP-999,INV,2026-07-31,90000.0,8100.0,8100.0,0.0,0.0,106200.0,24
29AAACP1122Q1ZK,Infosys BPO Services,INF-2026-901,INV,2026-07-31,50000.0,0.0,0.0,9000.0,0.0,59000.0,29
27AAACN1122M1ZX,Alpha Traders,INV-2026-902,INV,2026-07-31,10000.0,900.0,900.0,0.0,0.0,11800.0,27
07AAACL5566K1ZY,Beta Industries,BETA-2026-088,INV,2026-07-31,50000.0,4500.0,4500.0,0.0,0.0,59000.0,07`;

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
    const erpSampleFile = new File([erpBlob], 'erp_invoices.csv', { type: 'text/csv' });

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
            <UploadCloud size={22} color="var(--brand-primary)" /> Ingest Invoice Datasets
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
            background: 'rgba(124, 82, 51, 0.08)',
          }}
        >
          <Sparkles size={16} /> Quick Load 20-Record Sample Dataset
        </button>
      </div>

      {/* Download Sample Files Bar */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        gap: '1.25rem',
        flexWrap: 'wrap',
        padding: '1rem 1.5rem',
        background: 'rgba(124, 82, 51, 0.04)',
        border: '1px solid rgba(124, 82, 51, 0.12)',
        borderRadius: 'var(--radius-md)',
        marginTop: '-1rem',
        fontSize: '0.9rem',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-primary)', fontWeight: '500' }}>
          <Database size={16} color="var(--brand-primary)" />
          <span>Download Sample Datasets (20 Records):</span>
        </div>
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap', alignItems: 'center' }}>
          <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>GST Portal:</span>
          <a
            href="/api/v1/upload/sample-files/gst_portal_sample.csv"
            download
            style={{
              color: 'var(--brand-primary)',
              textDecoration: 'none',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.25rem',
              fontWeight: '500',
              transition: 'opacity 0.2s',
            }}
            onMouseOver={(e) => e.target.style.opacity = 0.8}
            onMouseOut={(e) => e.target.style.opacity = 1}
          >
            <FileText size={14} /> CSV
          </a>
          <a
            href="/api/v1/upload/sample-files/gst_portal_sample.xlsx"
            download
            style={{
              color: 'var(--brand-primary)',
              textDecoration: 'none',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.25rem',
              fontWeight: '500',
              transition: 'opacity 0.2s',
            }}
            onMouseOver={(e) => e.target.style.opacity = 0.8}
            onMouseOut={(e) => e.target.style.opacity = 1}
          >
            <FileText size={14} /> Excel (.xlsx)
          </a>
          
          <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem', marginLeft: '0.5rem' }}>ERP System:</span>
          <a
            href="/api/v1/upload/sample-files/erp_invoices.csv"
            download
            style={{
              color: 'var(--brand-secondary)',
              textDecoration: 'none',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.25rem',
              fontWeight: '500',
              transition: 'opacity 0.2s',
            }}
            onMouseOver={(e) => e.target.style.opacity = 0.8}
            onMouseOut={(e) => e.target.style.opacity = 1}
          >
            <FileText size={14} /> CSV
          </a>
          <a
            href="/api/v1/upload/sample-files/erp-invoices.xlsx"
            download
            style={{
              color: 'var(--brand-secondary)',
              textDecoration: 'none',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.25rem',
              fontWeight: '500',
              transition: 'opacity 0.2s',
            }}
            onMouseOver={(e) => e.target.style.opacity = 0.8}
            onMouseOut={(e) => e.target.style.opacity = 1}
          >
            <FileText size={14} /> Excel (.xlsx)
          </a>
        </div>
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
          <div style={{ display: 'flex', alignItems: 'center', justifycontent: 'space-between' }}>
            <h3 style={{ fontSize: '1.05rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Database size={18} color="var(--brand-primary)" /> 1. GST Portal Export Data
            </h3>
            <span className="badge badge-ai">GSTR-2B / 2A</span>
          </div>

          <label style={{
            border: '2px dashed var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '2.5rem 1.5rem',
            textAlign: 'center',
            cursor: 'pointer',
            background: gstFile ? 'rgba(22, 101, 52, 0.05)' : 'var(--bg-input)',
            borderColor: gstFile ? 'var(--status-exact-text)' : 'var(--border-subtle)',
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
                <CheckCircle2 size={36} color="var(--status-exact-text)" />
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
          <div style={{ display: 'flex', alignItems: 'center', justifycontent: 'space-between' }}>
            <h3 style={{ fontSize: '1.05rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Database size={18} color="var(--brand-secondary)" /> 2. ERP Invoices Register
            </h3>
            <span className="badge badge-heuristic">SAP / Tally / Zoho</span>
          </div>

          <label style={{
            border: '2px dashed var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '2.5rem 1.5rem',
            textAlign: 'center',
            cursor: 'pointer',
            background: erpFile ? 'rgba(22, 101, 52, 0.05)' : 'var(--bg-input)',
            borderColor: erpFile ? 'var(--status-exact-text)' : 'var(--border-subtle)',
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
                <CheckCircle2 size={36} color="var(--status-exact-text)" />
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
