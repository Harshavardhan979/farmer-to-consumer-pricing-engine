export type ModelStatus = "idle" | "loading" | "success" | "error" | "unavailable"

export type RiskLevel = "Low" | "Medium" | "High"

export type FarmerInput = {
  crop: string
  variety: string
  quantityKg: number
  harvestDate: string
  location: string
  latitude: number | null
  longitude: number | null
  minPricePerQuintal: number
  storage: string
  transport: string
}

export type PriceChartPoint = {
  date: string
  price: number
  predicted?: boolean
}

export type ArrivalsChartPoint = {
  date: string
  arrivals: number
  predicted?: boolean
}

export type PricePredictionResult = {
  status: ModelStatus
  currentPricePerQuintal: number
  predictedPricePerQuintal: number
  priceRangeMin: number
  priceRangeMax: number
  changePercent: number
  confidence: number
  trend: "Up" | "Down" | "Stable"
  chartData: PriceChartPoint[]
  errorMessage?: string
}

export type DemandPredictionResult = {
  status: ModelStatus
  currentArrivalsTonnes: number
  predictedArrivalsTonnes: number
  changePercent: number
  interpretation: string
  chartData: ArrivalsChartPoint[]
  errorMessage?: string
}

export type FreshnessResult = {
  status: ModelStatus
  label: string
  score: number
  assessment: string
  isDemo: boolean
  errorMessage?: string
}

export type SpoilageResult = {
  status: ModelStatus
  probability: number
  riskLevel: RiskLevel
  factors: string[]
  errorMessage?: string
}

export type MarketOption = {
  id: string
  name: string
  status: "recommended" | "alternative"
  pricePerQuintal: number
  expectedRevenue: number
  distanceKm: number
  riskLevel: RiskLevel
}

export type SellingWindow = {
  recommendedLabel: string
  timeline: { label: string; description: string }[]
  reason: string
}

export type RevenueWaitOption = {
  label: string
  days: number
  netRevenue: number
}

export type RevenueScenario = {
  quantityKg: number
  recommendedPricePerQuintal: number
  grossRevenue: number
  transportCost: number
  netRevenue: number
  waitOptions: RevenueWaitOption[]
}

export type ConfidenceBreakdown = {
  overall: number
  price: number
  marketActivity: number
  freshness: number
  spoilage: number
  isIllustrative: boolean
}

export type ExplanationItem = {
  category: string
  text: string
}

export type OptimizationRecommendation = {
  action: string
  sellingWindow: string
  market: string
  targetPricePerQuintal: number
  expectedRevenue: number
  confidence: number
  primaryReason: string
}

export type PipelineStageId =
  | "crop_info"
  | "price"
  | "demand"
  | "freshness"
  | "spoilage"
  | "optimization"

export type PipelineStage = {
  id: PipelineStageId
  label: string
  status: "pending" | "active" | "complete" | "error"
}

export type AnalysisResult = {
  input: FarmerInput
  recommendation: OptimizationRecommendation
  price: PricePredictionResult
  demand: DemandPredictionResult
  freshness: FreshnessResult
  spoilage: SpoilageResult
  sellingWindow: SellingWindow
  markets: MarketOption[]
  revenue: RevenueScenario
  confidence: ConfidenceBreakdown
  explanation: ExplanationItem[]
  combinedDecision: string
  analyzedAt: string
  isDemo: boolean
}
