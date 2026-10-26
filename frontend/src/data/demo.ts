/**
 * Local demo/mock data for UI development only.
 * Primary scenario values are derived from demoScenario.ts.
 * TODO: Replace with FastAPI responses.
 */

import { buildDemoAnalysisResult } from "@/data/demoScenario"
import { quintalToKgPerQuintal } from "@/lib/calculations"

export type SpoilageRisk = "Low" | "Medium" | "High"

export type CropOption = {
  value: string
  label: string
}

export type LocationOption = {
  value: string
  label: string
}

export type ProduceBatch = {
  id: string
  crop: string
  cropCode?: string
  quantityKg: number
  harvestDate: string
  harvestAgeDays: number
  freshnessPercent: number
  estimatedShelfLifeDays: number
  spoilageRisk: SpoilageRisk
  storage: string
  location: string
}

export type NearbyMarket = {
  id: string
  name: string
  currentPricePerKg: number
  distanceKm: number
  expectedNetProfit: number
  trend: "Up" | "Down" | "Stable"
}

export type Recommendation = {
  id: string
  produceId: string
  crop: string
  quantityKg: number
  recommendedPricePerKg: number
  bestSellingTimeLabel: string
  bestSellingTimeDetail: string
  bestMarket: string
  expectedRevenue: number
  expectedDemandKg: number
  expectedUnsoldKg: number
  spoilageRisk: SpoilageRisk
  freshnessPercent: number
  confidencePercent: number
  explanationFactors: string[]
  date: string
  status: "Pending" | "Viewed"
}

export type HistoryRow = {
  id: string
  date: string
  crop: string
  quantityKg: number
  recommendedPricePerKg: number
  recommendedMarket: string
  sellingTime: string
  status: "Pending" | "Viewed"
}

export type PriceHistoryPoint = {
  date: string
  price: number
}

export type FreshnessHistoryPoint = {
  date: string
  freshness: number
}

export type SaleRecord = {
  id: string
  date: string
  market: string
  quantityKg: number
  pricePerKg: number
}

export const DEMO_CROPS: CropOption[] = [
  { value: "tomato", label: "Tomato" },
  { value: "onion", label: "Onion" },
  { value: "potato", label: "Potato" },
]

export const DEMO_LOCATIONS: LocationOption[] = [
  { value: "bengaluru", label: "Bengaluru" },
  { value: "ramanagara", label: "Ramanagara" },
  { value: "mysuru", label: "Mysuru" },
]

export const DEMO_STORAGE_OPTIONS = [
  { value: "open", label: "Open" },
  { value: "room", label: "Room Storage" },
  { value: "cold", label: "Cold Storage" },
] as const

export const DEMO_USER = {
  name: "Demo Farmer",
  mobile: "9876543210",
  location: "kolar",
  preferredMarket: "Kolar APMC",
}

const scenario = buildDemoAnalysisResult()

export const DEMO_DASHBOARD = {
  currentMarketPricePerKg: quintalToKgPerQuintal(scenario.price.currentPricePerQuintal),
  aiRecommendedPricePerKg: quintalToKgPerQuintal(scenario.price.predictedPricePerQuintal),
  bestSellingTimeLabel: scenario.recommendation.sellingWindow,
  bestSellingTimeDetail: scenario.sellingWindow.recommendedLabel,
  freshnessPercent: scenario.freshness.score,
  spoilageRisk: scenario.spoilage.riskLevel as SpoilageRisk,
  confidencePercent: scenario.confidence.overall,
}

export const DEMO_PRODUCE: ProduceBatch[] = [
  {
    id: "produce-tomato",
    crop: scenario.input.crop,
    quantityKg: scenario.input.quantityKg,
    harvestDate: scenario.input.harvestDate,
    harvestAgeDays: 0,
    freshnessPercent: scenario.freshness.score,
    estimatedShelfLifeDays: 3,
    spoilageRisk: scenario.spoilage.riskLevel,
    storage: scenario.input.storage,
    location: scenario.input.location,
  },
  {
    id: "produce-onion",
    crop: "Onion",
    quantityKg: 300,
    harvestDate: "2026-09-02",
    harvestAgeDays: 4,
    freshnessPercent: 92,
    estimatedShelfLifeDays: 8,
    spoilageRisk: "Low",
    storage: "Room Storage",
    location: "Bengaluru",
  },
  {
    id: "produce-potato",
    crop: "Potato",
    quantityKg: 200,
    harvestDate: "2026-08-28",
    harvestAgeDays: 9,
    freshnessPercent: 78,
    estimatedShelfLifeDays: 5,
    spoilageRisk: "Medium",
    storage: "Open",
    location: "Bengaluru",
  },
]

