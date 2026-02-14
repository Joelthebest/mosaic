type MetricCardProps = {
  label: string;
  value: string;
  hint: string;
};

export function MetricCard({ label, value, hint }: MetricCardProps) {
  return (
    <article className="card">
      <div>{label}</div>
      <div className="metric-value">{value}</div>
      <div className="module-footnote">{hint}</div>
    </article>
  );
}

