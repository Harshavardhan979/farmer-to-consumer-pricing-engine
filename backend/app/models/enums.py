import enum


class UserRole(str, enum.Enum):
    farmer = "farmer"


class BatchStatus(str, enum.Enum):
    active = "active"
    partially_sold = "partially_sold"
    sold = "sold"
    spoiled = "spoiled"
    cancelled = "cancelled"


class PredictionModelType(str, enum.Enum):
    price = "price"
    demand = "demand"
    freshness = "freshness"
    spoilage = "spoilage"
    price_trend = "price_trend"


class RecommendationAction(str, enum.Enum):
    sell_now = "sell_now"
    sell_today = "sell_today"
    sell_at_recommended_time = "sell_at_recommended_time"
    wait = "wait"


class RiskLevel(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"


class AlertType(str, enum.Enum):
    price_alert = "price_alert"
    spoilage_alert = "spoilage_alert"
    recommendation_alert = "recommendation_alert"


class CropCategory(str, enum.Enum):
    VEGETABLE = "VEGETABLE"
    FRUIT = "FRUIT"
    CEREAL = "CEREAL"
    PULSE = "PULSE"
    SPICE = "SPICE"
    OTHER = "OTHER"
