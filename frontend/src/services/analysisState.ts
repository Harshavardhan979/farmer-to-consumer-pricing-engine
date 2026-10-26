import { DEFAULT_FARMER_INPUT } from "@/data/demoScenario"
import type { AnalysisResult, FarmerInput } from "@/types/decision"

export function createEmptyAnalysisResult(input: Partial<FarmerInput> = {}): AnalysisResult {
  const merged: FarmerInput = { ...DEFAULT_FARMER_INPUT, ...input }

  return {
    input: merged,
    isDemo: false,
    analyzedAt: "",
    recommendation: {
      action: "Run analysis",
      sellingWindow: "—",
      market: "—",
      targetPricePerQuintal: 0,
      expectedRevenue: 0,
      confidence: 0,
      primaryReason: "Complete the wizard and run a recommendation to see results.",
    },
    price: {
      status: "idle",
      currentPricePerQuintal: 0,
      predictedPricePerQuintal: 0,
      priceRangeMin: 0,
      priceRangeMax: 0,
      changePercent: 0,
      confidence: 0,
      trend: "Stable",
      chartData: [],
    },
    demand: {
      status: "idle",
      currentArrivalsTonnes: 0,
      predictedArrivalsTonnes: 0,
      changePercent: 0,
      interpretation: "Run analysis to load market activity forecast.",
      chartData: [],
    },
    freshness: {
      status: "idle",
      label: "—",
      score: 0,
      assessment: "Upload a crop image to assess freshness.",
      isDemo: false,
    },
    spoilage: {
      status: "idle",
      probability: 0,
      riskLevel: "Low",
      factors: [],
    },
    sellingWindow: {
      recommendedLabel: "—",
      timeline: [],
      reason: "",
    },
    markets: [],
    revenue: {
      quantityKg: merged.quantityKg,
      recommendedPricePerQuintal: 0,
      grossRevenue: 0,
      transportCost: 0,
      netRevenue: 0,
      waitOptions: [],
    },
    confidence: {
      overall: 0,
      price: 0,
      marketActivity: 0,
      freshness: 0,
      spoilage: 0,
      isIllustrative: false,
    },
    explanation: [],
    combinedDecision: "",
  }
}
