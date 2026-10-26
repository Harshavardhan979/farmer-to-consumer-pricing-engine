# ML Model Contracts

All models are inference-only. Do not retrain or change feature names.

## Model 1 — Price Prediction

- **Artifact:** `backend/models/price_model-model-1.pkl`
- **Type:** XGBRegressor + ColumnTransformer
- **Target:** `next_day_modal_price` via `log(target_price / current_price)`
- **Prediction:** `current_price * exp(predicted_log_ratio)`
- **Units:** INR/quintal (display: divide by 100 for INR/kg)

### Features (13 numeric + 5 categorical)

Numeric: `current_price`, `lag_1`, `lag_2`, `lag_3`, `rolling_mean_3`, `rolling_mean_7`, `rolling_std_7`, `price_change`, `price_change_pct`, `day_of_week`, `month`, `day_of_month`, `days_since_previous`

Categorical: `STATE`, `District Name`, `Market Name`, `Commodity`, `Variety`

## Model 2 — Arrivals / Market Activity

- **Artifact:** `backend/models/demand_model.pkl` (joblib-compressed)
- **Type:** XGBRegressor
- **Target:** `Next_Day_Arrivals` via log1p/expm1
- **Units:** tonnes

### Features (23 exact columns)

See `backend/tests/test_model_contracts.py` for the full list.

## Model 3 — Freshness

- **Artifacts:** `freshness_model-model-3.pkl` (metadata) + `freshness_model-model-3.h5` (weights)
- **Architecture:** MobileNetV2 → Dense(256) → Dense(24 softmax)
- **Input:** 224×224×3 RGB image
- **Preprocessing:** `FRESHNESS_PREPROCESSING_MODE=divide_255` (provisional — validate against training pipeline)

## Model 4 — Spoilage

- **Artifact:** `backend/models/spoilage_model-model-4.pkl`
- **Type:** ColumnTransformer + CalibratedClassifierCV(XGBClassifier)
- **Inputs:** `Temp`, `Humidity`, `Light`, `CO2`, `Fruit` (one-hot)
- **Thresholds:** low=0.05, high=0.70

## Known Limitations

1. Freshness preprocessing is provisional
2. Spoilage requires Light + CO2 — not available from weather API
3. sklearn 1.6.1 vs 1.8.0 pickle mismatch on price model
4. Do not convert spoilage probability to quantity loss
5. Model 2 predicts mandi arrivals, not consumer demand
