import { formatFreshnessLabel, normalizeFreshnessPercent } from "@/lib/freshness"

import {
  saveLocalAnalysisSnapshot,
  saveLocalRecommendation,
} from "@/lib/recommendationHistory"
import type { RecommendResponse } from "@/services/recommend"
import type { AnalysisResult, FarmerInput, FreshnessResult, SpoilageResult } from "@/types/decision"
import { requestRecommendation } from "@/services/recommend"

function storageAvailable(storage: string): boolean {
  return storage.toLowerCase().includes("cold") || storage.toLowerCase().includes("room")
}

function transportAvailable(transport: string): boolean {
  return !transport.toLowerCase().includes("not available")
}

function mapSpoilageResult(response: RecommendResponse): SpoilageResult {
  const assessment = response.spoilage_assessment
  if (!assessment) {
    return {
      status: "idle",
      probability: 0,
      riskLevel: "Low",
      factors: [],
    }
  }
  if (assessment.status === "ok" && assessment.spoilage_probability != null) {
    const risk = assessment.risk_level ?? "low"
    const riskLevel =
      risk === "high" ? "High" : risk === "medium" ? "Medium" : "Low"
    return {
      status: "success",
      probability: Math.round(assessment.spoilage_probability * 1000) / 10,
      riskLevel,
      factors: response.warnings.filter((w) => !w.includes("Light and CO")),
    }
  }
  const message =
    assessment.detail ??
    assessment.error ??
    "Spoilage model could not run for this request."
  return {
    status: "unavailable",
    probability: 0,
    riskLevel: "Low",
    factors: response.warnings,
    errorMessage: message,
  }
}

function mapRecommendToAnalysis(input: FarmerInput, response: Awaited<ReturnType<typeof requestRecommendation>>): AnalysisResult {
  const rec = response.recommendation
  const pricePerQuintal = rec?.predicted_price_inr_per_quintal ?? 0

  return {

    input,
    recommendation: {
      action: "sell_at_recommended_time",
      sellingWindow: rec
        ? `${new Date(rec.selling_window.start).toLocaleString()} – ${new Date(rec.selling_window.end).toLocaleTimeString()}`
        : "N/A",
      market: rec?.market.market ?? "No recommendation",
      targetPricePerQuintal: pricePerQuintal,
      expectedRevenue: rec?.net_payout_inr ?? 0,
      confidence: rec?.confidence ?? 0,
      primaryReason: response.explanation[0] ?? "Based on predicted price and transport cost.",
    },
    price: {
      status: rec ? "success" : "error",
      currentPricePerQuintal: pricePerQuintal,
      predictedPricePerQuintal: pricePerQuintal,
      priceRangeMin: pricePerQuintal * 0.9,
      priceRangeMax: pricePerQuintal * 1.1,
      changePercent: 0,
      confidence: rec?.confidence ?? 0,
      trend: "Stable",
      chartData: [],
    },
    demand: {
      status: rec ? "success" : "error",
      currentArrivalsTonnes: rec?.predicted_arrivals_tonnes ?? 0,
      predictedArrivalsTonnes: rec?.predicted_arrivals_tonnes ?? 0,
      changePercent: 0,
      interpretation: "Predicted next-day mandi arrivals",
      chartData: [],
    },
    freshness: rec?.freshness
      ? {
          status: "success",
          label: formatFreshnessLabel(rec.freshness.state),
          score: normalizeFreshnessPercent(rec.freshness.confidence),
          assessment: `Detected as ${formatFreshnessLabel(rec.freshness.state)}`,
          isDemo: false,
        }
      : {
          status: "idle",
          label: "Not assessed",
          score: 0,
          assessment: "Upload an image to assess freshness",
          isDemo: false,
        },
    spoilage: mapSpoilageResult(response),
    sellingWindow: {
      recommendedLabel: rec
        ? `${new Date(rec.selling_window.start).toLocaleDateString()} ${new Date(rec.selling_window.start).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}`
        : "N/A",
      timeline: [],
      reason: response.explanation[0] ?? "",
    },
    markets: [
      ...(rec
        ? [{
            id: String(rec.market.market_id),
            name: rec.market.market,
            status: "recommended" as const,
            pricePerQuintal: rec.predicted_price_inr_per_quintal,
            expectedRevenue: rec.net_payout_inr,
            distanceKm: rec.distance_km,
            riskLevel: (rec.spoilage?.risk?.charAt(0).toUpperCase() + (rec.spoilage?.risk?.slice(1) ?? "")) as "Low" | "Medium" | "High" || "Low",
          }]
        : []),
      ...response.alternatives.map((alt, i) => ({
        id: `alt-${i}`,
        name: alt.market,
        status: "alternative" as const,
        pricePerQuintal: alt.predicted_price_inr_per_kg * 100,
        expectedRevenue: alt.net_payout_inr,
        distanceKm: alt.distance_km,
        riskLevel: (alt.risk_level?.charAt(0).toUpperCase() + (alt.risk_level?.slice(1) ?? "")) as "Low" | "Medium" | "High" || "Low",
      })),
    ],
    revenue: {
      quantityKg: input.quantityKg,
      recommendedPricePerQuintal: pricePerQuintal,
      grossRevenue: rec?.gross_revenue_inr ?? 0,
      transportCost: rec?.transport_cost_inr ?? 0,
      netRevenue: rec?.net_payout_inr ?? 0,
      waitOptions: [],
    },
    confidence: {
      overall: rec?.confidence ?? 0,
      price: rec?.confidence ?? 0,
      marketActivity: rec?.confidence ?? 0,
      freshness: rec?.freshness?.confidence ?? 0,
      spoilage: rec?.spoilage ? 1 - rec.spoilage.probability : 0,
      isIllustrative: false,
    },
    explanation: response.explanation.map((text, i) => ({
      category: i === 0 ? "Primary" : "Supporting",
      text,
    })),
    combinedDecision: response.explanation.join(" "),
    analyzedAt: new Date().toISOString(),
    isDemo: false,
  }
}

