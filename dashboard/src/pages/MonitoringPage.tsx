import { useEffect, useState } from "react";
import { generateRecommendation, getMetrics, listRecommendations, reviewRecommendation } from "../api/client";
import { MetricsPanel } from "../components/MetricsPanel";
import { RecommendationPanel } from "../components/RecommendationPanel";
import type { MetricsSummary, Recommendation } from "../types/api";

export function MonitoringPage() {
  const [metrics, setMetrics] = useState<MetricsSummary | null>(null);
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);

  async function refresh() {
    setMetrics(await getMetrics("1h"));
    setRecommendations(await listRecommendations());
  }

  useEffect(() => { void refresh(); }, []);

  async function createRecommendation() {
    await generateRecommendation();
    await refresh();
  }

  async function review(id: string, decision: "approved" | "dismissed" | "follow_up") {
    await reviewRecommendation(id, decision);
    await refresh();
  }

  return (
    <main>
      {metrics && <MetricsPanel summary={metrics} />}
      <button type="button" onClick={createRecommendation}>Generate recommendation</button>
      {recommendations.map((item) => (
        <RecommendationPanel key={item.id} recommendation={item} onReview={(decision) => review(item.id, decision)} />
      ))}
    </main>
  );
}
