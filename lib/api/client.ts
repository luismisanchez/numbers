// Typed fetch wrapper for EuroDreams ML API (FastAPI sidecar)
// All endpoints are proxied via next.config.ts rewrite: /api/py/* → http://127.0.0.1:8000/api/py/*

import type {
  PredictionResponse,
  PredictResult,
  TrainingStatusResponse,
  StatsResponse,
  ProvenanceResponse,
  HealthResponse,
  FeatureImportanceResponse,
} from "@/types/api"

const BASE = "/api/py"

class ApiError extends Error {
  constructor(
    message: string,
    public status?: number,
  ) {
    super(message)
    this.name = "ApiError"
  }
}

async function request<T>(url: string): Promise<T> {
  const res = await fetch(url)
  if (!res.ok && res.status !== 202) {
    throw new ApiError(
      `API error: ${res.status} ${res.statusText}`,
      res.status,
    )
  }
  return res.json() as Promise<T>
}

/**
 * Fetch prediction. Returns 202 (training) or 200 (ready).
 * Client must poll /training/status when status === "training".
 */
export async function fetchPrediction(
  method = "temporal",
  top = 1,
): Promise<PredictResult> {
  const params = new URLSearchParams({ method, top: String(top) })
  const res = await fetch(`${BASE}/predict?${params}`)

  if (res.status === 202) {
    const body = await res.json()
    return { status: "training", detail: body.detail ?? "Model is training" }
  }

  if (!res.ok) {
    throw new ApiError(`Predict error: ${res.status}`, res.status)
  }

  const data = (await res.json()) as PredictionResponse
  return { status: "ready", data }
}

/** Poll training progress during cold start. */
export async function fetchTrainingStatus(): Promise<TrainingStatusResponse> {
  return request<TrainingStatusResponse>(`${BASE}/training/status`)
}

/** Fetch historical statistics (hot/cold numbers, dream frequencies). */
export async function fetchStats(): Promise<StatsResponse> {
  return request<StatsResponse>(`${BASE}/stats`)
}

/** Fetch data provenance info. */
export async function fetchProvenance(): Promise<ProvenanceResponse> {
  return request<ProvenanceResponse>(`${BASE}/provenance`)
}

/** Fetch server health. */
export async function fetchHealth(): Promise<HealthResponse> {
  return request<HealthResponse>(`${BASE}/health`)
}

/** Force model retraining. Returns the 202 response with Location header. */
export async function fetchRetrain(): Promise<void> {
  const res = await fetch(`${BASE}/retrain`, { method: "POST" })
  if (res.status === 409) {
    throw new ApiError("El modelo ya se está entrenando", 409)
  }
  if (res.status !== 202) {
    throw new ApiError(`Retrain error: ${res.status}`, res.status)
  }
  // 202 Accepted — training started, poll /training/status
}

/** Fetch feature importances from the cached model. */
export async function fetchFeatureImportance(
  top = 15,
): Promise<FeatureImportanceResponse | null> {
  const res = await fetch(`${BASE}/feature-importance?top=${top}`)
  if (res.status === 202) {
    return null // model not cached yet
  }
  if (!res.ok) {
    throw new ApiError(
      `Feature importance error: ${res.status}`,
      res.status,
    )
  }
  return res.json() as Promise<FeatureImportanceResponse>
}
