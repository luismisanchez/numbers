"use client"

import { useEffect, useState } from "react"
import { Database, ExternalLink, AlertCircle, Calendar, Code } from "lucide-react"
import { fetchProvenance } from "@/lib/api/client"
import type { ProvenanceResponse } from "@/types/api"

export default function ProvenanceBlock() {
  const [data, setData] = useState<ProvenanceResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    fetchProvenance()
      .then((res) => {
        if (!cancelled) {
          setData(res)
          setLoading(false)
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Error al cargar procedencia")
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
            No se pudo cargar la información de procedencia
          </p>
        </div>
      </div>
    )
  }

  if (!data) return null

  const shortUrl = data.source_url.length > 50
    ? data.source_url.slice(0, 50) + "..."
    : data.source_url

  return (
    <div className="bg-slate-900/50 border border-slate-700 backdrop-blur-sm rounded-3xl p-6 space-y-5">
      {/* Header */}
      <div className="flex items-center gap-3">
        <div className="p-2 bg-cyan-500/20 rounded-xl text-cyan-400">
          <Database className="w-5 h-5" />
        </div>
        <h3 className="text-sm font-bold text-white">Procedencia de Datos</h3>
      </div>

      {/* Source URL */}
      <div className="space-y-2">
        <div className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-widest text-slate-500">
          <ExternalLink className="w-3 h-3" />
          <span>Fuente</span>
        </div>
        <a
          href={data.source_url}
          target="_blank"
          rel="noopener noreferrer"
          className="block text-xs text-indigo-400 hover:text-indigo-300 underline break-all"
        >
          {shortUrl}
        </a>
      </div>

      {/* Retrieved At */}
      <div className="space-y-2">
        <div className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-widest text-slate-500">
          <Calendar className="w-3 h-3" />
          <span>Fecha de descarga</span>
        </div>
        <p className="text-sm text-slate-300 font-mono">
          {data.retrieved_at}
        </p>
      </div>

      {/* Parser Version */}
      <div className="space-y-2">
        <div className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-widest text-slate-500">
          <Code className="w-3 h-3" />
          <span>Versión del parser</span>
        </div>
        <p className="text-sm text-slate-300 font-mono">
          v{data.parser_version}
        </p>
      </div>

      {/* Integrity note */}
      <div className="bg-cyan-500/5 border border-cyan-500/10 rounded-xl p-3">
        <p className="text-[10px] text-cyan-400/60 leading-relaxed">
          Los datos se obtienen de Google Sheets y se almacenan en SQLite local.
          Cada descarga registra su procedencia (Principio VI de la constitución del proyecto).
        </p>
      </div>
    </div>
  )
}
