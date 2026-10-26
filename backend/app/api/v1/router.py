from fastapi import APIRouter

from app.api.v1 import (
    alerts,
    auth,
    crops,
    demand,
    farmers,
    freshness,
    health,
    mandi,
    market_prices,
    markets,
    predict,
    predictions,
    produce_batches,
    recommend,
    recommendations,
    transactions,
    weather,
)
from app.ml.model_calling import router as model_calling_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(farmers.router)
api_router.include_router(crops.router)
api_router.include_router(markets.router)
api_router.include_router(market_prices.router)
api_router.include_router(mandi.router)
api_router.include_router(weather.router)
api_router.include_router(demand.router)
api_router.include_router(predict.router)
api_router.include_router(recommend.router)
api_router.include_router(produce_batches.router)
api_router.include_router(freshness.router)
api_router.include_router(predictions.router)
api_router.include_router(recommendations.router)
api_router.include_router(transactions.router)
api_router.include_router(alerts.router)
api_router.include_router(model_calling_router)