export const DEMO_NEARBY_MARKETS: NearbyMarket[] = scenario.markets.map((market) => ({
  id: market.id,
  name: market.name,
  currentPricePerKg: quintalToKgPerQuintal(market.pricePerQuintal),
  distanceKm: market.distanceKm,
  expectedNetProfit: market.expectedRevenue - scenario.revenue.transportCost,
  trend: market.status === "recommended" ? "Up" : "Stable",
}))

export const DEMO_RECOMMENDATIONS: Recommendation[] = [
  {
    id: "rec-tomato-1",
    produceId: "produce-tomato",
    crop: scenario.input.crop,
    quantityKg: scenario.input.quantityKg,
    recommendedPricePerKg: quintalToKgPerQuintal(scenario.recommendation.targetPricePerQuintal),
    bestSellingTimeLabel: scenario.recommendation.sellingWindow,
    bestSellingTimeDetail: scenario.sellingWindow.recommendedLabel,
    bestMarket: scenario.recommendation.market,
    expectedRevenue: scenario.revenue.grossRevenue,
    expectedDemandKg: scenario.input.quantityKg * 0.95,
    expectedUnsoldKg: scenario.input.quantityKg * 0.05,
    spoilageRisk: scenario.spoilage.riskLevel,
    freshnessPercent: scenario.freshness.score,
    confidencePercent: scenario.confidence.overall,
    explanationFactors: scenario.explanation.map((item) => `${item.category}: ${item.text}`),
    date: scenario.analyzedAt.slice(0, 10),
    status: "Pending",
  },
  {
    id: "rec-onion-1",
    produceId: "produce-onion",
    crop: "Onion",
    quantityKg: 300,
    recommendedPricePerKg: 29,
    bestSellingTimeLabel: "Today",
    bestSellingTimeDetail: "2:00 PM – 5:00 PM",
    bestMarket: "KR Market",
    expectedRevenue: 8700,
    expectedDemandKg: 280,
    expectedUnsoldKg: 20,
    spoilageRisk: "Low",
    freshnessPercent: 92,
    confidencePercent: 79,
    explanationFactors: [
      "Nearby wholesale demand is steady",
      "Storage conditions support holding quality today",
      "Transport time to KR Market is short",
    ],
    date: "2026-09-04",
    status: "Viewed",
  },
]

export const DEMO_HISTORY: HistoryRow[] = [
  {
    id: "rec-tomato-1",
    date: scenario.analyzedAt.slice(0, 10),
    crop: scenario.input.crop,
    quantityKg: scenario.input.quantityKg,
    recommendedPricePerKg: quintalToKgPerQuintal(scenario.recommendation.targetPricePerQuintal),
    recommendedMarket: scenario.recommendation.market,
    sellingTime: scenario.sellingWindow.recommendedLabel,
    status: "Pending",
  },
  {
    id: "rec-onion-1",
    date: "2026-09-04",
    crop: "Onion",
    quantityKg: 300,
    recommendedPricePerKg: 29,
    recommendedMarket: "KR Market",
    sellingTime: "Today 2 PM",
    status: "Viewed",
  },
]

export const DEMO_PRICE_HISTORY: PriceHistoryPoint[] = scenario.price.chartData
  .filter((point) => !point.predicted)
  .map((point) => ({ date: point.date, price: quintalToKgPerQuintal(point.price) }))

export const DEMO_FRESHNESS_HISTORY: FreshnessHistoryPoint[] = [
  { date: "Day -2", freshness: 96 },
  { date: "Day -1", freshness: 94 },
  { date: "Today", freshness: scenario.freshness.score },
]

export const DEMO_SALES: SaleRecord[] = [
  {
    id: "sale-1",
    date: "2026-08-20",
    market: "KR Market",
    quantityKg: 120,
    pricePerKg: 28,
  },
  {
    id: "sale-2",
    date: "2026-08-12",
    market: "Yeshwanthpur",
    quantityKg: 80,
    pricePerKg: 30,
  },
]
