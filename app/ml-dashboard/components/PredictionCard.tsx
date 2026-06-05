"use client"

import {
  Sparkles,
  BarChart3,
  TrendingUp,
  TrendingDown,
  Minus,
  AlertCircle,
} from "lucide-react"
import type { PredictionResponse, WalkForwardReportResponse } from "@/types/api"

interface PredictionCardProps {
  data: PredictionResponse | null
  loading: boolean
  error: string | null
  onRefresh: () => void
}

function StatBadge({ label, value, unit, good }: {
  label: string
  value: string | number
  unit?: string
  good?: boolean | null
}) {
  const color = good === true
    ? "text-emerald-400"
    : good === false
      ? "text-rose-400"
      : "text-slate-300"
  const bg = good === true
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

function ImprovementIcon({ value }: { value: number }) {
  if (value > 0.01) return <TrendingUp className="w-4 h-4 text-emerald-400" />
  if (value < -0.01) return <TrendingDown className="w-4 h-4 text-rose-400" />
  return <Minus className="w-4 h-4 text-slate-400" />
}

export default function PredictionCard({
  data,
  loading,
  error,
  onRefresh,
}: PredictionCardProps) {
  if (loading) {
    return (
      <div className="bg-slate-900/50 border border-slate-700 backdrop-blur-sm rounded-3xl p-8">
        <div className="flex flex-col items-center justify-center gap-4 py-12">
          <div className="w-8 h-8 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin" />
          <p className="text-slate-400 text-sm animate-pulse">
            Cargando predicción...
          </p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="bg-slate-900/50 border border-rose-500/30 backdrop-blur-sm rounded-3xl p-8">
        <div className="flex flex-col items-center gap-4 py-8 text-center">
          <AlertCircle className="w-10 h-10 text-rose-400" />
          <div>
            <p className="text-rose-400 font-bold mb-1">
              Error al cargar la predicción
            </p>
            <p className="text-slate-500 text-sm">{error}</p>
          </div>
          <button
            onClick={onRefresh}
            className="px-5 py-2 bg-rose-500/20 border border-rose-500/30 rounded-xl text-rose-400 text-sm font-bold hover:bg-rose-500/30 transition-all"
          >
            Reintentar
          </button>
        </div>
      </div>
    )
  }

  if (!data) return null

  const { prediction, dream, report, disclaimer } = data
  const combo = prediction[0]
  const isGood = report.improvement > 0

  return (
    <div className="bg-slate-900/50 border border-slate-700 backdrop-blur-sm rounded-3xl p-6 md:p-8 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-indigo-500/20 rounded-xl text-indigo-400">
            <Sparkles className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-xl font-black text-white">
              Predicción Temporal
            </h2>
            <p className="text-xs text-slate-500">
              Basada en {report.n_draws} sorteos de entrenamiento
            </p>
          </div>
        </div>
        <button
          onClick={onRefresh}
          className="px-4 py-2 bg-indigo-500/20 border border-indigo-500/30 rounded-xl text-indigo-400 text-xs font-bold hover:bg-indigo-500/30 transition-all"
        >
          Obtener nueva predicción
        </button>
      </div>

      {/* Number Grid */}
      <div>
        <div className="grid grid-cols-5 gap-2 md:gap-3">
          {Array.from({ length: 40 }, (_, i) => i + 1).map((n) => {
            const isSelected = combo.numbers.includes(n)
            const idx = combo.numbers.indexOf(n)
            const conf = idx >= 0 ? combo.confidence[idx] : 0
            return (
              <div
                key={n}
                className={`
                  aspect-square flex flex-col items-center justify-center
                  rounded-lg font-bold text-sm md:text-base
                  transition-all duration-300
                  ${
                    isSelected
                      ? "bg-gradient-to-br from-indigo-500 to-purple-600 text-white shadow-md shadow-indigo-500/30 scale-110 ring-2 ring-white/50"
                      : "bg-slate-800/50 text-slate-500 border border-slate-700/50"
                  }
                `}
              >
                <span>{n}</span>
                {isSelected && (
                  <span className="text-[8px] opacity-80 leading-none">
                    {Math.round(conf * 100)}%
                  </span>
                )}
              </div>
            )
          })}
        </div>
      </div>

      {/* Dream Number */}
      <div className="bg-amber-500/10 border border-amber-500/20 rounded-2xl p-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Sparkles className="w-5 h-5 text-amber-400" />
          <span className="text-amber-300 font-bold">Número Sueño</span>
        </div>
        <div className="flex items-center gap-3">
          {[1, 2, 3, 4, 5].map((n) => (
            <div
              key={n}
              className={`
                w-10 h-10 rounded-full flex items-center justify-center
                font-bold text-lg transition-all duration-300 border-2
                ${
                  dream.number === n
                    ? "bg-amber-400 border-amber-400 text-slate-900 shadow-lg shadow-amber-400/40 scale-110"
                    : "bg-slate-800 border-slate-600 text-slate-500"
                }
              `}
            >
              {n}
            </div>
          ))}
        </div>
      </div>

      {/* Walk-Forward Metrics */}
      <div>
        <div className="flex items-center gap-2 mb-3">
          <BarChart3 className="w-4 h-4 text-indigo-400" />
          <h3 className="text-xs font-bold uppercase tracking-widest text-slate-400">
            Métricas Walk-Forward
          </h3>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          <StatBadge
            label="Aciertos medios"
            value={report.mean_hits.toFixed(2)}
            unit="/6"
            good={report.mean_hits > report.baseline_mean_hits}
          />
          <StatBadge
            label="Baseline"
            value={report.baseline_mean_hits.toFixed(2)}
            unit="/6"
          />
          <StatBadge
            label="Mejora"
            value={(report.improvement * 100).toFixed(1)}
            unit="%"
            good={isGood}
          />
          <StatBadge
            label="Error (MAE)"
            value={report.mae.toFixed(1)}
            good={report.mae < 10}
          />
        </div>
      </div>

      {/* Disclaimer */}
      <div className="bg-amber-500/5 border border-amber-500/10 rounded-xl p-4">
        <p className="text-[11px] text-amber-400/70 leading-relaxed text-center">
          ⚠️ {disclaimer}
        </p>
      </div>
    </div>
  )
}
