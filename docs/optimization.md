# Optimization Engine

**Principle:** ML predicts. Optimization decides.

## Inputs

- Farmer location, crop, quantity, harvest datetime
- Minimum acceptable price, storage/transport availability
- Per-market: predicted price, predicted arrivals, route distance/time
- Optional: freshness, spoilage risk

## Algorithm

For each candidate market with valid coordinates:
  For each selling window (immediate, +6h, +24h, +48h if storage):
    1. Predict price (Model 1)
    2. Predict arrivals (Model 2)
    3. Compute transport cost = distance_km × cost_per_km
    4. Gross revenue = (quantity_kg / 100) × predicted_price_inr_per_quintal
    5. Net payout = gross - transport_cost
    6. Apply constraints (min price, travel time, transport)
    7. Score candidate

Select highest-scoring feasible option.

## Constraints

- **Min price:** predicted price ≥ farmer minimum
- **Storage:** without storage, only immediate windows considered
- **Transport:** without transport, distant markets excluded
- **Travel time:** selling window must allow reaching market

## Net Payout

```
quantity_quintal = quantity_kg / 100
gross_revenue = quantity_quintal × predicted_price_inr_per_quintal
net_payout = gross_revenue - transport_cost_inr
```

Spoilage probability is a risk signal only — NOT converted to quantity loss.
