from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy.orm import Session

from app.clients.routing_client import RouteResult, get_routing_provider
from app.core.config import settings
from app.models.crop import Crop
from app.models.enums import RiskLevel
from app.models.market import Market
from app.services.arrivals_service import ArrivalsPredictionOutput, predict_arrivals
from app.services.freshness_service import FreshnessPredictionOutput
from app.services.price_service import PricePredictionOutput, predict_price
from app.services.spoilage_service import SpoilagePredictionOutput


@dataclass
class CandidateEvaluation:
    market: Market
    selling_window_start: datetime
    selling_window_end: datetime
    predicted_price_inr_per_quintal: float
    predicted_price_inr_per_kg: float
    predicted_arrivals_tonnes: float
    quantity_kg: float
    gross_revenue_inr: float
    transport_cost_inr: float
    net_payout_inr: float
    distance_km: float
    travel_time_minutes: float
    score: float
    feasible: bool
    confidence: float
    spoilage: SpoilagePredictionOutput | None = None
    freshness: FreshnessPredictionOutput | None = None
    warnings: list[str] = field(default_factory=list)
    infeasibility_reason: str | None = None


@dataclass
class RecommendationResult:
    request_id: str
    recommendation: CandidateEvaluation | None
    alternatives: list[CandidateEvaluation]
    explanation: list[str]
    data_sources: list[dict[str, Any]]
    warnings: list[str]


SELLING_WINDOWS_HOURS = [
    (0, 4),    # immediate
    (6, 10),   # later today
    (24, 28),  # next day
    (48, 52),  # day after (requires storage)
]


