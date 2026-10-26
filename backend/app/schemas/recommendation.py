from datetime import datetime

from pydantic import BaseModel, Field


class RecommendRequest(BaseModel):
    crop: str = Field(min_length=1)
    variety: str = ""
    quantity_kg: float = Field(gt=0)
    harvest_datetime: datetime
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    minimum_price_inr_per_kg: float = Field(ge=0)
    storage_available: bool = False
    transport_available: bool = True


class SellingWindowResponse(BaseModel):
    start: datetime
    end: datetime


class MarketSummary(BaseModel):
    market: str
    state: str | None
    district: str | None
    market_id: int


class RecommendationDetail(BaseModel):
    market: MarketSummary
    selling_window: SellingWindowResponse
    predicted_price_inr_per_quintal: float
    predicted_price_inr_per_kg: float
    quantity_kg: float
    gross_revenue_inr: float
    transport_cost_inr: float
    net_payout_inr: float
    predicted_arrivals_tonnes: float
    distance_km: float
    travel_time_minutes: float
    confidence: float
    freshness: dict | None = None
    spoilage: dict | None = None
    score: float


class AlternativeMarket(BaseModel):
    market: str
    state: str | None
    district: str | None
    predicted_price_inr_per_kg: float
    distance_km: float
    transport_cost_inr: float
    net_payout_inr: float
    risk_level: str | None = None
    score: float


class SpoilageAssessmentResponse(BaseModel):
    """Model 4 outcome for the recommend request (may be unavailable without Light/CO2)."""

    status: str
    spoilage_probability: float | None = None
    risk_level: str | None = None
    error: str | None = None
    detail: str | None = None


class RecommendResponse(BaseModel):
    request_id: str
    recommendation: RecommendationDetail | None
    alternatives: list[AlternativeMarket]
    explanation: list[str]
    data_sources: list[dict]
    warnings: list[str]
    spoilage_assessment: SpoilageAssessmentResponse | None = None
