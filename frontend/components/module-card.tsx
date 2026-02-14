type ModuleCardProps = {
  name: string;
  status: "Scaffolded" | "In Progress";
  summary: string;
  endpoint: string;
};

export function ModuleCard({ name, status, summary, endpoint }: ModuleCardProps) {
  return (
    <article className="card module-card">
      <span className="module-tag">{status}</span>
      <h3>{name}</h3>
      <p>{summary}</p>
      <div className="module-footnote">Primary endpoint: {endpoint}</div>
    </article>
  );
}

