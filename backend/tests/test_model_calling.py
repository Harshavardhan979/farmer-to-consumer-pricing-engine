from fastapi.testclient import TestClient

from app.main import app
from app.ml.model_calling import (
    DEFAULT_DEMAND_INPUT,
    DEFAULT_FRESHNESS_INPUT,
    DEFAULT_PRICE_INPUT,
    DEFAULT_SPOILAGE_INPUT,
    call_all_models,
    call_demand_model,
    call_freshness_model,
    call_price_model,
    call_spoilage_model,
)

client = TestClient(app)


def test_call_price_model_default():
    result = call_price_model()
    assert result["status"] == "success"
    assert "prediction" in result
    assert result["prediction"]["predicted_price_inr_per_quintal"] > 0
    assert result["prediction"]["predicted_price_inr_per_kg"] > 0


def test_call_demand_model_default():
    result = call_demand_model()
    assert result["status"] == "success"
    assert "prediction" in result
    assert result["prediction"]["predicted_next_day_arrivals_tonnes"] >= 0


def test_call_freshness_model_default():
    result = call_freshness_model()
    assert result["status"] == "success"
    assert "prediction" in result
    assert "class_name" in result["prediction"]
    assert "confidence" in result["prediction"]


def test_call_spoilage_model_default():
    result = call_spoilage_model()
    assert result["status"] == "success"
    assert "prediction" in result
    assert 0.0 <= result["prediction"]["spoilage_probability"] <= 1.0
    assert result["prediction"]["risk_level"] in {"low", "medium", "high"}


def test_call_all_models():
    result = call_all_models()
    assert result["status"] == "ok"
    assert "models" in result
    assert "model_1_price" in result["models"]
    assert "model_2_demand" in result["models"]
    assert "model_3_freshness" in result["models"]
    assert "model_4_spoilage" in result["models"]


def test_api_get_all_models():
    response = client.get("/api/v1/model-calling/all")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "models" in data


def test_api_post_all_models_custom():
    payload = {
        "price_input": {"current_price": 2800.0},
        "spoilage_input": {"Temp": 20.0, "Humidity": 60.0, "Fruit": "Tomato"},
    }
    response = client.post("/api/v1/model-calling/all", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["models"]["model_1_price"]["inputs_used"]["current_price"] == 2800.0


def test_api_individual_endpoints():
    r_price = client.get("/api/v1/model-calling/price")
    assert r_price.status_code == 200

    r_demand = client.get("/api/v1/model-calling/demand")
    assert r_demand.status_code == 200

    r_freshness = client.get("/api/v1/model-calling/freshness")
    assert r_freshness.status_code == 200

    r_spoilage = client.get("/api/v1/model-calling/spoilage")
    assert r_spoilage.status_code == 200

    r_defaults = client.get("/model-calling/defaults")
    assert r_defaults.status_code == 200
    assert "DEFAULT_PRICE_INPUT" in r_defaults.json()
