import { apiRequest } from "@/lib/api"
import { normalizeFreshnessPercent } from "@/lib/freshness"

import type { HistoryRow, Recommendation } from "@/data/demo"
import {
  loadLocalAnalysisSnapshot,
  loadLocalRecommendationHistory,
  mergeHistoryRows,
} from "@/lib/recommendationHistory"
import { createEmptyAnalysisResult } from "@/services/analysisState"
import type { AnalysisResult } from "@/types/decision"

type RecommendationHistoryApi = {
  id: number
  produce_batch_id: number
  recommended_price: string
  recommended_time_start: string
  recommended_time_end: string
  recommended_market_id: number
  expected_revenue: string | null
  created_at: string
  crop_name: string | null
  market_name: string | null
  quantity_kg: string | null
}

export async function fetchRecommendationHistory(): Promise<HistoryRow[]> {
  let apiRows: HistoryRow[] = []
  try {
    const rows = await apiRequest<RecommendationHistoryApi[]>("/api/v1/recommendations", {
      auth: true,
    })
    apiRows = rows.map((row) => ({
      id: String(row.id),
      date: row.created_at,
      crop: row.crop_name ?? `Batch #${row.produce_batch_id}`,
      quantityKg: row.quantity_kg ? Number(row.quantity_kg) : 0,
      recommendedPricePerKg: Number(row.recommended_price),
      recommendedMarket: row.market_name ?? `Market #${row.recommended_market_id}`,
      sellingTime: new Date(row.recommended_time_start).toLocaleString(),
      status: "Viewed",
    }))
  } catch {
    /* show local dashboard history when API unavailable or logged out */
  }
  return mergeHistoryRows(apiRows, loadLocalRecommendationHistory())
}

export async function fetchRecommendationById(id: string): Promise<Recommendation | undefined> {
  if (id.startsWith("local-")) {
    const local = loadLocalRecommendationHistory().find((r) => r.id === id.replace("local-", ""))
    if (!local) return undefined
    return {
      id: local.id,
      produceId: "",
      crop: local.crop,
      quantityKg: local.quantityKg,
      recommendedPricePerKg: local.recommendedPricePerKg,
      bestSellingTimeLabel: local.sellingTime,
      bestSellingTimeDetail: local.sellingTime,
      bestMarket: local.recommendedMarket,
      expectedRevenue: 0,
      expectedDemandKg: 0,
      expectedUnsoldKg: 0,
      spoilageRisk: "Low",
      freshnessPercent: 0,
      confidencePercent: 0,
      explanationFactors: [],
      date: local.date.slice(0, 10),
      status: "Viewed",
    }
  }

  try {
    const row = await apiRequest<{
      id: number
      produce_batch_id: number
      recommended_price: string
      recommended_time_start: string
      recommended_time_end: string
      recommended_market_id: number
      expected_revenue: string | null
      spoilage_risk: string | null
      freshness_score: string | null
      confidence: string | null
      reason: string | null
      created_at: string
    }>(`/api/v1/recommendations/${id}`, { auth: true })
    return {
      id: String(row.id),
      produceId: String(row.produce_batch_id),
      crop: `Batch #${row.produce_batch_id}`,
      quantityKg: 0,
      recommendedPricePerKg: Number(row.recommended_price),
      bestSellingTimeLabel: new Date(row.recommended_time_start).toLocaleDateString(),
      bestSellingTimeDetail: `${new Date(row.recommended_time_start).toLocaleString()} – ${new Date(row.recommended_time_end).toLocaleString()}`,
      bestMarket: `Market #${row.recommended_market_id}`,
      expectedRevenue: Number(row.expected_revenue ?? 0),
      expectedDemandKg: 0,
      expectedUnsoldKg: 0,
      spoilageRisk:
        row.spoilage_risk === "high"
          ? "High"
          : row.spoilage_risk === "medium"
            ? "Medium"
            : "Low",
      freshnessPercent: Number(row.freshness_score ?? 0),
      confidencePercent: Number(row.confidence ?? 0) * 100,
      explanationFactors: row.reason ? [row.reason] : [],
      date: row.created_at.slice(0, 10),
      status: "Viewed",
    }
  } catch {
    return undefined
  }
}

function recommendationToAnalysis(rec: Recommendation): AnalysisResult {
  const pricePerQuintal = rec.recommendedPricePerKg * 100
  const base = createEmptyAnalysisResult({
    crop: rec.crop.split(" (")[0] ?? rec.crop,
    quantityKg: rec.quantityKg,
  })
  return {
    ...base,
    analyzedAt: rec.date,
    recommendation: {
      action: "Sell",
      sellingWindow: rec.bestSellingTimeLabel,
      market: rec.bestMarket,
      targetPricePerQuintal: pricePerQuintal,
      expectedRevenue: rec.expectedRevenue,
      confidence: rec.confidencePercent,
      primaryReason: rec.explanationFactors[0] ?? "Saved batch recommendation",
    },
    sellingWindow: {
      recommendedLabel: rec.bestSellingTimeLabel,
      timeline: [],
      reason: rec.bestSellingTimeDetail,
    },
    revenue: {
      ...base.revenue,
      quantityKg: rec.quantityKg,
      recommendedPricePerQuintal: pricePerQuintal,
      grossRevenue: rec.expectedRevenue,
      netRevenue: rec.expectedRevenue,
    },
    spoilage: {
      ...base.spoilage,
      status: "success",
      riskLevel: rec.spoilageRisk,
    },
    freshness: {
      ...base.freshness,
      status: "success",
      score: normalizeFreshnessPercent(rec.freshnessPercent),
      label:
        rec.freshnessPercent > 0
          ? `${normalizeFreshnessPercent(rec.freshnessPercent)}%`
          : "From batch",
      assessment: "From saved batch recommendation",
      isDemo: false,
    },
    confidence: {
      overall: rec.confidencePercent,
      price: rec.confidencePercent,
      marketActivity: rec.confidencePercent,
      freshness: rec.freshnessPercent,
      spoilage: 50,
      isIllustrative: false,
    },
    explanation: rec.explanationFactors.map((text) => ({
      category: "Recommendation",
      text,
    })),
    combinedDecision: rec.explanationFactors.join(" ") || rec.bestMarket,
  }
}

export async function fetchRecommendationAnalysis(id: string): Promise<AnalysisResult | null> {
  if (id.startsWith("local-")) {
    const requestId = id.slice("local-".length)
    const snapshot = loadLocalAnalysisSnapshot(requestId)
    if (snapshot) return snapshot
    const rec = await fetchRecommendationById(id)
    return rec ? recommendationToAnalysis(rec) : null
  }

  const rec = await fetchRecommendationById(id)
  return rec ? recommendationToAnalysis(rec) : null
}
