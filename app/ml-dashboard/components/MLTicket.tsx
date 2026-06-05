"use client"

import { Sparkles, AlertCircle } from "lucide-react"
import type { PredictionResponse } from "@/types/api"

interface MLTicketProps {
  prediction: PredictionResponse | null
  loading: boolean
  error: string | null
  onRefresh: () => void
}

export default function MLTicket({
  prediction,
  loading,
  error,
  onRefresh,
}: MLTicketProps) {
  // Loading state
  if (loading) {
    return (
      <div className="bg-white rounded-3xl p-6 shadow-2xl shadow-indigo-500/10 ring-1 ring-slate-200/50 min-h-[400px] flex items-center justify-center">
        <div className="flex flex-col items-center gap-3">
          <div className="w-8 h-8 border-2 border-pink-500 border-t-transparent rounded-full animate-spin" />
          <p className="text-slate-400 text-sm animate-pulse">
            Cargando predicción...
          </p>
        </div>
      </div>
    )
  }

  // Error state
  if (error) {
    return (
      <div className="bg-white rounded-3xl p-6 shadow-2xl shadow-indigo-500/10 ring-1 ring-slate-200/50">
        <div className="flex flex-col items-center gap-4 py-12 text-center">
          <AlertCircle className="w-10 h-10 text-rose-400" />
          <p className="text-rose-500 font-bold">Error al cargar la predicción</p>
          <p className="text-slate-400 text-sm">{error}</p>
          <button
            onClick={onRefresh}
            className="px-5 py-2 bg-rose-500/20 border border-rose-500/30 rounded-xl text-rose-500 text-sm font-bold hover:bg-rose-500/30 transition-all"
          >
            Reintentar
          </button>
        </div>
      </div>
    )
  }

  if (!prediction) return null

  const { prediction: items, dream } = prediction
  const combo = items[0] // top prediction

  return (
    <div className="bg-white rounded-3xl p-6 shadow-2xl shadow-indigo-500/10 ring-1 ring-slate-200/50 relative overflow-hidden">
      {/* Gradient bar at top */}
      <div className="absolute top-0 left-0 w-full h-2 bg-gradient-to-r from-pink-500 to-purple-600" />

      {/* Title */}
      <div className="text-center mb-6">
        <h2 className="text-2xl font-black text-slate-800 uppercase tracking-wider">
          EuroDreams
        </h2>
        <p className="text-slate-500 text-sm font-medium">
          Predicción ML del próximo sorteo
        </p>
      </div>

      {/* Main number grid (1-40) */}
      <div className="bg-slate-50 p-4 rounded-2xl border border-slate-100 mb-6">
        <div className="grid grid-cols-5 gap-2 md:gap-3">
          {Array.from({ length: 40 }, (_, i) => i + 1).map((n) => {
            const isSelected = combo.numbers.includes(n)
            return (
              <div
                key={n}
                className={`
                  aspect-square flex items-center justify-center rounded-lg
                  font-bold text-lg transition-all duration-300
                  ${
                    isSelected
                      ? "bg-gradient-to-br from-pink-500 to-purple-600 text-white shadow-md shadow-pink-500/30 scale-110 ring-2 ring-white"
                      : "bg-white text-slate-400 border border-slate-200 shadow-sm"
                  }
                `}
              >
                {n}
              </div>
            )
          })}
        </div>
      </div>

      {/* Dream number section */}
      <div className="bg-amber-50/50 p-4 rounded-2xl border border-amber-100 text-center relative overflow-hidden">
        <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-amber-300 to-amber-500" />
        <h3 className="text-amber-700 font-bold mb-3 flex items-center justify-center gap-2">
          <Sparkles className="w-4 h-4" /> Número Sueño
        </h3>
        <div className="flex flex-col items-center gap-3">
          <div className="flex gap-4">
            {[1, 2, 3].map((n) => (
              <div
                key={`dream-${n}`}
                className={`
                  w-12 h-12 rounded-full flex items-center justify-center
                  font-bold text-xl transition-all duration-300 border-2
                  ${
                    dream.number === n
                      ? "bg-amber-400 border-amber-400 text-slate-900 shadow-lg shadow-amber-400/40 scale-110"
                      : "bg-white border-amber-200 text-amber-600"
                  }
                `}
              >
                {n}
              </div>
            ))}
          </div>
          <div className="flex gap-4">
            {[4, 5].map((n) => (
              <div
                key={`dream-${n}`}
                className={`
                  w-12 h-12 rounded-full flex items-center justify-center
                  font-bold text-xl transition-all duration-300 border-2
                  ${
                    dream.number === n
                      ? "bg-amber-400 border-amber-400 text-slate-900 shadow-lg shadow-amber-400/40 scale-110"
                      : "bg-white border-amber-200 text-amber-600"
                  }
                `}
              >
                {n}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
