"use client"

import { BarChart3, AlertCircle } from "lucide-react"
import type { FeatureImportanceItem } from "@/types/api"

interface FeatureImportanceChartProps {
  features: FeatureImportanceItem[]
  loading: boolean
  error: string | null
}

const CATEGORY_COLORS: Record<string, string> = {
  gaps: "bg-blue-400",
  frecuencias: "bg-emerald-400",
  meta: "bg-amber-400",
  frankenstein: "bg-pink-400",
}

const CATEGORY_LABELS: Record<string, string> = {
  gaps: "Gaps entre apariciones",
  frecuencias: "Frecuencias históricas",
  meta: "Autocorrelación / índice",
  frankenstein: "Reglas Frankenstein",
}

export default function FeatureImportanceChart({
  features,
  loading,
  error,
}: FeatureImportanceChartProps) {
  if (loading) {
    return (
      <div className="flex justify-center py-8">
        <div className="w-5 h-5 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex items-center gap-2 py-4 text-rose-400 text-xs">
        <AlertCircle className="w-4 h-4" />
        <span>{error}</span>
      </div>
    )
  }

  if (!features || features.length === 0) return null

  const maxImportance = features[0].importance

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2">
        <BarChart3 className="w-4 h-4 text-indigo-400" />
        <h3 className="text-xs font-bold uppercase tracking-widest text-slate-400">
          Importancia de Features (top {features.length})
        </h3>
      </div>

      {/* Legend */}
      <div className="flex flex-wrap gap-3">
        {Object.entries(CATEGORY_LABELS).map(([cat, label]) => (
          <div key={cat} className="flex items-center gap-1.5 text-[10px] text-slate-500">
            <div className={`w-2.5 h-2.5 rounded-full ${CATEGORY_COLORS[cat]}`} />
            <span>{label}</span>
          </div>
        ))}
      </div>

      {/* Bars */}
      <div className="space-y-1.5">
        {features.map((f) => (
          <div key={f.name} className="flex items-center gap-3">
            <span className="text-xs text-slate-400 w-24 shrink-0 truncate font-mono" title={f.name}>
              {f.name}
            </span>
            <div className="flex-1 h-5 bg-slate-800/50 rounded-full overflow-hidden">
              <div
                className={`h-full rounded-full transition-all duration-500 ${
                  CATEGORY_COLORS[f.category] ?? "bg-slate-500"
                }`}
                style={{ width: `${(f.importance / maxImportance) * 100}%` }}
              />
            </div>
            <span className="text-xs text-slate-500 w-14 text-right font-mono">
              {(f.importance * 100).toFixed(2)}%
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}
