from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.enums import AlertType, RecommendationAction, RiskLevel
from app.models.market import Market
from app.models.prediction import Prediction
from app.models.produce_batch import ProduceBatch
from app.models.recommendation import Recommendation
from app.models.recommendation_option import RecommendationOption
from app.models.recommendation_prediction import RecommendationPrediction
from app.models.alert import Alert
from app.models.enums import PredictionModelType


@dataclass
class CandidateOption:
    price: Decimal
    selling_time_start: datetime
    selling_time_end: datetime
    market: Market
    expected_demand: Decimal
    expected_revenue: Decimal
    expected_profit: Decimal
    spoilage_risk: RiskLevel
    remaining_inventory: Decimal
    optimization_score: Decimal


TIME_WINDOWS = [
    ("now", 0, 2, RecommendationAction.sell_now),
    ("today_evening", 6, 9, RecommendationAction.sell_today),
    ("wait_24h", 24, 27, RecommendationAction.wait),
]


def _prediction_map(predictions: list[Prediction], market_id: int) -> dict[PredictionModelType, Prediction]:
    result: dict[PredictionModelType, Prediction] = {}
    for prediction in predictions:
        if prediction.market_id == market_id:
            result[prediction.model_type] = prediction
    return result


def _risk_level_from_freshness(freshness: Decimal) -> RiskLevel:
    if freshness >= Decimal("70"):
        return RiskLevel.low
    if freshness >= Decimal("45"):
        return RiskLevel.medium
    return RiskLevel.high


def _estimate_demand_at_price(base_demand: Decimal, price: Decimal, reference_price: Decimal) -> Decimal:
    if reference_price <= 0:
        return base_demand
    elasticity = Decimal("1.15")
    ratio = reference_price / price
    adjusted = base_demand * (ratio ** elasticity)
    return max(Decimal("0"), adjusted)


def _build_candidates(
    batch: ProduceBatch,
    markets: list[Market],
    predictions: list[Prediction],
    now: datetime,
) -> list[CandidateOption]:
    candidates: list[CandidateOption] = []
    min_price = batch.farmer_min_price
    price_steps = [min_price + Decimal(str(i * 2)) for i in range(5)]

    total_cost = (
        (batch.production_cost or Decimal("0"))
        + (batch.transport_cost or Decimal("0"))
        + (batch.storage_cost or Decimal("0"))
    )

    for market in markets:
        market_predictions = _prediction_map(predictions, market.id)
        price_prediction = market_predictions.get(PredictionModelType.price)
        demand_prediction = market_predictions.get(PredictionModelType.demand)
        freshness_prediction = market_predictions.get(PredictionModelType.freshness)
        spoilage_prediction = market_predictions.get(PredictionModelType.spoilage)

        reference_price = (
            Decimal(str(price_prediction.predicted_value))
            if price_prediction
            else min_price + Decimal("4")
        )
        base_demand = (
            Decimal(str(demand_prediction.predicted_value))
            if demand_prediction
            else batch.quantity * Decimal("0.85")
        )
        freshness = (
            Decimal(str(freshness_prediction.predicted_value))
            if freshness_prediction
            else batch.initial_freshness
        )
        spoilage_score = (
            Decimal(str(spoilage_prediction.predicted_value))
            if spoilage_prediction
            else (Decimal("100") - freshness) / Decimal("100")
        )

        for price in price_steps:
            for _, start_offset, end_offset, _ in TIME_WINDOWS:
                start = now + timedelta(hours=start_offset)
                end = now + timedelta(hours=end_offset)
                expected_demand = _estimate_demand_at_price(base_demand, price, reference_price)
                sellable_qty = min(batch.quantity, expected_demand)
                expected_revenue = sellable_qty * price
                wait_penalty = Decimal(str(start_offset)) * Decimal("50")
                spoilage_penalty = spoilage_score * sellable_qty * Decimal("2")
                expected_profit = expected_revenue - total_cost - wait_penalty - spoilage_penalty
                score = expected_profit - (Decimal("100") - freshness) * Decimal("5")

                candidates.append(
                    CandidateOption(
                        price=price,
                        selling_time_start=start,
                        selling_time_end=end,
                        market=market,
                        expected_demand=expected_demand.quantize(Decimal("0.01")),
                        expected_revenue=expected_revenue.quantize(Decimal("0.01")),
                        expected_profit=expected_profit.quantize(Decimal("0.01")),
                        spoilage_risk=_risk_level_from_freshness(freshness - Decimal(str(start_offset * 2))),
                        remaining_inventory=(batch.quantity - sellable_qty).quantize(Decimal("0.01")),
                        optimization_score=score.quantize(Decimal("0.0001")),
                    )
                )

    return candidates


