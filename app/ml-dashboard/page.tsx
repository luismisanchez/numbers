"use client"

import { useEffect, useState, useCallback } from "react"
import { BarChart3, Database, AlertCircle } from "lucide-react"
import PredictionCard from "./components/PredictionCard"
import TrainingProgress from "./components/TrainingProgress"
import StatsSection from "./components/StatsSection"
import ProvenanceBlock from "./components/ProvenanceBlock"
import { fetchPrediction } from "@/lib/api/client"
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
    // Retry prediction now that training is done
    loadPrediction()
  }, [loadPrediction])

  const handleTrainingError = useCallback(
    (msg: string) => {
      setIsColdStart(false)
      setPredError(msg)
    },
    [],
  )

  return (
    <div className="min-h-screen bg-slate-950 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-indigo-950 via-slate-950 to-slate-950 p-4 md:p-8 font-sans text-slate-100">
      <div className="max-w-5xl mx-auto space-y-8">
        {/* Header */}
        <div className="text-center space-y-3">
          <div className="inline-flex items-center justify-center p-3 bg-indigo-500/20 text-indigo-400 rounded-2xl mb-1 ring-1 ring-indigo-500/50">
            <BarChart3 className="w-8 h-8" />
          </div>
          <h1 className="text-3xl md:text-4xl font-extrabold tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 to-purple-400">
            ML Dashboard
          </h1>
          <p className="text-slate-500 text-sm max-w-xl mx-auto">
            Predicción temporal del próximo sorteo basada en análisis
            walk-forward con Random Forest multi-output.
          </p>
        </div>

        {/* Cold Start: Training Progress */}
        {isColdStart && (
          <TrainingProgress
            onComplete={handleTrainingComplete}
            onError={handleTrainingError}
          />
        )}

        {/* Prediction Card */}
        {!isColdStart && (
          <PredictionCard
            data={prediction}
            loading={predLoading}
            error={predError}
            onRefresh={loadPrediction}
          />
        )}

        {/* Stats + Provenance (loaded in background) */}
        <div className="grid md:grid-cols-2 gap-6">
          <StatsSection />
          <ProvenanceBlock />
        </div>

        {/* Footer */}
        <div className="text-center pt-4 pb-8">
          <p className="text-[10px] text-slate-700">
            EuroDreams ML Dashboard · Datos actualizados desde Google Sheets
          </p>
        </div>
      </div>
    </div>
  )
}
