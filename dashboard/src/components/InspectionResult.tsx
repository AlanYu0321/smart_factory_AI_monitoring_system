import type { InspectionResult as InspectionResultType } from "../types/api";

interface Props {
  result: InspectionResultType;
  onReview?: (decision: "approved" | "dismissed") => void;
}

export function InspectionResult({ result, onReview }: Props) {
  const confidence = Math.round(result.confidence * 100);
  return (
    <article className="panel inspection-result">
      <header>
        <h2>{result.product_id}</h2>
        <span className={`status ${result.classification}`}>{result.classification}</span>
      </header>
      <dl>
        <div><dt>Confidence</dt><dd>{confidence}%</dd></div>
        <div><dt>Processing</dt><dd>{result.processing_time_ms} ms</dd></div>
        <div><dt>Review</dt><dd>{result.review_state}</dd></div>
      </dl>
      {result.rationale && <p>{result.rationale}</p>}
      {result.defect_location && <pre>{JSON.stringify(result.defect_location, null, 2)}</pre>}
      {onReview && result.review_state !== "approved" && (
        <div className="actions">
          <button type="button" onClick={() => onReview("approved")}>Approve</button>
          <button type="button" onClick={() => onReview("dismissed")}>Dismiss</button>
        </div>
      )}
    </article>
  );
}
