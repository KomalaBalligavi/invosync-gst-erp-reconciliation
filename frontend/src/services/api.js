/**
 * InvoSync API Client
 * Connects React frontend to FastAPI /api/v1 backend endpoints.
 */

const API_BASE = '/api/v1';

/**
 * Uploads GST and ERP invoice files.
 */
export async function uploadFiles(gstFile, erpFile, sessionId) {
  const formData = new FormData();
  if (gstFile) formData.append('gst_file', gstFile);
  if (erpFile) formData.append('erp_file', erpFile);

  const url = sessionId ? `${API_BASE}/upload?session_id=${encodeURIComponent(sessionId)}` : `${API_BASE}/upload`;
  const response = await fetch(url, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'File upload failed');
  }

  return response.json();
}

/**
 * Requests AI / Heuristic column mapping suggestions.
 */
export async function getMappingSuggestions(sessionId, forceHeuristic = false) {
  const response = await fetch(`${API_BASE}/mapping/suggest`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      session_id: sessionId,
      force_heuristic: forceHeuristic,
    }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to fetch mapping suggestions');
  }

  return response.json();
}

/**
 * Confirms user-reviewed column mappings.
 */
export async function confirmMappings(sessionId, gstMappings, erpMappings) {
  const response = await fetch(`${API_BASE}/mapping/confirm`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      session_id: sessionId,
      gst_mappings: gstMappings,
      erp_mappings: erpMappings,
    }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to confirm mappings');
  }

  return response.json();
}

/**
 * Executes multi-pass GST-ERP reconciliation.
 */
export async function runReconciliation(sessionId, config, gstMappings = null, erpMappings = null) {
  const payload = {
    session_id: sessionId,
    config: config,
  };
  if (gstMappings) payload.gst_mappings = gstMappings;
  if (erpMappings) payload.erp_mappings = erpMappings;

  const response = await fetch(`${API_BASE}/reconcile`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Reconciliation execution failed');
  }

  return response.json();
}

/**
 * Requests report export in Excel or CSV format.
 */
export async function exportReport(sessionId, format = 'xlsx', filters = null) {
  const response = await fetch(`${API_BASE}/reports/export`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      session_id: sessionId,
      format: format,
      include_summary_sheet: true,
      include_discrepancies_sheet: true,
      filters: filters,
    }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to export report');
  }

  return response.json();
}

/**
 * Returns direct download URL for a generated report.
 */
export function getReportDownloadUrl(sessionId, format = 'xlsx') {
  return `${API_BASE}/reports/download/${sessionId}?format=${format}`;
}
