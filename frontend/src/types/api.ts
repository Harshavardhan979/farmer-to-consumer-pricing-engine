export type CropCategory =
  | "VEGETABLE"
  | "FRUIT"
  | "CEREAL"
  | "PULSE"
  | "SPICE"
  | "OTHER"

export type Crop = {
  id: number
  name: string
  code: string
  category: CropCategory | null
  unit: string
  typical_shelf_life_days: number | null
  is_active: boolean
  created_at: string
  updated_at: string
}

export type Market = {
  id: number
  name: string
  code: string
  address: string | null
  district: string | null
  state: string | null
  latitude: string | null
  longitude: string | null
  is_active: boolean
  created_at: string
  updated_at: string
}

export type MarketPrice = {
  id: number
  crop_id: number
  market_id: number
  recorded_at: string
  min_price: string | null
  max_price: string | null
  modal_price: string | null
  market_arrivals: string | null
  trading_volume: string | null
  variety: string
  grade: string
  price_unit: string
  source: string
  created_at: string
  min_price_per_kg: string | null
  max_price_per_kg: string | null
  modal_price_per_kg: string | null
}

export type PricePredictionRequest = {
  crop_id: number
  market_id: number
  prediction_date?: string
  variety?: string
  grade?: string
}

export type PricePredictionResponse = {
  crop_id: number
  commodity: string
  market_id: number
  market: string
  district: string | null
  state: string | null
  predicted_price: string
  unit: string
  prediction_horizon: string
  confidence: string | null
  prediction_id: number
  model_version: string
  warnings: string[]
}

export type TokenResponse = {
  access_token: string
  token_type: string
}

export type UserResponse = {
  id: number
  name: string
  mobile_number: string
  role: string
  is_active: boolean
  created_at: string
}
