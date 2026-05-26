import type { InspectionResult, LoginResponse, MetricsSummary, Recommendation } from "../types/api";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

let accessToken: string | null = null;

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers);
  if (accessToken) {
    headers.set("Authorization", `Bearer ${accessToken}`);
  }
  const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed with ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export async function login(username: string, password: string): Promise<LoginResponse> {
  const result = await request<LoginResponse>("/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  accessToken = result.access_token;
  return result;
}

export async function submitInspection(form: FormData): Promise<InspectionResult> {
  return request<InspectionResult>("/inspections", { method: "POST", body: form });
}

export async function listInspections(): Promise<InspectionResult[]> {
  return request<InspectionResult[]>("/inspections");
}

export async function reviewInspection(id: string, decision: string, feedback?: string): Promise<InspectionResult> {
  return request<InspectionResult>(`/inspections/${id}/review`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ decision, feedback }),
  });
}

export async function getMetrics(window = "1h"): Promise<MetricsSummary> {
  return request<MetricsSummary>(`/metrics/summary?window=${encodeURIComponent(window)}`);
}

export async function generateRecommendation(): Promise<Recommendation> {
  return request<Recommendation>("/recommendations", { method: "POST" });
}

export async function listRecommendations(status?: string): Promise<Recommendation[]> {
  const query = status ? `?status=${encodeURIComponent(status)}` : "";
  return request<Recommendation[]>(`/recommendations${query}`);
}

export async function reviewRecommendation(id: string, decision: string, feedback?: string): Promise<Recommendation> {
  return request<Recommendation>(`/recommendations/${id}/review`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ decision, feedback }),
  });
}
