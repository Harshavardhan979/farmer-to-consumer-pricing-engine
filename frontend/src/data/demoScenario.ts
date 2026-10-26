import { format } from "date-fns"

import {
  grossRevenue,
  netRevenue,
  percentChange,
  scaleTransportCost,
} from "@/lib/calculations"
import type {
  AnalysisResult,
  ArrivalsChartPoint,
  FarmerInput,
  PriceChartPoint,
} from "@/types/decision"

export const DEFAULT_FARMER_INPUT: FarmerInput = {
  crop: "Tomato",
  variety: "Local",
  quantityKg: 1200,
  harvestDate: format(new Date(), "yyyy-MM-dd"),
  location: "Kolar, Karnataka",
  latitude: 13.1367,
  longitude: 78.1292,
  minPricePerQuintal: 2500,
  storage: "No cold storage",
  transport: "Available",
}

const BASE_QUANTITY_KG = 1200
const BASE_TRANSPORT = 1200
const CURRENT_PRICE_QUINTAL = 2700
const PREDICTED_PRICE_QUINTAL = 2850
const CURRENT_ARRIVALS = 420
const PREDICTED_ARRIVALS = 365

function buildPriceChart(): PriceChartPoint[] {
  const basePrices = [
    2480, 2510, 2495, 2520, 2550, 2540, 2575, 2590, 2580, 2610, 2635, 2620, 2650,
    2640, 2665, 2680, 2670, 2695, 2710, 2700,
  ]
  const today = new Date()
  const points: PriceChartPoint[] = basePrices.map((price, index) => ({
    date: format(new Date(today.getFullYear(), today.getMonth(), today.getDate() - (basePrices.length - 1 - index)), "d MMM"),
    price,
  }))
  points.push({
    date: "Tomorrow",
    price: PREDICTED_PRICE_QUINTAL,
    predicted: true,
  })
  return points
}

function buildArrivalsChart(): ArrivalsChartPoint[] {
  const baseArrivals = [
    510, 495, 488, 502, 478, 465, 472, 458, 445, 452, 438, 430, 425, 418, 410, 405,
    398, 392, 415, 420,
  ]
  const today = new Date()
  const points: ArrivalsChartPoint[] = baseArrivals.map((arrivals, index) => ({
    date: format(new Date(today.getFullYear(), today.getMonth(), today.getDate() - (baseArrivals.length - 1 - index)), "d MMM"),
    arrivals,
  }))
  points.push({
    date: "Tomorrow",
    arrivals: PREDICTED_ARRIVALS,
    predicted: true,
  })
  return points
}

export function buildDemoAnalysisResult(input: Partial<FarmerInput> = {}): AnalysisResult {
  const merged: FarmerInput = { ...DEFAULT_FARMER_INPUT, ...input }
  const quantityKg = merged.quantityKg
  const targetPrice = PREDICTED_PRICE_QUINTAL
  const transportCost = scaleTransportCost(BASE_TRANSPORT, quantityKg, BASE_QUANTITY_KG)
  const gross = grossRevenue(quantityKg, targetPrice)
  const net = netRevenue(gross, transportCost)
  const priceChange = percentChange(CURRENT_PRICE_QUINTAL, PREDICTED_PRICE_QUINTAL)
  const arrivalsChange = percentChange(CURRENT_ARRIVALS, PREDICTED_ARRIVALS)

  const waitOptions = [
    { label: "Sell today", days: 0, netRevenue: net },
    { label: "Wait 1 day", days: 1, netRevenue: Math.round(net * 1.014) },
    { label: "Wait 2 days", days: 2, netRevenue: Math.round(net * 0.964) },
    { label: "Wait 3 days", days: 3, netRevenue: Math.round(net * 0.845) },
  ]

  const markets = [
    {
      id: "kolar-apmc",
      name: "Kolar APMC",
      status: "recommended" as const,
      pricePerQuintal: targetPrice,
      expectedRevenue: gross,
      distanceKm: 12,
      riskLevel: "Low" as const,
    },
    {
      id: "chintamani",
      name: "Chintamani",
      status: "alternative" as const,
      pricePerQuintal: 2790,
      expectedRevenue: grossRevenue(quantityKg, 2790),
      distanceKm: 31,
      riskLevel: "Low" as const,
    },
    {
      id: "bangalore",
      name: "Bangalore",
      status: "alternative" as const,
      pricePerQuintal: 2920,
      expectedRevenue: grossRevenue(quantityKg, 2920),
      distanceKm: 68,
      riskLevel: "Medium" as const,
    },
  ]

  return {
    input: merged,
    isDemo: true,
    analyzedAt: new Date().toISOString(),
    recommendation: {
      action: "Sell within 24–48 hours",
      sellingWindow: "24–48 hours",
      market: "Kolar APMC",
      targetPricePerQuintal: targetPrice,
      expectedRevenue: gross,
      confidence: 87,
      primaryReason:
        "Strong near-term market activity combined with high freshness and increasing recent prices.",
    },
    price: {
      status: "success",
      currentPricePerQuintal: CURRENT_PRICE_QUINTAL,
      predictedPricePerQuintal: targetPrice,
      priceRangeMin: 2720,
      priceRangeMax: 2960,
      changePercent: priceChange,
      confidence: 89,
      trend: "Up",
      chartData: buildPriceChart(),
    },
    demand: {
      status: "success",
      currentArrivalsTonnes: CURRENT_ARRIVALS,
      predictedArrivalsTonnes: PREDICTED_ARRIVALS,
      changePercent: arrivalsChange,
      interpretation:
        "Lower expected arrivals may support stronger near-term selling conditions.",
      chartData: buildArrivalsChart(),
    },
    freshness: {
      status: "success",
      label: "Fresh",
      score: 92,
      assessment: "Crop appears suitable for near-term sale.",
      isDemo: true,
    },
    spoilage: {
      status: "success",
      probability: 18,
      riskLevel: "Low",
      factors: [
        "High freshness",
        "Short selling window",
        "Moderate temperature",
        "No prolonged storage",
      ],
    },
    sellingWindow: {
      recommendedLabel: "Today evening – Tomorrow afternoon",
      timeline: [
        { label: "Today", description: "Freshness is high" },
        { label: "Best window", description: "Favorable market conditions" },
        { label: "Tomorrow", description: "Optimal selling period" },
        { label: "48 hours", description: "Window closes" },
        { label: "Risk increases", description: "Spoilage exposure rises" },
      ],
      reason:
        "Freshness is currently high and expected market conditions are favorable.",
    },
    markets,
    revenue: {
      quantityKg,
      recommendedPricePerQuintal: targetPrice,
      grossRevenue: gross,
      transportCost,
      netRevenue: net,
      waitOptions,
    },
    confidence: {
      overall: 87,
      price: 89,
      marketActivity: 82,
      freshness: 94,
      spoilage: 85,
      isIllustrative: true,
    },
    explanation: [
      {
        category: "Price trend",
        text: "Prices have increased over the recent market period.",
      },
      {
        category: "Market activity",
        text: "Next-day arrivals are predicted to decline.",
      },
      {
        category: "Freshness",
        text: "Current crop freshness is high.",
      },
      {
        category: "Spoilage",
        text: "Waiting longer increases estimated spoilage exposure.",
      },
      {
        category: "Logistics",
        text: "Kolar APMC provides a favorable price-distance tradeoff.",
      },
    ],
    combinedDecision: "Sell within 24–48 hours at Kolar APMC.",
  }
}

export function getDemoAnalysisSnapshot() {
  return buildDemoAnalysisResult()
}
