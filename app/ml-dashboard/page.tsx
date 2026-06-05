"use client"

import { useEffect, useState, useCallback } from "react"
import { BarChart3 } from "lucide-react"
import MLTicket from "./components/MLTicket"
import MLTrainingOverlay from "./components/MLTrainingOverlay"
import MLMetricsPanel from "./components/MLMetricsPanel"
import { fetchPrediction, fetchRetrain } from "@/lib/api/client"
import type { PredictionResponse } from "@/types/api"

export default function MLDashboardPage() {
  const [prediction, setPrediction] = useState<PredictionResponse | null>(null)
  const [predLoading, setPredLoading] = useState(true)
  const [predError, setPredError] = useState<string | null>(null)
  const [isColdStart, setIsColdStart] = useState(false)

  const loadPrediction = useCallback(async () => {
    setPredLoading(true)
    setPredError(null)
    setIsColdStart(false)

    try {
      const result = await fetchPrediction("temporal", 1)

      if (result.status === "training") {
        setIsColdStart(true)
        setPredLoading(false)
      } else {
        setPrediction(result.data)
        setPredLoading(false)
      }
    } catch (err) {
      setPredError(
        err instanceof Error ? err.message : "Error desconocido",
      )
      setPredLoading(false)
    }
  }, [])

  useEffect(() => {
    loadPrediction()
  }, [loadPrediction])

  const handleTrainingComplete = useCallback(() => {
    loadPrediction()
  }, [loadPrediction])

  const handleTrainingError = useCallback(
    (msg: string) => {
      setIsColdStart(false)
      setPredError(msg)
    },
    [],
  )

  const handleRetrain = useCallback(async () => {
    try {
      await fetchRetrain()
      // Training started — enter cold start flow
      setIsColdStart(true)
      setPrediction(null)
      setPredError(null)
    } catch (err) {
      // If already training (409), just enter cold start flow
      if (err instanceof Error && err.message.includes("ya se está entrenando")) {
        setIsColdStart(true)
        setPredError(null)
      } else {
        setPredError(
          err instanceof Error ? err.message : "Error al reentrenar",
        )
      }
    }
  }, [])

  return (
    <div className="min-h-screen bg-slate-900 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-indigo-900 via-slate-900 to-slate-900 p-4 md:p-8 font-sans text-slate-100">
      <div className="max-w-5xl mx-auto space-y-8">
        {/* Header */}
        <div className="text-center space-y-4">
          <div className="inline-flex items-center justify-center p-3 bg-pink-500/20 text-pink-400 rounded-2xl mb-2 ring-1 ring-pink-500/50">
            <BarChart3 className="w-8 h-8" />
          </div>
          <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-pink-400 to-indigo-400">
            ML Dashboard
          </h1>
          <p className="text-slate-400 max-w-2xl mx-auto text-lg">
            Predicción temporal del próximo sorteo basada en análisis
            walk-forward con Random Forest multi-output.
          </p>
        </div>

        {/* Two-column layout */}
        <div className="grid md:grid-cols-12 gap-8 items-start">
          {/* Left column: Ticket or Training Overlay */}
          <div className="md:col-span-5">
            {isColdStart ? (
              <MLTrainingOverlay
                onComplete={handleTrainingComplete}
                onError={handleTrainingError}
              />
            ) : (
              <MLTicket
                prediction={prediction}
                loading={predLoading}
                error={predError}
                onRefresh={loadPrediction}
              />
            )}
          </div>

          {/* Right column: Metrics + Stats + Provenance */}
          <div className="md:col-span-7">
            <MLMetricsPanel
              prediction={prediction}
              onRefresh={loadPrediction}
              onRetrain={handleRetrain}
            />
          </div>
        </div>

        {/* Footer */}
        <div className="text-center pt-4 pb-8">
          <p className="text-[10px] text-slate-600">
            EuroDreams ML Dashboard · Datos actualizados desde Google Sheets
          </p>
        </div>
      </div>
    </div>
  )
}
