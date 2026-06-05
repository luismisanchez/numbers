"use client"

import { Loader2, AlertCircle, RefreshCw } from "lucide-react"
import type { TrainingStatusResponse } from "@/types/api"
import { useEffect, useRef, useState } from "react"
import { fetchTrainingStatus } from "@/lib/api/client"

const POLL_INTERVAL = 3000
const MAX_ATTEMPTS = 40

interface TrainingProgressProps {
  onComplete: () => void
  onError: (msg: string) => void
}

export default function TrainingProgress({
  onComplete,
  onError,
}: TrainingProgressProps) {
  const [status, setStatus] = useState<TrainingStatusResponse | null>(null)
  const [attempts, setAttempts] = useState(0)
  const [hasError, setHasError] = useState(false)
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null)

  useEffect(() => {
    intervalRef.current = setInterval(async () => {
      try {
        const state = await fetchTrainingStatus()
        setStatus(state)
        setAttempts((a) => a + 1)

        if (state.status === "complete") {
          clearInterval(intervalRef.current!)
          onComplete()
        } else if (state.status === "error") {
          clearInterval(intervalRef.current!)
          setHasError(true)
          onError(state.detail ?? "Error durante el entrenamiento")
        }
      } catch {
        setAttempts((a) => a + 1)
      }
    }, POLL_INTERVAL)

    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current)
    }
  }, [onComplete, onError])

  // Timeout after max attempts
  useEffect(() => {
    if (attempts >= MAX_ATTEMPTS && !hasError) {
      clearInterval(intervalRef.current!)
      onError("El entrenamiento está tomando más tiempo del esperado. Intenta de nuevo.")
    }
  }, [attempts, hasError, onError])

  const pct = status
    ? Math.min(Math.round((status.progress / Math.max(status.total, 1)) * 100), 99)
    : 0

  if (hasError) {
    return (
      <div className="bg-slate-900/50 border border-rose-500/30 backdrop-blur-sm rounded-3xl p-8">
        <div className="flex flex-col items-center gap-4 py-8 text-center">
          <AlertCircle className="w-10 h-10 text-rose-400" />
          <div>
            <p className="text-rose-400 font-bold mb-1">
              Error en el entrenamiento
            </p>
            <p className="text-slate-500 text-sm">
              {status?.detail ?? "No se pudo entrenar el modelo."}
            </p>
          </div>
          <button
            onClick={() => window.location.reload()}
            className="flex items-center gap-2 px-5 py-2 bg-rose-500/20 border border-rose-500/30 rounded-xl text-rose-400 text-sm font-bold hover:bg-rose-500/30 transition-all"
          >
            <RefreshCw className="w-4 h-4" />
            Reintentar
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="bg-slate-900/50 border border-indigo-500/30 backdrop-blur-sm rounded-3xl p-8">
      <div className="flex flex-col items-center gap-6 py-8">
        <div className="relative">
          <Loader2 className="w-12 h-12 text-indigo-400 animate-spin" />
          <div className="absolute inset-0 bg-indigo-500/10 rounded-full blur-xl animate-pulse" />
        </div>

        <div className="text-center space-y-2">
          <p className="text-white font-bold text-lg">
            Entrenando modelo...
          </p>
          <p className="text-slate-500 text-sm">
            {status
              ? `Procesando sorteo ${status.progress} de ${status.total}`
              : "Iniciando entrenamiento"}
          </p>
        </div>

        {/* Progress bar */}
        <div className="w-full max-w-md">
          <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-indigo-500 to-purple-500 rounded-full transition-all duration-500 ease-out"
              style={{ width: `${pct}%` }}
            />
          </div>
          <div className="flex justify-between mt-2 text-[10px] text-slate-600 font-mono">
            <span>{pct}%</span>
            <span>{attempts}/{MAX_ATTEMPTS} polls</span>
          </div>
        </div>

        <p className="text-xs text-slate-600 text-center max-w-sm">
          El modelo temporal se está entrenando por primera vez o con datos
          nuevos. Esto puede tomar hasta 2 minutos.
        </p>
      </div>
    </div>
  )
}
