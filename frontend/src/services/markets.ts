import { apiRequest } from "@/lib/api"
import { DEMO_NEARBY_MARKETS, DEMO_PRICE_HISTORY } from "@/data/demo"
import type { Market, MarketPrice } from "@/types/api"

export function getStates() {
  return apiRequest<string[]>("/api/v1/markets/states")
}

export function getDistricts(state: string) {
  const params = new URLSearchParams({ state })
  return apiRequest<string[]>(`/api/v1/markets/districts?${params.toString()}`)
}

export function getMarkets(filters: { state?: string; district?: string } = {}) {
  const params = new URLSearchParams({ is_active: "true" })
  if (filters.state) params.set("state", filters.state)
  if (filters.district) params.set("district", filters.district)
  return apiRequest<Market[]>(`/api/v1/markets?${params.toString()}`)
}

export function getMarketPrices(filters: { cropId?: number; marketId?: number }) {
  const params = new URLSearchParams()
  if (filters.cropId) params.set("crop_id", String(filters.cropId))
  if (filters.marketId) params.set("market_id", String(filters.marketId))
  const query = params.toString()
  return apiRequest<MarketPrice[]>(`/api/v1/market-prices${query ? `?${query}` : ""}`)
}

// Legacy demo helpers kept for pages not yet fully migrated.
export function getNearbyMarkets() {
  return DEMO_NEARBY_MARKETS
}

export function getPriceHistory() {
  return DEMO_PRICE_HISTORY
}
