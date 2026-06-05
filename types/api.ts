// API types for EuroDreams FastAPI sidecar
// Generated from OpenAPI schema + manual sync with contracts/api.md

export interface PredictionItem {
  numbers: number[]
  confidence: number[]
}

export interface DreamResponse {
  number: number
  confidence: number
}

export interface WalkForwardReportResponse {
  mean_hits: number
  std_hits: number
  baseline_mean_hits: number
  improvement: number
  mae: number
  dist_distance: number
  n_draws: number
}

export interface ProvenanceResponse {
  source_url: string
  retrieved_at: string
  parser_version: string
}

export interface PredictionResponse {
  prediction: PredictionItem[]
  dream: DreamResponse
  report: WalkForwardReportResponse
  provenance: ProvenanceResponse
  disclaimer: string
}

export type TrainingStatus = "idle" | "training" | "complete" | "error"

export interface TrainingStatusResponse {
  status: TrainingStatus
  progress: number
  total: number
  result: PredictionResponse | null
  detail: string | null
}

export interface HealthResponse {
  status: string
  model_cached: boolean
  draws: number
  training_status: string
}

export interface HotColdItem {
  number: number
  count: number
  pct: number
}

export interface DreamFrequencyItem {
  dream: number
  count: number
  pct: number
}

export interface StatsResponse {
  total_draws: number
  date_range: { first: string; last: string }
  hot_numbers: HotColdItem[]
  cold_numbers: HotColdItem[]
  dream_frequencies: DreamFrequencyItem[]
}

// Union type for predict endpoint responses
export type PredictResult =
  | { status: "ready"; data: PredictionResponse }
  | { status: "training"; detail: string }

// ── Feature Importance Types ────────────────────────────────────

export interface FeatureImportanceItem {
  name: string
  importance: number
  category: "gaps" | "frecuencias" | "meta" | "frankenstein"
}

export interface FeatureImportanceResponse {
  features: FeatureImportanceItem[]
  n_features: number
  model_type: string
  n_estimators: number
}
