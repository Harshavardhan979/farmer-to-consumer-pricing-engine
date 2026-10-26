from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import CropCategory


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class SignupRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    mobile_number: str = Field(min_length=10, max_length=15)
    password: str = Field(min_length=6, max_length=128)


class LoginRequest(BaseModel):
    mobile_number: str = Field(min_length=10, max_length=15)
    password: str = Field(min_length=6, max_length=128)


class UserResponse(ORMModel):
    id: int
    name: str
    mobile_number: str
    role: str
    is_active: bool
    created_at: datetime


class FarmerResponse(ORMModel):
    id: int
    user_id: int
    village: str | None
    district: str | None
    state: str | None
    latitude: Decimal | None
    longitude: Decimal | None
    preferred_market_id: int | None
    created_at: datetime
    updated_at: datetime


class FarmerUpdateRequest(BaseModel):
    village: str | None = None
    district: str | None = None
    state: str | None = None
    latitude: Decimal | None = None
    longitude: Decimal | None = None
    preferred_market_id: int | None = None


class CropCreateRequest(BaseModel):
    name: str
    code: str
    category: CropCategory | None = None
    unit: str = "kg"
    typical_shelf_life_days: int | None = None
    is_active: bool = True


class CropResponse(ORMModel):
    id: int
    name: str
    code: str
    category: CropCategory | None
    unit: str
    typical_shelf_life_days: int | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class MarketCreateRequest(BaseModel):
    name: str
    code: str
    address: str | None = None
    district: str | None = None
    state: str | None = None
    latitude: Decimal | None = None
    longitude: Decimal | None = None
    is_active: bool = True


class MarketResponse(ORMModel):
    id: int
    name: str
    code: str
    address: str | None
    district: str | None
    state: str | None
    latitude: Decimal | None
    longitude: Decimal | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class MarketPriceCreateRequest(BaseModel):
    crop_id: int
    market_id: int
    recorded_at: datetime
    min_price: Decimal | None = None
    max_price: Decimal | None = None
    modal_price: Decimal | None = None
    market_arrivals: Decimal | None = None
    trading_volume: Decimal | None = None
    variety: str = ""
    grade: str = ""
    price_unit: str = "INR/quintal"
    source: str = "manual"


class MarketPriceResponse(ORMModel):
    id: int
    crop_id: int
    market_id: int
    recorded_at: datetime
    min_price: Decimal | None
    max_price: Decimal | None
    modal_price: Decimal | None
    market_arrivals: Decimal | None
    trading_volume: Decimal | None
    variety: str
    grade: str
    price_unit: str
    source: str
    created_at: datetime
    min_price_per_kg: Decimal | None = None
    max_price_per_kg: Decimal | None = None
    modal_price_per_kg: Decimal | None = None


class WeatherDataCreateRequest(BaseModel):
    market_id: int | None = None
    district: str | None = None
    state: str | None = None
    latitude: Decimal | None = None
    longitude: Decimal | None = None
    recorded_at: datetime
    forecast_for: datetime | None = None
    temperature: Decimal | None = None
    humidity: Decimal | None = None
    rainfall: Decimal | None = None
    rain_probability: Decimal | None = None
    weather_condition: str | None = None
    source: str = "manual"


class WeatherDataResponse(ORMModel):
    id: int
    market_id: int | None
    district: str | None
    state: str | None
    latitude: Decimal | None
    longitude: Decimal | None
    recorded_at: datetime
    forecast_for: datetime | None
    temperature: Decimal | None
    humidity: Decimal | None
    rainfall: Decimal | None
    rain_probability: Decimal | None
    weather_condition: str | None
    source: str
    created_at: datetime


class DemandDataCreateRequest(BaseModel):
    crop_id: int
    market_id: int
    recorded_at: datetime
    quantity_demanded: Decimal | None = None
    quantity_sold: Decimal | None = None
    price: Decimal | None = None
    orders_count: int | None = None
    day_of_week: int | None = None
    season: str | None = None
    festival: str | None = None
    source: str = "manual"


class DemandDataResponse(ORMModel):
    id: int
    crop_id: int
    market_id: int
    recorded_at: datetime
    quantity_demanded: Decimal | None
    quantity_sold: Decimal | None
    price: Decimal | None
    orders_count: int | None
    day_of_week: int | None
    season: str | None
    festival: str | None
    source: str
    created_at: datetime


class ProduceBatchCreateRequest(BaseModel):
    crop_id: int
    quantity: Decimal
    unit: str = "kg"
    harvest_date: datetime
    initial_freshness: Decimal
    storage_condition: str | None = None
    transport_time: Decimal | None = None
    farmer_min_price: Decimal
    production_cost: Decimal | None = None
    transport_cost: Decimal | None = None
    storage_cost: Decimal | None = None


