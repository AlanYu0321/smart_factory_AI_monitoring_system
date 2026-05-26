import type { Recommendation } from "../types/api";

interface Props {
  recommendation: Recommendation;
  onReview?: (decision: "approved" | "dismissed" | "follow_up") => void;
}

export function RecommendationPanel({ recommendation, onReview }: Props) {
  return (
    <article className="panel recommendation-panel">
      <header>
        <h2>{recommendation.title}</h2>
        <span>{recommendation.priority}</span>
      </header>
      <p>{recommendation.message}</p>
      <dl>
        <div><dt>Metric</dt><dd>{recommendation.affected_metric}</dd></div>
        <div><dt>Confidence</dt><dd>{Math.round(recommendation.confidence * 100)}%</dd></div>
        <div><dt>Status</dt><dd>{recommendation.status}</dd></div>
      </dl>
      {recommendation.likely_cause && <p>{recommendation.likely_cause}</p>}
      <p>{recommendation.suggested_action}</p>
      {onReview && recommendation.status === "review_needed" && (
        <div className="actions">
          <button type="button" onClick={() => onReview("approved")}>Approve</button>
          <button type="button" onClick={() => onReview("dismissed")}>Dismiss</button>
          <button type="button" onClick={() => onReview("follow_up")}>Follow up</button>
        </div>
      )}
    </article>
  );
}
