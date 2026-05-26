import { useEffect, useState } from "react";
import { getMetrics } from "../api/client";
import { MetricsPanel } from "../components/MetricsPanel";
import type { MetricsSummary } from "../types/api";

export function ImprovementPage() {
  const [summary, setSummary] = useState<MetricsSummary | null>(null);

  useEffect(() => {
    void getMetrics("7d").then(setSummary);
  }, []);

  return (
    <main>
      <h1>Continuous Improvement</h1>
      {summary && <MetricsPanel summary={summary} />}
      {summary?.recommendation_status_counts && (
        <section className="panel">
          <h2>Recommendation Decisions</h2>
          <dl>
            {Object.entries(summary.recommendation_status_counts).map(([status, count]) => (
              <div key={status}><dt>{status}</dt><dd>{count}</dd></div>
            ))}
          </dl>
        </section>
      )}
    </main>
  );
}
