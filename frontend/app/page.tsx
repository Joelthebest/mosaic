import { MetricCard } from "@/components/metric-card";
import { ModuleCard } from "@/components/module-card";

const moduleCards = [
  {
    name: "Quoting",
    status: "Scaffolded" as const,
    summary: "RFQ ingest, AI draft quote generation, and approval submission endpoint.",
    endpoint: "POST /v1/quotes/draft"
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
          <span className="status-chip">Audit events: scaffolded</span>
          <span className="status-chip warn">Connectors and persistence logic pending</span>
        </section>
      </div>
    </main>
  );
}

