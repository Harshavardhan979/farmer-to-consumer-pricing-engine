import { apiRequest } from "@/lib/api"
import type { PricePredictionRequest, PricePredictionResponse } from "@/types/api"

export function predictPrice(payload: PricePredictionRequest) {
  return apiRequest<PricePredictionResponse>("/api/v1/predictions/price", {
    method: "POST",
    body: payload,
    auth: true,
  })
}
