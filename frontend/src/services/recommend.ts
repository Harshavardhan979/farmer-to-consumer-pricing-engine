import { apiRequest } from "@/lib/api"

export type RecommendRequest = {
  crop: string
  variety: string
  quantity_kg: number
  harvest_datetime: string
  latitude: number
  longitude: number
  minimum_price_inr_per_kg: number
  storage_available: boolean
  transport_available: boolean
}

export type RecommendResponse = {
  request_id: string
  recommendation: {
    market: {
      market: string
      state: string | null
      district: string | null
      market_id: number
    }
    selling_window: { start: string; end: string }
    predicted_price_inr_per_quintal: number
    predicted_price_inr_per_kg: number
    quantity_kg: number
    gross_revenue_inr: number
    transport_cost_inr: number
    net_payout_inr: number
    predicted_arrivals_tonnes: number
    distance_km: number
    travel_time_minutes: number
    confidence: number
    freshness: { state: string; confidence: number } | null
    spoilage: { probability: number; risk: string } | null
    score: number
  } | null
  alternatives: Array<{
    market: string
    state: string | null
    district: string | null
    predicted_price_inr_per_kg: number
    distance_km: number
    transport_cost_inr: number
    net_payout_inr: number
    risk_level: string | null
    score: number
  }>
  explanation: string[]
  data_sources: Array<Record<string, unknown>>
  warnings: string[]
  spoilage_assessment?: {
    status: string
    spoilage_probability?: number | null
    risk_level?: string | null
    error?: string | null
    detail?: string | null
  } | null
}

export async function requestRecommendation(
  payload: RecommendRequest,
): Promise<RecommendResponse> {
  return apiRequest<RecommendResponse>("/api/v1/recommend", {
    method: "POST",
    body: payload,
  })
}
