import { MetricCard } from "@/components/metric-card";
import { ModuleCard } from "@/components/module-card";
import { QuotingFlow } from "@/components/quoting-flow";

const moduleCards = [
  {
    name: "Quoting",
    status: "In Progress" as const,
    summary: "Web UI now runs ingest, analysis, quote draft, and approval decisions end-to-end.",
    endpoint: "POST /v1/rfqs/ingest -> POST /v1/approvals/{id}/decide"
  },
  {
    name: "Inventory",
    status: "Scaffolded" as const,
    summary: "Inventory listing, forecast trigger, and stockout alert endpoint.",
    endpoint: "GET /v1/inventory/alerts"
  },
  {
    name: "Workflow",
    status: "Scaffolded" as const,
    summary: "Schedule recommendation generation and bottleneck visibility endpoint.",
    endpoint: "POST /v1/workflow/schedule/run"
  }
];

export default function Home() {
  return (
    <main className="page-shell">
      <div className="container">
        <section className="hero">
          <h1>Mosaic Manufacturing AI Platform</h1>
          <p>
            SME cloud SaaS baseline with module APIs, tenant-aware backend domain model, and operational dashboard
            shell.
          </p>
        </section>

        <section className="grid metrics-grid">
          <MetricCard label="Modules" value="3" hint="Quoting, Inventory, Workflow" />
          <MetricCard label="API Groups" value="8" hint="Health, RFQ, Quote, Inventory, Workflow, Approval, Chat, Audit" />
          <MetricCard label="Mode" value="HITL" hint="Human approval required for high-impact actions" />
          <MetricCard label="Deployment" value="Cloud" hint="Multi-tenant SaaS default path" />
        </section>

        <section className="grid modules-grid">
          {moduleCards.map((moduleCard) => (
            <ModuleCard
              key={moduleCard.name}
              name={moduleCard.name}
              status={moduleCard.status}
              summary={moduleCard.summary}
              endpoint={moduleCard.endpoint}
            />
          ))}
        </section>

        <section className="status-row">
          <span className="status-chip">Tenant isolation: modeled</span>
          <span className="status-chip">Audit events: active for quote actions</span>
          <span className="status-chip warn">Auth and external connectors pending</span>
        </section>

        <QuotingFlow />
      </div>
    </main>
  );
}
