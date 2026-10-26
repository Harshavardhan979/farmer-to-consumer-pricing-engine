import { useCallback, useState } from "react"

import {
  analyzeAndRecommend,
  analyzeFreshnessImage,
  getDefaultInput,
  getInitialAnalysisResult,
} from "@/services/aiService"
import { createInitialPipelineStages } from "@/services/demoData"
import type { AnalysisResult, FarmerInput, PipelineStage } from "@/types/decision"

export function useDecisionAnalysis() {
  const [input, setInput] = useState<FarmerInput>(getDefaultInput())
  const [result, setResult] = useState<AnalysisResult>(getInitialAnalysisResult())
  const [pipelineStages, setPipelineStages] = useState<PipelineStage[]>(createInitialPipelineStages())
  const [pipelineMessage, setPipelineMessage] = useState<string>("")
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const runAnalysis = useCallback(async (nextInput?: FarmerInput) => {
    const payload = nextInput ?? input
    setInput(payload)
    setIsAnalyzing(true)
    setError(null)
    setPipelineStages(createInitialPipelineStages())

    try {
      const analysis = await analyzeAndRecommend(payload, (stages, message) => {
        setPipelineStages(stages)
        setPipelineMessage(message)
      })
      setResult(analysis)
      try {
        sessionStorage.setItem("agriprice:lastAnalysis", JSON.stringify(analysis))
      } catch {
        /* ignore quota errors */
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Analysis failed")
    } finally {
      setIsAnalyzing(false)
      setPipelineMessage("")
    }
  }, [input])

  const analyzeFreshness = useCallback(async (file: File) => {
    try {
      const freshness = await analyzeFreshnessImage(file)
      setResult((current) => ({
        ...current,
        freshness,
      }))
      return freshness
    } catch (err) {
      const message = err instanceof Error ? err.message : "Freshness analysis failed"
      setResult((current) => ({
        ...current,
        freshness: {
          ...current.freshness,
          status: "error",
          errorMessage: message,
        },
      }))
      return null
    }
  }, [])

  const updateInput = useCallback((patch: Partial<FarmerInput>) => {
    setInput((current) => ({ ...current, ...patch }))
  }, [])

  return {
    input,
    result,
    pipelineStages,
    pipelineMessage,
    isAnalyzing,
    error,
    runAnalysis,
    analyzeFreshness,
    updateInput,
    setInput,
  }
}

export type DecisionAnalysisState = ReturnType<typeof useDecisionAnalysis>
