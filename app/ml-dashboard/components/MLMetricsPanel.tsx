"use client"

import { useEffect, useState } from "react"
import {
  Sparkles,
  BarChart3,
  TrendingUp,
  TrendingDown,
  RotateCcw,
  Database,
  ExternalLink,
  Calendar,
  Code,
  AlertCircle,
} from "lucide-react"
import { fetchStats, fetchProvenance, fetchFeatureImportance } from "@/lib/api/client"
import FeatureImportanceChart from "./FeatureImportanceChart"
import type {
  PredictionResponse,
  StatsResponse,
  ProvenanceResponse,
  WalkForwardReportResponse,
  FeatureImportanceItem,
  HotColdItem,
  DreamFrequencyItem,
} from "@/types/api"

interface MLMetricsPanelProps {
  prediction: PredictionResponse | null
  onRefresh: () => void
  onRetrain: () => void
}

// ── Sub-components ──────────────────────────────────────────────

function StatBadge({
  label,
  value,
  unit,
  good,
}: {
  label: string
  value: string | number
  unit?: string
  good?: boolean | null
}) {
  const color =
    good === true
      ? "text-emerald-400"
      : good === false
        ? "text-rose-400"
        : "text-slate-300"
  const bg =
    good === true
      ? "bg-emerald-500/10 border-emerald-500/20"
      : good === false
        ? "bg-rose-500/10 border-rose-500/20"
        : "bg-slate-800/50 border-slate-700"

  return (
    <div className={`p-3 rounded-xl border ${bg}`}>
      <div className="text-[10px] uppercase font-bold text-slate-500 tracking-widest mb-1">
        {label}
      </div>
      <div className={`text-lg font-black ${color}`}>
        {value}
        {unit && <span className="text-xs text-slate-500 ml-1">{unit}</span>}
      </div>
    </div>
  )
}

function MetricsGrid({ report }: { report: WalkForwardReportResponse }) {
  const improvement = report.improvement * 100
  return (
    <div>
      <div className="flex items-center gap-2 mb-3">
        <BarChart3 className="w-4 h-4 text-indigo-400" />
        <h3 className="text-xs font-bold uppercase tracking-widest text-slate-400">
          Métricas Walk-Forward
        </h3>
      </div>
      <div className="grid grid-cols-2 gap-3">
        <StatBadge
          label="Aciertos medios"
          value={report.mean_hits.toFixed(2)}
          unit="/6"
          good={report.mean_hits > report.baseline_mean_hits}
        />
        <StatBadge
          label="Mejora"
          value={improvement.toFixed(1)}
          unit="%"
          good={improvement > 0}
        />
        <StatBadge
          label="Error (MAE)"
          value={report.mae.toFixed(1)}
          good={report.mae < 10}
        />
        <StatBadge
          label="Desv. estándar"
          value={report.std_hits.toFixed(2)}
          unit="/6"
        />
      </div>
    </div>
  )
}

