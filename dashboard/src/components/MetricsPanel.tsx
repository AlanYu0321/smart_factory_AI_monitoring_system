import type { MetricsSummary } from "../types/api";

interface Props {
  summary: MetricsSummary;
}

export function MetricsPanel({ summary }: Props) {
  return (
    <section className="panel metrics-panel">
      <h2>Operational Metrics</h2>
      <dl>
        <div><dt>Defect rate</dt><dd>{Math.round(summary.defect_rate * 100)}%</dd></div>
        <div><dt>Processing time</dt><dd>{summary.average_processing_time_ms} ms</dd></div>
        <div><dt>Throughput</dt><dd>{summary.throughput}</dd></div>
        <div><dt>Review workload</dt><dd>{summary.review_workload}</dd></div>
      </dl>
      {summary.anomalies.length > 0 && (
        <ul>
          {summary.anomalies.map((anomaly) => <li key={anomaly}>{anomaly}</li>)}
        </ul>
      )}
    </section>
  );
}