export async function analyzeViaApi(input: FarmerInput): Promise<AnalysisResult> {
  const lat = input.latitude ?? 12.9716
  const lon = input.longitude ?? 77.5946

  const response = await requestRecommendation({
    crop: input.crop,
    variety: input.variety,
    quantity_kg: input.quantityKg,
    harvest_datetime: new Date(input.harvestDate).toISOString(),
    latitude: lat,
    longitude: lon,
    minimum_price_inr_per_kg: input.minPricePerQuintal / 100,
    storage_available: storageAvailable(input.storage),
    transport_available: transportAvailable(input.transport),
  })

  const analysis = mapRecommendToAnalysis(input, response)

  if (response.request_id && response.recommendation) {
    saveLocalAnalysisSnapshot(response.request_id, analysis)
    saveLocalRecommendation({
      id: response.request_id,
      requestId: response.request_id,
      source: "dashboard",
      date: analysis.analyzedAt,
      crop: `${input.crop} (${input.variety})`,
      quantityKg: input.quantityKg,
      recommendedPricePerKg: response.recommendation.predicted_price_inr_per_kg,
      recommendedMarket: response.recommendation.market.market,
      sellingTime: analysis.recommendation.sellingWindow,
      status: "Viewed",
    })
  }

  return analysis
}

export async function analyzeFreshnessViaApi(file: File): Promise<FreshnessResult> {
  const formData = new FormData()
  formData.append("image", file)

  const response = await fetch("/api/v1/predict/freshness", {
    method: "POST",
    body: formData,
  })

  if (!response.ok) {
    const detail = await response.json().catch(() => ({}))
    throw new Error(detail.detail ?? "Freshness analysis failed")
  }

  const data = await response.json()
  const confidence = Number(data.confidence ?? 0)
  const score = normalizeFreshnessPercent(confidence)
  const displayLabel = formatFreshnessLabel(data.freshness_state ?? data.class_name ?? "")

  return {
    status: data.status === "ok" ? "success" : "error",
    label: displayLabel,
    score,
    assessment: `Detected: ${data.class_name} (${score.toFixed(1)}% confidence)`,
    isDemo: false,
    errorMessage: data.error,
  }
}