function StatsContent({ stats }: { stats: StatsResponse }) {
  if (!stats) return null
  return (
    <div className="space-y-4">
      {/* Hot Numbers */}
      <div>
        <div className="flex items-center gap-2 mb-2">
          <TrendingUp className="w-4 h-4 text-emerald-400" />
          <h4 className="text-[10px] font-bold uppercase tracking-widest text-emerald-400">
            Números Calientes
          </h4>
        </div>
        <div className="space-y-1">
          {stats.hot_numbers.slice(0, 10).map((item: HotColdItem) => (
            <div
              key={item.number}
              className="flex items-center justify-between px-3 py-1.5 bg-slate-800/30 rounded-lg"
            >
              <span className="text-sm font-bold text-white">
                {String(item.number).padStart(2, "0")}
              </span>
              <span className="text-xs text-emerald-400 font-mono">
                {item.count}x ({item.pct}%)
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Cold Numbers */}
      <div>
        <div className="flex items-center gap-2 mb-2">
          <TrendingDown className="w-4 h-4 text-rose-400" />
          <h4 className="text-[10px] font-bold uppercase tracking-widest text-rose-400">
            Números Fríos
          </h4>
        </div>
        <div className="space-y-1">
          {stats.cold_numbers.slice(0, 10).map((item: HotColdItem) => (
            <div
              key={item.number}
              className="flex items-center justify-between px-3 py-1.5 bg-slate-800/30 rounded-lg"
            >
              <span className="text-sm font-bold text-white">
                {String(item.number).padStart(2, "0")}
              </span>
              <span className="text-xs text-rose-400 font-mono">
                {item.count}x ({item.pct}%)
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Dream Frequencies */}
      <div>
        <div className="flex items-center gap-2 mb-2">
          <BarChart3 className="w-4 h-4 text-amber-400" />
          <h4 className="text-[10px] font-bold uppercase tracking-widest text-amber-400">
            Frecuencia Número Sueño
          </h4>
        </div>
        <div className="grid grid-cols-5 gap-2">
          {stats.dream_frequencies.map((item: DreamFrequencyItem) => (
            <div
              key={item.dream}
              className="flex flex-col items-center p-2 bg-slate-800/30 rounded-xl"
            >
              <span className="text-lg font-black text-amber-400">
                {item.dream}
              </span>
              <span className="text-[10px] text-slate-500 font-mono">
                {item.pct}%
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

function ProvenanceContent({
  provenance,
}: {
  provenance: ProvenanceResponse
}) {
  if (!provenance) return null
  const shortUrl =
    provenance.source_url.length > 50
      ? provenance.source_url.slice(0, 50) + "..."
      : provenance.source_url

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-widest text-slate-500">
        <Database className="w-3 h-3" />
        <span>Procedencia de Datos</span>
      </div>
      <div className="space-y-2">
        <div className="flex items-center gap-2">
          <ExternalLink className="w-3 h-3 text-indigo-400 shrink-0" />
          <a
            href={provenance.source_url}
            target="_blank"
            rel="noopener noreferrer"
            className="text-xs text-indigo-400 hover:text-indigo-300 underline break-all"
          >
            {shortUrl}
          </a>
        </div>
        <div className="flex items-center gap-2">
          <Calendar className="w-3 h-3 text-slate-500 shrink-0" />
          <span className="text-xs text-slate-400 font-mono">
            {provenance.retrieved_at}
          </span>
        </div>
        <div className="flex items-center gap-2">
          <Code className="w-3 h-3 text-slate-500 shrink-0" />
          <span className="text-xs text-slate-400 font-mono">
            v{provenance.parser_version}
          </span>
        </div>
      </div>
    </div>
  )
}

// ── Main Component ──────────────────────────────────────────────

export default function MLMetricsPanel({
  prediction,
  onRefresh,
  onRetrain,
}: MLMetricsPanelProps) {
  // Stats & provenance loaded in background
  const [stats, setStats] = useState<StatsResponse | null>(null)
  const [statsLoading, setStatsLoading] = useState(true)
  const [statsError, setStatsError] = useState<string | null>(null)

  const [provenance, setProvenance] = useState<ProvenanceResponse | null>(null)
  const [provLoading, setProvLoading] = useState(true)
  const [provError, setProvError] = useState<string | null>(null)

  const [importanceFeatures, setImportanceFeatures] = useState<
    FeatureImportanceItem[] | null
  >(null)
  const [importanceLoading, setImportanceLoading] = useState(true)
  const [importanceError, setImportanceError] = useState<string | null>(null)

  useEffect(() => {
    fetchStats()
      .then((d) => { setStats(d); setStatsLoading(false) })
      .catch((e) => { setStatsError(e.message); setStatsLoading(false) })
    fetchProvenance()
      .then((d) => { setProvenance(d); setProvLoading(false) })
      .catch((e) => { setProvError(e.message); setProvLoading(false) })
    fetchFeatureImportance(15)
      .then((d) => { setImportanceFeatures(d?.features ?? null); setImportanceLoading(false) })
      .catch((e) => { setImportanceError(e.message); setImportanceLoading(false) })
  }, [])

  return (
    <div className="space-y-6">
      {/* Buttons row */}
      <div className="flex gap-3">
        {/* Gradient Button: Get prediction */}
        <button
          onClick={onRefresh}
          className="flex-1 relative group overflow-hidden rounded-2xl
            bg-gradient-to-r from-pink-500 via-purple-500 to-indigo-500 p-[2px]
            transition-all hover:scale-[1.02] active:scale-95"
        >
          <div className="absolute inset-0 bg-gradient-to-r from-pink-500 via-purple-500 to-indigo-500 opacity-0 group-hover:opacity-100 transition-opacity blur-xl" />
          <div className="relative flex items-center justify-center gap-3 bg-slate-900 rounded-xl px-6 py-5 transition-all group-hover:bg-opacity-0">
            <Sparkles className="w-6 h-6 text-white group-hover:animate-pulse" />
            <span className="text-lg font-bold text-white">
              Obtener nueva predicción
            </span>
          </div>
        </button>

        {/* Retrain button */}
        <button
          onClick={onRetrain}
          title="Forzar reentrenamiento del modelo"
          className="group rounded-2xl border border-slate-600/50 p-[2px]
            transition-all hover:scale-[1.02] active:scale-95 hover:border-indigo-500/50"
        >
          <div className="flex items-center justify-center gap-2 bg-slate-900 rounded-xl px-4 py-5 transition-all">
            <RotateCcw className="w-5 h-5 text-slate-400 group-hover:text-indigo-400 transition-colors" />
            <span className="text-sm font-bold text-slate-400 group-hover:text-indigo-400 transition-colors whitespace-nowrap">
              Reentrenar
            </span>
          </div>
        </button>
      </div>

      {/* Walk-Forward Metrics */}
      {prediction && (
        <div className="bg-slate-800/50 border border-slate-700 backdrop-blur-sm rounded-3xl p-6 space-y-4">
          <MetricsGrid report={prediction.report} />

          {/* Disclaimer */}
          <div className="bg-amber-500/5 border border-amber-500/10 rounded-xl p-4">
            <p className="text-[11px] text-amber-400/70 leading-relaxed text-center">
              ⚠️ {prediction.disclaimer}
            </p>
          </div>

          {/* Stats Section */}
          <div className="pt-4 border-t border-slate-700/50">
            {statsLoading ? (
              <div className="flex justify-center py-8">
                <div className="w-5 h-5 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin" />
              </div>
            ) : statsError ? (
              <div className="flex items-center gap-2 py-4 text-rose-400 text-xs">
                <AlertCircle className="w-4 h-4" />
                <span>No se pudieron cargar las estadísticas</span>
              </div>
            ) : stats ? (
              <StatsContent stats={stats} />
            ) : null}
          </div>

          {/* Provenance Section */}
          <div className="pt-4 border-t border-slate-700/50">
            {provLoading ? (
              <div className="flex justify-center py-8">
                <div className="w-5 h-5 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin" />
              </div>
            ) : provError ? (
              <div className="flex items-center gap-2 py-4 text-rose-400 text-xs">
                <AlertCircle className="w-4 h-4" />
                <span>No se pudo cargar la procedencia</span>
              </div>
            ) : provenance ? (
              <ProvenanceContent provenance={provenance} />
            ) : null}
          </div>

          {/* Feature Importance Section */}
          <div className="pt-4 border-t border-slate-700/50">
            <FeatureImportanceChart
              features={importanceFeatures ?? []}
              loading={importanceLoading}
              error={importanceError}
            />
          </div>
        </div>
      )}

      {/* When no prediction yet (loading), show skeleton */}
      {!prediction && (
        <div className="bg-slate-800/50 border border-slate-700 backdrop-blur-sm rounded-3xl p-6 space-y-4">
          {/* Skeleton metrics */}
          <div className="space-y-3">
            <div className="h-4 w-32 bg-slate-700/50 rounded animate-pulse" />
            <div className="grid grid-cols-2 gap-3">
              <div className="h-16 bg-slate-700/30 rounded-xl animate-pulse" />
              <div className="h-16 bg-slate-700/30 rounded-xl animate-pulse" />
              <div className="h-16 bg-slate-700/30 rounded-xl animate-pulse" />
              <div className="h-16 bg-slate-700/30 rounded-xl animate-pulse" />
            </div>
          </div>
          {/* Skeleton disclaimer */}
          <div className="h-12 bg-slate-700/20 rounded-xl animate-pulse" />
        </div>
      )}
    </div>
  )
}
