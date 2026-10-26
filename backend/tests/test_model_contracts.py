"""Verify ML model artifacts match expected input contracts."""

import joblib
from pathlib import Path

import pytest

MODELS_DIR = Path(__file__).resolve().parents[1] / "models"

PRICE_FEATURE_COLUMNS = [
    "current_price", "lag_1", "lag_2", "lag_3", "rolling_mean_3", "rolling_mean_7",
    "rolling_std_7", "price_change", "price_change_pct", "day_of_week", "month",
    "day_of_month", "days_since_previous",
]
PRICE_CATEGORICAL_COLUMNS = [
    "STATE", "District Name", "Market Name", "Commodity", "Variety",
]
ARRIVALS_FEATURE_COLUMNS = [
    "Arrivals (Tonnes)", "Min Price (Rs./Quintal)", "Max Price (Rs./Quintal)",
    "Modal Price (Rs./Quintal)", "arrival_lag_1", "arrival_lag_2", "arrival_lag_3",
    "arrival_lag_7", "arrival_lag_14", "arrival_lag_30", "arrival_ma_3", "arrival_ma_7",
    "arrival_ma_14", "arrival_change_1d", "arrival_pct_change_1d", "min_price_lag_1",
    "max_price_lag_1", "modal_price_lag_1", "day_of_week", "day_of_month", "month",
    "quarter", "is_weekend",
]
SPOILAGE_FEATURES = [
    "Temp", "Humidity", "Light", "CO2",
    "Fruit_Banana", "Fruit_Orange", "Fruit_Pineapple", "Fruit_Tomato",
]


@pytest.fixture
def price_artifact():
    return joblib.load(MODELS_DIR / "price_model-model-1.pkl")


@pytest.fixture
def demand_artifact():
    return joblib.load(MODELS_DIR / "demand_model.pkl")


@pytest.fixture
def spoilage_artifact():
    return joblib.load(MODELS_DIR / "spoilage_model-model-4.pkl")


@pytest.fixture
def freshness_metadata():
    return joblib.load(MODELS_DIR / "freshness_model-model-3.pkl")


def test_price_model_feature_columns(price_artifact):
    assert price_artifact["feature_columns"] == PRICE_FEATURE_COLUMNS


def test_price_model_categorical_columns(price_artifact):
    assert price_artifact["categorical_columns"] == PRICE_CATEGORICAL_COLUMNS


def test_price_model_target_transform(price_artifact):
    assert price_artifact["target"] == "next_day_modal_price"
    assert "log" in price_artifact["target_transform"]


def test_demand_model_feature_columns(demand_artifact):
    assert demand_artifact["feature_columns"] == ARRIVALS_FEATURE_COLUMNS
    assert len(demand_artifact["feature_columns"]) == 23


def test_demand_model_transforms(demand_artifact):
    assert demand_artifact["target_transform"] == "log1p"
    assert demand_artifact["prediction_transform"] == "expm1"


def test_spoilage_model_features(spoilage_artifact):
    assert spoilage_artifact["feature_names"] == SPOILAGE_FEATURES


def test_spoilage_risk_thresholds(spoilage_artifact):
    thresholds = spoilage_artifact["risk_thresholds"]
    low = thresholds.get("low", thresholds.get("low_prob_threshold"))
    high = thresholds.get("high", thresholds.get("high_prob_threshold"))
    assert low == 0.05
    assert high == 0.70


def test_freshness_image_size(freshness_metadata):
    assert freshness_metadata["img_size"] == (224, 224)


def test_freshness_class_count(freshness_metadata):
    assert len(freshness_metadata["class_indices"]) == 24
