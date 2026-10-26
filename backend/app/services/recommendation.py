from sqlalchemy.orm import Session, joinedload

from app.models.market import Market
from app.models.produce_batch import ProduceBatch
from app.models.recommendation import Recommendation
from app.services.inference import run_batch_inference
from app.services.optimizer import optimize_and_persist


def get_candidate_markets(db: Session, batch: ProduceBatch) -> list[Market]:
    markets = db.query(Market).filter(Market.is_active.is_(True)).all()
    if not markets:
        return []

    preferred_id = batch.farmer.preferred_market_id
    if preferred_id:
        markets.sort(key=lambda market: 0 if market.id == preferred_id else 1)
    return markets


def generate_recommendation(db: Session, batch: ProduceBatch, farmer_id: int) -> tuple[Recommendation, list, list[str]]:
    markets = get_candidate_markets(db, batch)
    if not markets:
        raise ValueError("No active markets available for optimization")

    inference_result = run_batch_inference(db, batch, markets)
    recommendation = optimize_and_persist(
        db,
        batch=batch,
        farmer_id=farmer_id,
        markets=markets,
        predictions=inference_result.predictions,
    )

    db.refresh(recommendation)
    recommendation = (
        db.query(Recommendation)
        .options(joinedload(Recommendation.options))
        .filter(Recommendation.id == recommendation.id)
        .one()
    )
    return recommendation, inference_result.predictions, inference_result.warnings
