export const DEFAULT_API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export type HealthResponse = { status: string };

export type DemoSeedResponse = {
  tenant_id: string;
  tenant_name: string;
  user_id: string;
  user_email: string;
};

export type RFQIngestResponse = {
  id: string;
  status: string;
};

export type ExtractedPart = {
  part_no: string;
  material: string;
  qty: number;
  tolerance_notes: string | null;
};

export type RFQAnalyzeResponse = {
  rfq_id: string;
  status: string;
  extracted_parts: ExtractedPart[];
};

export type QuoteLine = {
  part_no: string;
  est_hours: number;
  machine_type: string;
  material_cost: number;
  labor_cost: number;
  risk_factor: number;
};

export type QuoteDraftResponse = {
  id: string;
  rfq_id: string;
  subtotal: number;
  margin_pct: number;
  lead_time_days: number;
  assumptions: string[];
  status: string;
  lines: QuoteLine[];
};

export type ApprovalTaskResponse = {
  id: string;
  tenant_id: string;
  module: string;
  entity_type: string;
  entity_id: string;
  requested_by: string;
  assigned_to: string | null;
  status: string;
  decision_note: string | null;
  created_at: string | null;
};

export class ApiRequestError extends Error {
  status: number;
  body: unknown;

  constructor(message: string, status: number, body: unknown) {
    super(message);
    this.name = "ApiRequestError";
    this.status = status;
    this.body = body;
  }
}

function resolveApiBase(apiBase?: string): string {
  const rawValue = (apiBase ?? DEFAULT_API_BASE).trim();
  return rawValue.replace(/\/+$/, "");
}

async function parseResponseBody(response: Response): Promise<unknown> {
  const contentType = response.headers.get("content-type") ?? "";
  if (contentType.includes("application/json")) {
    return response.json();
  }
  return response.text();
}

async function requestJson<T>(path: string, init: RequestInit = {}, apiBase?: string): Promise<T> {
  const url = `${resolveApiBase(apiBase)}${path}`;
  const response = await fetch(url, { ...init, cache: "no-store" });
  if (!response.ok) {
    const body = await parseResponseBody(response);
    const message =
      typeof body === "object" && body !== null && "detail" in body
        ? String((body as { detail: unknown }).detail)
        : `Request failed with status ${response.status}`;
    throw new ApiRequestError(message, response.status, body);
  }
  return (await parseResponseBody(response)) as T;
}

export async function fetchHealth(apiBase?: string): Promise<HealthResponse> {
  return requestJson<HealthResponse>("/healthz", { method: "GET" }, apiBase);
}

export async function seedDemoContext(apiBase?: string): Promise<DemoSeedResponse> {
  return requestJson<DemoSeedResponse>("/v1/dev/seed-demo", { method: "POST" }, apiBase);
}

export async function ingestRfq(input: {
  tenantId: string;
  customerName: string;
  file: File;
  sourceEmailId?: string;
  apiBase?: string;
}): Promise<RFQIngestResponse> {
  const formData = new FormData();
  formData.append("tenant_id", input.tenantId);
  formData.append("customer_name", input.customerName);
  formData.append("file", input.file);
  if (input.sourceEmailId && input.sourceEmailId.trim().length > 0) {
    formData.append("source_email_id", input.sourceEmailId.trim());
  }
  return requestJson<RFQIngestResponse>(
    "/v1/rfqs/ingest",
    {
      method: "POST",
      body: formData,
    },
    input.apiBase
  );
}

export async function analyzeRfq(rfqId: string, apiBase?: string): Promise<RFQAnalyzeResponse> {
  return requestJson<RFQAnalyzeResponse>(`/v1/rfqs/${rfqId}/analyze`, { method: "POST" }, apiBase);
}

export async function createQuoteDraft(input: {
  rfqId: string;
  marginPct: number;
  leadTimeDays: number;
  apiBase?: string;
}): Promise<QuoteDraftResponse> {
  return requestJson<QuoteDraftResponse>(
    "/v1/quotes/draft",
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        rfq_id: input.rfqId,
        margin_pct: input.marginPct,
        lead_time_days: input.leadTimeDays,
        items: [],
      }),
    },
    input.apiBase
  );
}

export async function submitQuoteApproval(input: {
  quoteId: string;
  tenantId: string;
  requestedBy: string;
  assignedTo?: string;
  apiBase?: string;
}): Promise<ApprovalTaskResponse> {
  return requestJson<ApprovalTaskResponse>(
    `/v1/quotes/${input.quoteId}/submit-approval`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        tenant_id: input.tenantId,
        module: "quotes",
        entity_type: "quote_draft",
        entity_id: input.quoteId,
        requested_by: input.requestedBy,
        assigned_to: input.assignedTo && input.assignedTo.trim().length > 0 ? input.assignedTo : input.requestedBy,
      }),
    },
    input.apiBase
  );
}

export async function decideApproval(input: {
  approvalId: string;
  decidedBy: string;
  note?: string;
  decision?: "approve" | "reject";
  apiBase?: string;
}): Promise<ApprovalTaskResponse> {
  return requestJson<ApprovalTaskResponse>(
    `/v1/approvals/${input.approvalId}/decide`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        decided_by: input.decidedBy,
        decision: input.decision ?? "approve",
        note: input.note ?? "Approved from web UI.",
      }),
    },
    input.apiBase
  );
}

export async function getQuoteDraft(quoteId: string, apiBase?: string): Promise<QuoteDraftResponse> {
  return requestJson<QuoteDraftResponse>(`/v1/quotes/${quoteId}`, { method: "GET" }, apiBase);
}