class OptimizationEngine:
    """
    ML predicts. Optimization decides.
    Evaluates Market × Selling Time candidates and selects highest-scoring feasible option.
    """

    def __init__(self) -> None:
        self.routing = get_routing_provider()

    async def evaluate(
        self,
        db: Session | None,
        crop: Crop,
        markets: list[Market],
        quantity_kg: float,
        harvest_datetime: datetime,
        latitude: float,
        longitude: float,
        minimum_price_inr_per_kg: float,
        storage_available: bool,
        transport_available: bool,
        freshness: FreshnessPredictionOutput | None = None,
        spoilage: SpoilagePredictionOutput | None = None,
    ) -> RecommendationResult:
        request_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        warnings: list[str] = []
        data_sources: list[dict[str, Any]] = []
        candidates: list[CandidateEvaluation] = []

        min_price_quintal = minimum_price_inr_per_kg * 100.0

        geo_markets = [
            m for m in markets
            if m.latitude is not None and m.longitude is not None and m.is_active
        ]
        if not geo_markets:
            return RecommendationResult(
                request_id=request_id,
                recommendation=None,
                alternatives=[],
                explanation=["No markets with valid geographic coordinates found."],
                data_sources=data_sources,
                warnings=["No geo-valid markets available"],
            )

        dests = [(float(m.latitude), float(m.longitude)) for m in geo_markets]
        route_response = await self.routing.get_route_matrix(latitude, longitude, dests)
        data_sources.append({"type": "routing", "source": route_response.source, "status": route_response.status})
        warnings.extend(route_response.warnings)

        routes: list[RouteResult | None] = route_response.data or [None] * len(geo_markets)

        windows = SELLING_WINDOWS_HOURS if storage_available else SELLING_WINDOWS_HOURS[:2]

        for market, route in zip(geo_markets, routes):
            for hours_offset, window_duration in windows:
                window_start = now + timedelta(hours=hours_offset)
                window_end = window_start + timedelta(hours=window_duration - hours_offset)

                price_result = predict_price(db, crop, market, prediction_date=window_start)
                arrivals_result = predict_arrivals(db, crop, market, prediction_date=window_start)

                if price_result.status != "ok":
                    warnings.append(
                        f"Price prediction unavailable for {market.name}: {price_result.error}"
                    )
                    continue

                distance_km = route.distance_km if route else 0.0
                travel_minutes = route.travel_time_minutes if route else 0.0

                if not transport_available and distance_km > 5:
                    continue

                if travel_minutes > hours_offset * 60:
                    infeasible_reason = "Cannot reach market before selling window"
                    candidates.append(
                        self._build_candidate(
                            market, window_start, window_end, price_result, arrivals_result,
                            quantity_kg, distance_km, travel_minutes, 0, False,
                            infeasibility_reason, freshness, spoilage,
                        )
                    )
                    continue

                transport_cost = distance_km * settings.TRANSPORT_COST_PER_KM_INR if transport_available else 0.0
                quantity_quintal = quantity_kg / 100.0
                gross = quantity_quintal * price_result.predicted_price_inr_per_quintal
                net = gross - transport_cost

                feasible = price_result.predicted_price_inr_per_kg >= minimum_price_inr_per_kg
                infeasibility_reason = None
                if not feasible:
                    infeasibility_reason = f"Predicted price below minimum ₹{minimum_price_inr_per_kg}/kg"

                score = self._compute_score(
                    net_payout=net,
                    price_quintal=price_result.predicted_price_inr_per_quintal,
                    min_quintal=min_price_quintal,
                    arrivals=arrivals_result.predicted_arrivals_tonnes,
                    distance_km=distance_km,
                    spoilage=spoilage,
                    price_status=price_result.status,
                )

                confidence = 0.7 if price_result.status == "ok" and arrivals_result.status == "ok" else 0.4

                candidates.append(
                    self._build_candidate(
                        market, window_start, window_end, price_result, arrivals_result,
                        quantity_kg, distance_km, travel_minutes, transport_cost,
                        feasible, infeasibility_reason, freshness, spoilage,
                        gross, net, score, confidence,
                    )
                )

        feasible_candidates = [c for c in candidates if c.feasible]
        ranked = sorted(feasible_candidates, key=lambda c: c.score, reverse=True)

        if not ranked:
            ranked = sorted(candidates, key=lambda c: c.score, reverse=True)

        best = ranked[0] if ranked else None
        alternatives = ranked[1:4] if len(ranked) > 1 else []

        explanation = self._build_explanation(best, alternatives)

        return RecommendationResult(
            request_id=request_id,
            recommendation=best,
            alternatives=alternatives,
            explanation=explanation,
            data_sources=data_sources,
            warnings=sorted(set(warnings)),
        )

    def _build_candidate(
        self,
        market: Market,
        window_start: datetime,
        window_end: datetime,
        price: PricePredictionOutput,
        arrivals: ArrivalsPredictionOutput,
        quantity_kg: float,
        distance_km: float,
        travel_minutes: float,
        transport_cost: float,
        feasible: bool,
        infeasibility_reason: str | None,
        freshness: FreshnessPredictionOutput | None,
        spoilage: SpoilagePredictionOutput | None,
        gross: float = 0,
        net: float = 0,
        score: float = 0,
        confidence: float = 0,
    ) -> CandidateEvaluation:
        return CandidateEvaluation(
            market=market,
            selling_window_start=window_start,
            selling_window_end=window_end,
            predicted_price_inr_per_quintal=price.predicted_price_inr_per_quintal,
            predicted_price_inr_per_kg=price.predicted_price_inr_per_kg,
            predicted_arrivals_tonnes=arrivals.predicted_arrivals_tonnes,
            quantity_kg=quantity_kg,
            gross_revenue_inr=round(gross, 2),
            transport_cost_inr=round(transport_cost, 2),
            net_payout_inr=round(net, 2),
            distance_km=distance_km,
            travel_time_minutes=travel_minutes,
            score=score,
            feasible=feasible,
            confidence=confidence,
            spoilage=spoilage,
            freshness=freshness,
            infeasibility_reason=infeasibility_reason,
        )

    def _compute_score(
        self,
        net_payout: float,
        price_quintal: float,
        min_quintal: float,
        arrivals: float,
        distance_km: float,
        spoilage: SpoilagePredictionOutput | None,
        price_status: str,
    ) -> float:
        score = net_payout
        if price_quintal >= min_quintal:
            score += (price_quintal - min_quintal) * 0.1
        score -= distance_km * 2.0
        if arrivals > 0:
            score -= min(arrivals * 0.5, 50)
        if spoilage and spoilage.status == "ok":
            if spoilage.risk_level == RiskLevel.high.value:
                score -= 100
            elif spoilage.risk_level == RiskLevel.medium.value:
                score -= 30
        if price_status != "ok":
            score *= 0.5
        return score

    def _build_explanation(
        self,
        best: CandidateEvaluation | None,
        alternatives: list[CandidateEvaluation],
    ) -> list[str]:
        if not best:
            return ["No feasible recommendation could be generated with available data."]

        lines = [
            f"{best.market.name} ({best.market.district}, {best.market.state}) is recommended "
            f"with a predicted price of ₹{best.predicted_price_inr_per_kg:.2f}/kg.",
            f"Expected net payout: ₹{best.net_payout_inr:,.0f} after transport cost of ₹{best.transport_cost_inr:,.0f}.",
            f"Predicted next-day arrivals: {best.predicted_arrivals_tonnes:.1f} tonnes at this market.",
            f"Distance: {best.distance_km:.1f} km, estimated travel: {best.travel_time_minutes:.0f} minutes.",
        ]

        if best.spoilage and best.spoilage.status == "ok":
            lines.append(
                f"Spoilage risk assessed as {best.spoilage.risk_level} "
                f"(probability: {best.spoilage.spoilage_probability:.2%})."
            )
        elif best.spoilage and best.spoilage.status == "insufficient_environmental_inputs":
            lines.append(
                "Spoilage risk could not be assessed — Light and CO2 sensors not available."
            )

        if alternatives:
            alt = alternatives[0]
            price_diff = best.predicted_price_inr_per_kg - alt.predicted_price_inr_per_kg
            if price_diff > 0:
                lines.append(
                    f"Chosen over {alt.market.name} due to ₹{price_diff:.2f}/kg higher predicted price."
                )

        return lines[:5]
