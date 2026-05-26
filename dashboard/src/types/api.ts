export type Role = "operator" | "supervisor" | "quality_engineer" | "manager";
export type ReviewState = "pending" | "review_needed" | "approved" | "dismissed";
export type RecommendationStatus = "review_needed" | "approved" | "dismissed" | "follow_up";

export interface LoginResponse {
  access_token: string;
  token_type: "bearer";
  role: Role;
}

export interface InspectionResult {
  id: string;
  classification: "normal" | "defective" | "review_needed";
  confidence: number;
  processing_time_ms: number;
  product_id: string;
  production_status: string;
  captured_at: string;
  review_state: ReviewState;
  created_at: string;
  image_path: string;
  defect_location?: Record<string, unknown> | null;
  model_version?: string | null;
  rationale?: string | null;
}

export interface MetricsSummary {
  window_start: string;
  window_end: string;
  defect_rate: number;
  average_processing_time_ms: number;
  throughput: number;
  review_workload: number;
  anomalies: string[];
  recommendation_status_counts?: Record<string, number>;
}

export interface Recommendation {
  id: string;
  title: string;
  message: string;
  affected_metric: string;
  likely_cause?: string | null;
  suggested_action: string;
  confidence: number;
  priority: "low" | "medium" | "high";
  status: RecommendationStatus;
  created_at: string;
  feedback?: string | null;
}
