import { DEFAULT_FARMER_INPUT } from "@/data/demoScenario"
import { analyzeFreshnessViaApi, analyzeViaApi } from "@/services/analysisApi"
import { createEmptyAnalysisResult } from "@/services/analysisState"
import { simulatePipelineProgress } from "@/services/demoData"

import type { AnalysisResult, FarmerInput, FreshnessResult, PipelineStage } from "@/types/decision"

export function getDefaultInput(): FarmerInput {
  return { ...DEFAULT_FARMER_INPUT }
}

export function getInitialAnalysisResult(): AnalysisResult {
  return createEmptyAnalysisResult()
}

export async function analyzeAndRecommend(
  input: FarmerInput,
  onPipelineUpdate?: (stages: PipelineStage[], message: string) => void,
): Promise<AnalysisResult> {
  if (onPipelineUpdate) {
    const [, analysis] = await Promise.all([
      simulatePipelineProgress(onPipelineUpdate),
      analyzeViaApi(input),
    ])
    return analysis
  }
  return analyzeViaApi(input)
}

export async function analyzeFreshnessImage(file: File): Promise<FreshnessResult> {
  return analyzeFreshnessViaApi(file)
}

export function getAnalysisByRecommendationId(_id: string): AnalysisResult {
  return createEmptyAnalysisResult()
}

const LAST_ANALYSIS_KEY = "agriprice:lastAnalysis"

export function getMarketInsights(input?: FarmerInput): AnalysisResult {
  try {
    const raw = sessionStorage.getItem(LAST_ANALYSIS_KEY)
    if (raw) {
      return JSON.parse(raw) as AnalysisResult
    }
  } catch {
    /* ignore */
  }
  return createEmptyAnalysisResult(input)
}