class ProduceBatchUpdateRequest(BaseModel):
    quantity: Decimal | None = None
    storage_condition: str | None = None
    transport_time: Decimal | None = None
    farmer_min_price: Decimal | None = None
    production_cost: Decimal | None = None
    transport_cost: Decimal | None = None
    storage_cost: Decimal | None = None
    status: str | None = None


class ProduceBatchResponse(ORMModel):
    id: int
    farmer_id: int
    crop_id: int
    quantity: Decimal
    unit: str
    harvest_date: datetime
    initial_freshness: Decimal
    storage_condition: str | None
    transport_time: Decimal | None
    farmer_min_price: Decimal
    production_cost: Decimal | None
    transport_cost: Decimal | None
    storage_cost: Decimal | None
    status: str
    created_at: datetime
    updated_at: datetime


class FreshnessRecordCreateRequest(BaseModel):
    recorded_at: datetime
    freshness_score: Decimal
    spoilage_risk: Decimal | None = None
    estimated_remaining_days: Decimal | None = None
    temperature: Decimal | None = None
    humidity: Decimal | None = None
    source: str = "manual"


class FreshnessRecordResponse(ORMModel):
    id: int
    produce_batch_id: int
    recorded_at: datetime
    freshness_score: Decimal
    spoilage_risk: Decimal | None
    estimated_remaining_days: Decimal | None
    temperature: Decimal | None
    humidity: Decimal | None
    source: str
    created_at: datetime


class PredictionResponse(ORMModel):
    id: int
    produce_batch_id: int | None
    crop_id: int | None
    market_id: int | None
    model_type: str
    model_version: str
    predicted_at: datetime
    target_at: datetime
    predicted_value: Decimal
    value_unit: str
    predicted_class: str | None
    confidence: Decimal | None
    payload: dict | None
    created_at: datetime


class RecommendationOptionResponse(ORMModel):
    id: int
    recommendation_id: int
    price: Decimal
    selling_time_start: datetime
    selling_time_end: datetime
    market_id: int
    expected_demand: Decimal | None
    expected_revenue: Decimal | None
    expected_profit: Decimal | None
    spoilage_risk: str | None
    remaining_inventory: Decimal | None
    optimization_score: Decimal | None
    is_selected: bool
    created_at: datetime


class RecommendationHistoryResponse(ORMModel):
    """Recommendation list item with joined crop/market labels."""

    id: int
    farmer_id: int
    produce_batch_id: int
    recommended_price: Decimal
    recommended_time_start: datetime
    recommended_time_end: datetime
    recommended_market_id: int
    expected_revenue: Decimal | None
    created_at: datetime
    crop_name: str | None = None
    market_name: str | None = None
    quantity_kg: Decimal | None = None


class RecommendationResponse(ORMModel):
    id: int
    farmer_id: int
    produce_batch_id: int
    recommended_price: Decimal
    recommended_time_start: datetime
    recommended_time_end: datetime
    recommended_market_id: int
    expected_demand: Decimal | None
    expected_revenue: Decimal | None
    expected_profit: Decimal | None
    spoilage_risk: str | None
    freshness_score: Decimal | None
    confidence: Decimal | None
    action: str
    reason: str | None
    created_at: datetime
    expires_at: datetime | None
    options: list[RecommendationOptionResponse] = []


class RecommendBatchResponse(BaseModel):
    recommendation: RecommendationResponse
    predictions: list[PredictionResponse]
    warnings: list[str] = []


class TransactionCreateRequest(BaseModel):
    produce_batch_id: int
    market_id: int
    recommendation_id: int | None = None
    quantity_sold: Decimal
    selling_price: Decimal
    transport_cost: Decimal | None = None
    storage_cost: Decimal | None = None
    other_cost: Decimal | None = None
    sold_at: datetime


class TransactionResponse(ORMModel):
    id: int
    farmer_id: int
    produce_batch_id: int
    market_id: int
    recommendation_id: int | None
    quantity_sold: Decimal
    selling_price: Decimal
    total_revenue: Decimal
    transport_cost: Decimal | None
    storage_cost: Decimal | None
    other_cost: Decimal | None
    profit: Decimal | None
    sold_at: datetime
    created_at: datetime


class AlertResponse(ORMModel):
    id: int
    farmer_id: int
    produce_batch_id: int | None
    type: str
    title: str
    message: str
    is_read: bool
    created_at: datetime


class PricePredictionRequest(BaseModel):
    crop_id: int
    market_id: int
    prediction_date: datetime | None = None
    variety: str = ""
    grade: str = ""


class PricePredictionResponse(BaseModel):
    crop_id: int
    commodity: str
    market_id: int
    market: str
    district: str | None
    state: str | None
    predicted_price: Decimal
    unit: str = "kg"
    prediction_horizon: str = "next_day"
    confidence: Decimal | None
    prediction_id: int
    model_version: str
    warnings: list[str] = []