def _choose_action(start: datetime, now: datetime) -> RecommendationAction:
    delta_hours = (start - now).total_seconds() / 3600
    if delta_hours <= 1:
        return RecommendationAction.sell_now
    if delta_hours <= 8:
        return RecommendationAction.sell_today
    if delta_hours <= 12:
        return RecommendationAction.sell_at_recommended_time
    return RecommendationAction.wait


def _build_reason(selected: CandidateOption, runner_up: CandidateOption | None) -> str:
    if runner_up is None:
        return (
            f"Selected price ₹{selected.price}/kg at {selected.market.name} "
            f"with expected profit ₹{selected.expected_profit}."
        )
    return (
        f"Selected ₹{selected.price}/kg instead of ₹{runner_up.price}/kg at {runner_up.market.name} "
        f"because expected profit ₹{selected.expected_profit} beats ₹{runner_up.expected_profit} "
        f"with {selected.spoilage_risk.value} spoilage risk."
    )


def optimize_and_persist(
    db: Session,
    batch: ProduceBatch,
    farmer_id: int,
    markets: list[Market],
    predictions: list[Prediction],
) -> Recommendation:
    now = datetime.now(timezone.utc)
    candidates = _build_candidates(batch, markets, predictions, now)
    candidates.sort(key=lambda item: item.optimization_score, reverse=True)
    selected = candidates[0]
    runner_up = candidates[1] if len(candidates) > 1 else None

    freshness_prediction = next(
        (
            prediction
            for prediction in predictions
            if prediction.market_id == selected.market.id
            and prediction.model_type == PredictionModelType.freshness
        ),
        None,
    )
    confidence_values = [
        float(prediction.confidence)
        for prediction in predictions
        if prediction.market_id == selected.market.id and prediction.confidence is not None
    ]
    avg_confidence = Decimal(str(round(sum(confidence_values) / len(confidence_values), 4))) if confidence_values else Decimal("0.7000")

    recommendation = Recommendation(
        farmer_id=farmer_id,
        produce_batch_id=batch.id,
        recommended_price=selected.price,
        recommended_time_start=selected.selling_time_start,
        recommended_time_end=selected.selling_time_end,
        recommended_market_id=selected.market.id,
        expected_demand=selected.expected_demand,
        expected_revenue=selected.expected_revenue,
        expected_profit=selected.expected_profit,
        spoilage_risk=selected.spoilage_risk,
        freshness_score=(
            Decimal(str(freshness_prediction.predicted_value)) if freshness_prediction else batch.initial_freshness
        ),
        confidence=avg_confidence,
        action=_choose_action(selected.selling_time_start, now),
        reason=_build_reason(selected, runner_up),
        expires_at=selected.selling_time_end,
    )
    db.add(recommendation)
    db.flush()

    for candidate in candidates:
        option = RecommendationOption(
            recommendation_id=recommendation.id,
            price=candidate.price,
            selling_time_start=candidate.selling_time_start,
            selling_time_end=candidate.selling_time_end,
            market_id=candidate.market.id,
            expected_demand=candidate.expected_demand,
            expected_revenue=candidate.expected_revenue,
            expected_profit=candidate.expected_profit,
            spoilage_risk=candidate.spoilage_risk,
            remaining_inventory=candidate.remaining_inventory,
            optimization_score=candidate.optimization_score,
            is_selected=(
                candidate.price == selected.price
                and candidate.market.id == selected.market.id
                and candidate.selling_time_start == selected.selling_time_start
            ),
        )
        db.add(option)

    for prediction in predictions:
        db.add(
            RecommendationPrediction(
                recommendation_id=recommendation.id,
                prediction_id=prediction.id,
            )
        )

    db.add(
        Alert(
            farmer_id=farmer_id,
            produce_batch_id=batch.id,
            type=AlertType.recommendation_alert,
            title="New selling recommendation",
            message=recommendation.reason or "A new recommendation is available for your produce batch.",
        )
    )

    db.flush()
    db.refresh(recommendation)
    return recommendation
