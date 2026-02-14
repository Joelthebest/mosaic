"use client";

import { useState } from "react";

import {
  ApiRequestError,
  ApprovalTaskResponse,
  DEFAULT_API_BASE,
  QuoteDraftResponse,
  RFQAnalyzeResponse,
  RFQIngestResponse,
  analyzeRfq,
  createQuoteDraft,
  decideApproval,
  fetchHealth,
  getQuoteDraft,
  ingestRfq,
  seedDemoContext,
  submitQuoteApproval
} from "@/lib/api";

function formatError(error: unknown, apiBaseUrl: string): string {
  if (error instanceof ApiRequestError) {
    return `${error.message} (HTTP ${error.status})`;
  }
  if (error instanceof TypeError) {
    const message = error.message.toLowerCase();
    if (message.includes("load failed") || message.includes("failed to fetch")) {
      return `Network error reaching ${apiBaseUrl}. Start backend on port 8000 and verify API Base URL.`;
    }
  }
  if (error instanceof Error) {
    return error.message;
  }
  return "Unexpected error";
}

export function QuotingFlow() {
  const [apiBaseUrl, setApiBaseUrl] = useState(DEFAULT_API_BASE);
  const [tenantId, setTenantId] = useState("");
  const [requestedByUserId, setRequestedByUserId] = useState("");
  const [assignedToUserId, setAssignedToUserId] = useState("");
  const [customerName, setCustomerName] = useState("Acme Aerospace");
  const [sourceEmailId, setSourceEmailId] = useState("");
  const [marginPct, setMarginPct] = useState(22);
  const [leadTimeDays, setLeadTimeDays] = useState(14);
  const [approvalNote, setApprovalNote] = useState("Approved from web UI.");
  const [rfqFile, setRfqFile] = useState<File | null>(null);

  const [healthStatus, setHealthStatus] = useState<string>("unknown");
  const [rfqIngestResponse, setRfqIngestResponse] = useState<RFQIngestResponse | null>(null);
  const [rfqAnalyzeResponse, setRfqAnalyzeResponse] = useState<RFQAnalyzeResponse | null>(null);
  const [quoteResponse, setQuoteResponse] = useState<QuoteDraftResponse | null>(null);
  const [approvalResponse, setApprovalResponse] = useState<ApprovalTaskResponse | null>(null);
  const [activeAction, setActiveAction] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string>("");
  const [logs, setLogs] = useState<string[]>([]);

  const isBusy = activeAction !== null;

  function appendLog(message: string) {
    const timestamp = new Date().toLocaleTimeString();
    setLogs((previous) => [`${timestamp} ${message}`, ...previous].slice(0, 30));
  }

  async function executeAction(name: string, operation: () => Promise<void>) {
    setErrorMessage("");
    setActiveAction(name);
    try {
      await operation();
    } catch (error) {
      const message = formatError(error, apiBaseUrl);
      setErrorMessage(message);
      appendLog(`ERROR ${message}`);
    } finally {
      setActiveAction(null);
    }
  }

  async function performHealthCheck() {
    const health = await fetchHealth(apiBaseUrl);
    setHealthStatus(health.status);
    appendLog(`Health check passed (${health.status}).`);
  }

  async function performSeedDemoContext() {
    const response = await seedDemoContext(apiBaseUrl);
    setTenantId(response.tenant_id);
    setRequestedByUserId(response.user_id);
    setAssignedToUserId(response.user_id);
    appendLog(`Seeded demo context for ${response.tenant_name} (${response.user_email}).`);
  }

  async function performIngest(): Promise<RFQIngestResponse> {
    if (!tenantId.trim()) {
      throw new Error("Tenant ID is required.");
    }
    if (!customerName.trim()) {
      throw new Error("Customer name is required.");
    }
    if (!rfqFile) {
      throw new Error("Select an RFQ file before ingest.");
    }

    const ingestResponse = await ingestRfq({
      tenantId: tenantId.trim(),
      customerName: customerName.trim(),
      sourceEmailId: sourceEmailId.trim(),
      file: rfqFile,
      apiBase: apiBaseUrl
    });

    setRfqIngestResponse(ingestResponse);
    setRfqAnalyzeResponse(null);
    setQuoteResponse(null);
    setApprovalResponse(null);
    appendLog(`RFQ ingested: ${ingestResponse.id}`);
    return ingestResponse;
  }

  async function performAnalyze(rfqIdOverride?: string): Promise<RFQAnalyzeResponse> {
    const rfqId = rfqIdOverride ?? rfqIngestResponse?.id;
    if (!rfqId) {
      throw new Error("Ingest an RFQ first.");
    }
    const analyzeResponse = await analyzeRfq(rfqId, apiBaseUrl);
    setRfqAnalyzeResponse(analyzeResponse);
    appendLog(`RFQ analyzed (${analyzeResponse.extracted_parts.length} extracted parts).`);
    return analyzeResponse;
  }

  async function performDraftQuote(rfqIdOverride?: string): Promise<QuoteDraftResponse> {
    const rfqId = rfqIdOverride ?? rfqAnalyzeResponse?.rfq_id ?? rfqIngestResponse?.id;
    if (!rfqId) {
      throw new Error("Analyze an RFQ before drafting quote.");
    }
    const draftResponse = await createQuoteDraft({
      rfqId,
      marginPct,
      leadTimeDays,
      apiBase: apiBaseUrl
    });
    setQuoteResponse(draftResponse);
    appendLog(`Quote drafted: ${draftResponse.id} (subtotal ${draftResponse.subtotal.toFixed(2)}).`);
    return draftResponse;
  }

  async function performSubmitApproval(quoteIdOverride?: string): Promise<ApprovalTaskResponse> {
    const quoteId = quoteIdOverride ?? quoteResponse?.id;
    if (!quoteId) {
      throw new Error("Create a quote draft before submitting approval.");
    }
    if (!tenantId.trim()) {
      throw new Error("Tenant ID is required.");
    }
    if (!requestedByUserId.trim()) {
      throw new Error("Requested By User ID is required.");
    }
    const submitResponse = await submitQuoteApproval({
      quoteId,
      tenantId: tenantId.trim(),
      requestedBy: requestedByUserId.trim(),
      assignedTo: assignedToUserId.trim(),
      apiBase: apiBaseUrl
    });
    setApprovalResponse(submitResponse);
    appendLog(`Approval submitted: ${submitResponse.id}`);
    return submitResponse;
  }

  async function performApprove(approvalIdOverride?: string): Promise<ApprovalTaskResponse> {
    const approvalId = approvalIdOverride ?? approvalResponse?.id;
    if (!approvalId) {
      throw new Error("Submit an approval task first.");
    }
    if (!requestedByUserId.trim()) {
      throw new Error("Deciding user ID is required.");
    }
    const decisionResponse = await decideApproval({
      approvalId,
      decidedBy: requestedByUserId.trim(),
      note: approvalNote.trim() || undefined,
      decision: "approve",
      apiBase: apiBaseUrl
    });
    setApprovalResponse(decisionResponse);
    appendLog(`Approval decision recorded: ${decisionResponse.status}`);
    return decisionResponse;
  }

  async function performRefreshQuote(quoteIdOverride?: string): Promise<QuoteDraftResponse> {
    const quoteId = quoteIdOverride ?? quoteResponse?.id;
    if (!quoteId) {
      throw new Error("No quote draft available to refresh.");
    }
    const latestQuote = await getQuoteDraft(quoteId, apiBaseUrl);
    setQuoteResponse(latestQuote);
    appendLog(`Quote refreshed: status ${latestQuote.status}.`);
    return latestQuote;
  }

  async function runFullFlow() {
    await executeAction("run-all", async () => {
      await performHealthCheck();
      const ingestResponse = await performIngest();
      await performAnalyze(ingestResponse.id);
      const draftResponse = await performDraftQuote(ingestResponse.id);
      const submitResponse = await performSubmitApproval(draftResponse.id);
      await performApprove(submitResponse.id);
      await performRefreshQuote(draftResponse.id);
      appendLog("Full quoting flow complete.");
    });
  }

  return (
    <section className="card flow-card">
      <div className="flow-header">
        <div>
          <h2>Quoting Flow UI</h2>
          <p>Run RFQ ingest, analysis, quote draft, approval submission, and decision directly from this page.</p>
        </div>
        <div className="flow-status-chip">Backend health: {healthStatus}</div>
      </div>

      <div className="form-grid">
        <label className="input-group">
          <span>API Base URL</span>
          <input value={apiBaseUrl} onChange={(event) => setApiBaseUrl(event.target.value)} />
        </label>
        <label className="input-group">
          <span>Tenant ID</span>
          <input
            value={tenantId}
            onChange={(event) => setTenantId(event.target.value)}
            placeholder="Use Seed Demo Context or paste an existing tenant ID"
          />
        </label>
        <label className="input-group">
          <span>Requested By User ID</span>
          <input
            value={requestedByUserId}
            onChange={(event) => setRequestedByUserId(event.target.value)}
            placeholder="User ID for approval workflow"
          />
        </label>
        <label className="input-group">
          <span>Assigned To User ID</span>
          <input
            value={assignedToUserId}
            onChange={(event) => setAssignedToUserId(event.target.value)}
            placeholder="Defaults to Requested By when empty"
          />
        </label>
        <label className="input-group">
          <span>Customer Name</span>
          <input value={customerName} onChange={(event) => setCustomerName(event.target.value)} />
        </label>
        <label className="input-group">
          <span>Source Email ID (optional)</span>
          <input value={sourceEmailId} onChange={(event) => setSourceEmailId(event.target.value)} />
        </label>
        <label className="input-group">
          <span>Margin %</span>
          <input
            type="number"
            min={0}
            max={100}
            step={0.5}
            value={marginPct}
            onChange={(event) => setMarginPct(Number(event.target.value))}
          />
        </label>
        <label className="input-group">
          <span>Lead Time (days)</span>
          <input
            type="number"
            min={1}
            step={1}
            value={leadTimeDays}
            onChange={(event) => setLeadTimeDays(Number(event.target.value))}
          />
        </label>
      </div>

      <div className="file-row">
        <label className="file-input">
          <span>RFQ File (PDF/TXT)</span>
          <input
            type="file"
            accept=".pdf,.txt,.csv,.doc,.docx"
            onChange={(event) => setRfqFile(event.target.files?.[0] ?? null)}
          />
        </label>
        <div className="file-note">{rfqFile ? `Selected: ${rfqFile.name}` : "No file selected."}</div>
      </div>

      <div className="action-grid">
        <button className="action-button primary" disabled={isBusy} onClick={() => void runFullFlow()}>
          {activeAction === "run-all" ? "Running Full Flow..." : "Run Full Flow"}
        </button>
        <button className="action-button" disabled={isBusy} onClick={() => void executeAction("seed-demo", performSeedDemoContext)}>
          {activeAction === "seed-demo" ? "Seeding..." : "Seed Demo Context"}
        </button>
        <button className="action-button" disabled={isBusy} onClick={() => void executeAction("health", performHealthCheck)}>
          {activeAction === "health" ? "Checking..." : "Check Health"}
        </button>
        <button className="action-button" disabled={isBusy} onClick={() => void executeAction("ingest", async () => void (await performIngest()))}>
          {activeAction === "ingest" ? "Ingesting..." : "1) Ingest"}
        </button>
        <button className="action-button" disabled={isBusy} onClick={() => void executeAction("analyze", async () => void (await performAnalyze()))}>
          {activeAction === "analyze" ? "Analyzing..." : "2) Analyze"}
        </button>
        <button className="action-button" disabled={isBusy} onClick={() => void executeAction("draft", async () => void (await performDraftQuote()))}>
          {activeAction === "draft" ? "Drafting..." : "3) Draft Quote"}
        </button>
        <button
          className="action-button"
          disabled={isBusy}
          onClick={() => void executeAction("submit-approval", async () => void (await performSubmitApproval()))}
        >
          {activeAction === "submit-approval" ? "Submitting..." : "4) Submit Approval"}
        </button>
        <button className="action-button" disabled={isBusy} onClick={() => void executeAction("approve", async () => void (await performApprove()))}>
          {activeAction === "approve" ? "Approving..." : "5) Approve"}
        </button>
        <button className="action-button" disabled={isBusy} onClick={() => void executeAction("refresh-quote", async () => void (await performRefreshQuote()))}>
          {activeAction === "refresh-quote" ? "Refreshing..." : "Refresh Quote"}
        </button>
      </div>

      <label className="input-group">
        <span>Approval Note</span>
        <input value={approvalNote} onChange={(event) => setApprovalNote(event.target.value)} />
      </label>

      {errorMessage ? <div className="error-banner">{errorMessage}</div> : null}

      <div className="result-grid">
        <article className="result-card">
          <h3>RFQ</h3>
          <div>ID: {rfqIngestResponse?.id ?? "—"}</div>
          <div>Status: {rfqAnalyzeResponse?.status ?? rfqIngestResponse?.status ?? "—"}</div>
          <div>Extracted Parts: {rfqAnalyzeResponse?.extracted_parts.length ?? 0}</div>
        </article>
        <article className="result-card">
          <h3>Quote</h3>
          <div>ID: {quoteResponse?.id ?? "—"}</div>
          <div>Status: {quoteResponse?.status ?? "—"}</div>
          <div>Subtotal: {quoteResponse ? quoteResponse.subtotal.toFixed(2) : "—"}</div>
        </article>
        <article className="result-card">
          <h3>Approval</h3>
          <div>ID: {approvalResponse?.id ?? "—"}</div>
          <div>Status: {approvalResponse?.status ?? "—"}</div>
          <div>Requested By: {approvalResponse?.requested_by ?? "—"}</div>
        </article>
      </div>

      {rfqAnalyzeResponse?.extracted_parts?.length ? (
        <div className="data-table">
          <h3>Extracted Parts</h3>
          <table>
            <thead>
              <tr>
                <th>Part</th>
                <th>Material</th>
                <th>Qty</th>
                <th>Tolerance</th>
              </tr>
            </thead>
            <tbody>
              {rfqAnalyzeResponse.extracted_parts.map((part) => (
                <tr key={part.part_no}>
                  <td>{part.part_no}</td>
                  <td>{part.material}</td>
                  <td>{part.qty}</td>
                  <td>{part.tolerance_notes ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}

      {quoteResponse?.lines?.length ? (
        <div className="data-table">
          <h3>Quote Lines</h3>
          <table>
            <thead>
              <tr>
                <th>Part</th>
                <th>Machine</th>
                <th>Hours</th>
                <th>Material Cost</th>
                <th>Labor Cost</th>
                <th>Risk</th>
              </tr>
            </thead>
            <tbody>
              {quoteResponse.lines.map((line) => (
                <tr key={`${line.part_no}-${line.machine_type}`}>
                  <td>{line.part_no}</td>
                  <td>{line.machine_type}</td>
                  <td>{line.est_hours.toFixed(2)}</td>
                  <td>{line.material_cost.toFixed(2)}</td>
                  <td>{line.labor_cost.toFixed(2)}</td>
                  <td>{line.risk_factor.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}

      <div className="log-panel">
        <h3>Run Log</h3>
        <ul>
          {logs.length === 0 ? <li>No actions yet.</li> : logs.map((line) => <li key={line}>{line}</li>)}
        </ul>
      </div>
    </section>
  );
}
