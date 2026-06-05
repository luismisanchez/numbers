"use client"

import { useEffect, useState } from "react"
import { BarChart3, TrendingUp, TrendingDown, AlertCircle } from "lucide-react"
import { fetchStats } from "@/lib/api/client"
import type { StatsResponse } from "@/types/api"

export default function StatsSection() {
  const [data, setData] = useState<StatsResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    fetchStats()
      .then((res) => {
        if (!cancelled) {
          setData(res)
          setLoading(false)
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Error al cargar estadísticas")
          setLoading(false)
        }
      })
    return () => { cancelled = true }
  }, [])

  if (loading) {
    return (
      <div className="bg-slate-900/50 border border-slate-700 backdrop-blur-sm rounded-3xl p-6">
        <div className="flex items-center justify-center py-12">
          <div className="w-6 h-6 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin" />
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="bg-slate-900/50 border border-rose-500/30 backdrop-blur-sm rounded-3xl p-6">
        <div className="flex flex-col items-center gap-3 py-8 text-center">
          <AlertCircle className="w-8 h-8 text-rose-400" />
          <p className="text-rose-400 text-sm font-medium">
            No se pudieron cargar las estadísticas
          </p>
        </div>
      </div>
    )
  }

  if (!data) return null

  return (
    <div className="bg-slate-900/50 border border-slate-700 backdrop-blur-sm rounded-3xl p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center gap-3">
        <div className="p-2 bg-emerald-500/20 rounded-xl text-emerald-400">
          <BarChart3 className="w-5 h-5" />
        </div>
        <div>
          <h3 className="text-sm font-bold text-white">Estadísticas</h3>
          <p className="text-[10px] text-slate-500">
            {data.total_draws} sorteos · {data.date_range.first} — {data.date_range.last}
          </p>
        </div>
      </div>

      {/* Hot Numbers */}
      <div>
        <div className="flex items-center gap-2 mb-3">
          <TrendingUp className="w-4 h-4 text-emerald-400" />
          <h4 className="text-[10px] font-bold uppercase tracking-widest text-emerald-400">
            Números Calientes
          </h4>
        </div>
        <div className="space-y-1.5">
          {data.hot_numbers.slice(0, 10).map((item) => (
            <div
              key={item.number}
              className="flex items-center justify-between px-3 py-2 bg-slate-800/30 rounded-lg"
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
        <div className="flex items-center gap-2 mb-3">
          <TrendingDown className="w-4 h-4 text-rose-400" />
          <h4 className="text-[10px] font-bold uppercase tracking-widest text-rose-400">
            Números Fríos
          </h4>
        </div>
        <div className="space-y-1.5">
          {data.cold_numbers.slice(0, 10).map((item) => (
            <div
              key={item.number}
              className="flex items-center justify-between px-3 py-2 bg-slate-800/30 rounded-lg"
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
        <div className="flex items-center gap-2 mb-3">
          <BarChart3 className="w-4 h-4 text-amber-400" />
          <h4 className="text-[10px] font-bold uppercase tracking-widest text-amber-400">
            Frecuencia Número Sueño
          </h4>
        </div>
        <div className="grid grid-cols-5 gap-2">
          {data.dream_frequencies.map((item) => (
            <div
              key={item.dream}
              className="flex flex-col items-center p-3 bg-slate-800/30 rounded-xl"
            >
              <span className="text-lg font-black text-amber-400">
                {item.dream}
              </span>
              <span className="text-[10px] text-slate-500 font-mono mt-1">
                {item.pct}%
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
