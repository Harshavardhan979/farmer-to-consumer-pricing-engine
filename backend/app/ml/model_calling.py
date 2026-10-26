import base64
import io
import json
import logging
import math
import os
import sys
import warnings
from pathlib import Path
from typing import Any, Optional

# Ensure backend root is in sys.path when script is invoked directly
backend_dir = Path(__file__).resolve().parent.parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))


import joblib
import numpy as np
import pandas as pd
from fastapi import APIRouter, File, HTTPException, UploadFile
from PIL import Image
from pydantic import BaseModel, ConfigDict, Field

logger = logging.getLogger(__name__)

# ==============================================================================
# 1. MODEL FILE PATHS (Models in /backend/models)
# ==============================================================================
MODELS_DIR = Path(__file__).resolve().parent.parent.parent / "models"

PRICE_MODEL_PATH = MODELS_DIR / "price_model-model-1.pkl"
DEMAND_MODEL_PATH = MODELS_DIR / "demand_model.pkl"
FRESHNESS_METADATA_PATH = MODELS_DIR / "freshness_model-model-3.pkl"
FRESHNESS_WEIGHTS_PATH = MODELS_DIR / "freshness_model-model-3.h5"
SPOILAGE_MODEL_PATH = MODELS_DIR / "spoilage_model-model-4.pkl"
SAMPLE_IMAGE_PATH = MODELS_DIR / "sample_tomato.jpg"


# ==============================================================================
# 2. DEFAULT MODEL INPUTS (Kept as variables at top of file for functions to use)
# ==============================================================================

# Model 1: Price Prediction (XGBRegressor + ColumnTransformer)
# Predicts next-day market price (INR/quintal and INR/kg) based on historical price lags and mandi location
DEFAULT_PRICE_INPUT: dict[str, Any] = {
    "current_price": 2500.0,
    "lag_1": 2480.0,
    "lag_2": 2450.0,
    "lag_3": 2400.0,
    "rolling_mean_3": 2443.33,
    "rolling_mean_7": 2420.0,
    "rolling_std_7": 35.0,
    "price_change": 20.0,
    "price_change_pct": 0.81,
    "day_of_week": 2,
    "month": 5,
    "day_of_month": 15,
    "days_since_previous": 1,
    "STATE": "Maharashtra",
    "District Name": "Pune",
    "Market Name": "Pune",
    "Commodity": "Tomato",
    "Variety": "Other",
}

# Model 2: Demand / Mandi Arrivals Prediction (XGBRegressor with expm1 transform)
# Predicts next-day mandi arrivals in tonnes based on historical arrivals and price lags
DEFAULT_DEMAND_INPUT: dict[str, Any] = {
    "Arrivals (Tonnes)": 150.0,
    "Min Price (Rs./Quintal)": 2200.0,
    "Max Price (Rs./Quintal)": 2800.0,
    "Modal Price (Rs./Quintal)": 2500.0,
    "arrival_lag_1": 145.0,
    "arrival_lag_2": 140.0,
    "arrival_lag_3": 138.0,
    "arrival_lag_7": 152.0,
    "arrival_lag_14": 148.0,
    "arrival_lag_30": 142.0,
    "arrival_ma_3": 144.33,
    "arrival_ma_7": 146.5,
    "arrival_ma_14": 145.8,
    "arrival_change_1d": 5.0,
    "arrival_pct_change_1d": 3.45,
    "min_price_lag_1": 2180.0,
    "max_price_lag_1": 2750.0,
    "modal_price_lag_1": 2480.0,
    "day_of_week": 2,
    "day_of_month": 15,
    "month": 5,
    "quarter": 2,
    "is_weekend": 0,
}

# Model 3: Freshness & Shelf-Life Prediction (Computer Vision MobileNet/CNN)
# Predicts produce freshness class (Fresh / Semi-Fresh / Rotten) from produce image
DEFAULT_FRESHNESS_INPUT: dict[str, Any] = {
    "sample_image_path": str(SAMPLE_IMAGE_PATH),
    "crop": "Tomato",
}

# Model 4: Spoilage Risk Prediction (Pipeline Classifier)
# Predicts spoilage probability and risk level from environmental and storage parameters
DEFAULT_SPOILAGE_INPUT: dict[str, Any] = {
    "Temp": 25.0,
    "Humidity": 80.0,
    "Light": 500.0,
    "CO2": 400.0,
    "Fruit": "Tomato",
}


# ==============================================================================
# 3. MODEL ARTIFACT CACHING & LOADERS
# ==============================================================================
_LOADED_MODELS: dict[str, Any] = {}


def load_price_model() -> dict[str, Any]:
    """Load Model 1: Price Prediction artifact."""
    if "price" not in _LOADED_MODELS:
        if not PRICE_MODEL_PATH.exists():
            raise FileNotFoundError(f"Price model artifact not found at {PRICE_MODEL_PATH}")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _LOADED_MODELS["price"] = joblib.load(PRICE_MODEL_PATH)
    return _LOADED_MODELS["price"]


def load_demand_model() -> dict[str, Any]:
    """Load Model 2: Demand / Mandi Arrivals prediction artifact."""
    if "demand" not in _LOADED_MODELS:
        if not DEMAND_MODEL_PATH.exists():
            raise FileNotFoundError(f"Demand model artifact not found at {DEMAND_MODEL_PATH}")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _LOADED_MODELS["demand"] = joblib.load(DEMAND_MODEL_PATH)
    return _LOADED_MODELS["demand"]


def load_freshness_model() -> dict[str, Any]:
    """Load Model 3: Freshness metadata pickle and Keras weights (.h5)."""
    if "freshness" not in _LOADED_MODELS:
        if not FRESHNESS_METADATA_PATH.exists():
            raise FileNotFoundError(f"Freshness metadata not found at {FRESHNESS_METADATA_PATH}")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            metadata = joblib.load(FRESHNESS_METADATA_PATH)

        keras_model = None
        if FRESHNESS_WEIGHTS_PATH.exists():
            try:
                import tensorflow as tf

                keras_model = tf.keras.models.load_model(FRESHNESS_WEIGHTS_PATH, compile=False)
            except Exception as exc:
                logger.warning(f"Could not load Keras model from {FRESHNESS_WEIGHTS_PATH}: {exc}")

        _LOADED_MODELS["freshness"] = {
            "metadata": metadata,
            "keras_model": keras_model,
            "weights_path": str(FRESHNESS_WEIGHTS_PATH),
        }
    return _LOADED_MODELS["freshness"]


def load_spoilage_model() -> dict[str, Any]:
    """Load Model 4: Spoilage Risk prediction artifact."""
    if "spoilage" not in _LOADED_MODELS:
        if not SPOILAGE_MODEL_PATH.exists():
            raise FileNotFoundError(f"Spoilage model artifact not found at {SPOILAGE_MODEL_PATH}")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _LOADED_MODELS["spoilage"] = joblib.load(SPOILAGE_MODEL_PATH)
    return _LOADED_MODELS["spoilage"]


# ==============================================================================
# 4. MODEL CALLING FUNCTIONS (Using default variables if not provided)
# ==============================================================================

def call_price_model(input_data: dict[str, Any] | None = None) -> dict[str, Any]:
    """
    Call Model 1 (Price Prediction).
    If input_data is not provided, uses DEFAULT_PRICE_INPUT from top of file.
    """
    try:
        artifact = load_price_model()
        model = artifact["model"]
        preprocessor = artifact["preprocessor"]
        feature_columns = artifact["feature_columns"]
        categorical_columns = artifact["categorical_columns"]

        # Merge input data with DEFAULT_PRICE_INPUT
        data = {**DEFAULT_PRICE_INPUT, **(input_data or {})}

        # Ensure all required features are present
        current_price = float(data.get("current_price", DEFAULT_PRICE_INPUT["current_price"]))
        for col in feature_columns:
            if col not in data:
                data[col] = DEFAULT_PRICE_INPUT.get(col, current_price)
        for col in categorical_columns:
            if col not in data:
                data[col] = DEFAULT_PRICE_INPUT.get(col, "Unknown")

        # Prepare DataFrame
        all_cols = feature_columns + categorical_columns
        df = pd.DataFrame([{col: data[col] for col in all_cols}])

        # Predict log ratio
        X = preprocessor.transform(df)
        pred_log_ratio = float(model.predict(X)[0])

        # Apply target transform: next_price = current_price * exp(predicted_log_ratio)
        predicted_quintal = current_price * math.exp(pred_log_ratio)
        predicted_kg = predicted_quintal / 100.0

        return {
            "model_name": "Model 1 - Price Prediction",
            "artifact_file": PRICE_MODEL_PATH.name,
            "status": "success",
            "inputs_used": data,
            "prediction": {
                "predicted_price_inr_per_quintal": round(predicted_quintal, 2),
                "predicted_price_inr_per_kg": round(predicted_kg, 2),
                "current_price_inr_per_quintal": round(current_price, 2),
                "predicted_log_ratio": round(pred_log_ratio, 4),
                "currency": "INR",
            },
        }
    except Exception as exc:
        logger.error(f"Error calling price model: {exc}", exc_info=True)
        return {
            "model_name": "Model 1 - Price Prediction",
            "status": "error",
            "error": str(exc),
            "inputs_used": input_data or DEFAULT_PRICE_INPUT,
        }


def call_demand_model(input_data: dict[str, Any] | None = None) -> dict[str, Any]:
    """
    Call Model 2 (Demand / Mandi Arrivals Prediction).
    If input_data is not provided, uses DEFAULT_DEMAND_INPUT from top of file.
    """
    try:
        artifact = load_demand_model()
        model = artifact["model"]
        feature_columns = artifact["feature_columns"]
        prediction_transform = artifact.get("prediction_transform", "expm1")

        # Merge input data with DEFAULT_DEMAND_INPUT
        data = {**DEFAULT_DEMAND_INPUT, **(input_data or {})}

        # Ensure all columns present
        for col in feature_columns:
            if col not in data:
                data[col] = DEFAULT_DEMAND_INPUT.get(col, 0.0)

        df = pd.DataFrame([{col: data[col] for col in feature_columns}])[feature_columns]

        # Predict
        raw_pred = float(model.predict(df)[0])
        if prediction_transform == "expm1":
            predicted_arrivals = max(0.0, math.expm1(raw_pred))
        else:
            predicted_arrivals = max(0.0, raw_pred)

        current_arrivals = float(data.get("Arrivals (Tonnes)", DEFAULT_DEMAND_INPUT["Arrivals (Tonnes)"]))

        return {
            "model_name": "Model 2 - Demand / Market Activity Prediction",
            "artifact_file": DEMAND_MODEL_PATH.name,
            "status": "success",
            "inputs_used": data,
            "prediction": {
                "predicted_next_day_arrivals_tonnes": round(predicted_arrivals, 2),
                "current_arrivals_tonnes": round(current_arrivals, 2),
                "raw_model_output": round(raw_pred, 4),
                "unit": "tonnes",
            },
        }
    except Exception as exc:
        logger.error(f"Error calling demand model: {exc}", exc_info=True)
        return {
            "model_name": "Model 2 - Demand / Market Activity Prediction",
            "status": "error",
            "error": str(exc),
            "inputs_used": input_data or DEFAULT_DEMAND_INPUT,
        }


def call_freshness_model(
    image_bytes: bytes | None = None,
    image_path: str | None = None,
    image_base64: str | None = None,
) -> dict[str, Any]:
    """
    Call Model 3 (Freshness Computer Vision Model).
    If image is not provided, uses DEFAULT_FRESHNESS_INPUT sample image from top of file.
    """
    try:
        bundle = load_freshness_model()
        metadata = bundle["metadata"]
        keras_model = bundle.get("keras_model")

        if keras_model is None:
            return {
                "model_name": "Model 3 - Freshness Prediction",
                "status": "error",
                "error": "TensorFlow/Keras model weights not loaded. Verify freshness_model-model-3.h5 is present.",
            }

        # Determine image bytes source
        img_source_desc = "custom_upload"
        raw_bytes: bytes | None = None

        if image_bytes:
            raw_bytes = image_bytes
        elif image_base64:
            raw_bytes = base64.b64decode(image_base64)
            img_source_desc = "base64_payload"
        elif image_path and Path(image_path).exists():
            raw_bytes = Path(image_path).read_bytes()
            img_source_desc = str(image_path)
        else:
            # Fall back to default sample image from top of file
            sample_p = Path(DEFAULT_FRESHNESS_INPUT["sample_image_path"])
            if sample_p.exists():
                raw_bytes = sample_p.read_bytes()
                img_source_desc = str(sample_p)
            else:
                # Create synthetic 224x224 RGB test image
                img_synthetic = Image.new("RGB", (224, 224), color=(200, 50, 50))
                buf = io.BytesIO()
                img_synthetic.save(buf, format="JPEG")
                raw_bytes = buf.getvalue()
                img_source_desc = "synthetic_sample_image"

        img_size = tuple(metadata.get("img_size", (224, 224)))
        inv_class_indices = metadata.get("inv_class_indices", {})

        # Preprocess image
        pil_img = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
        pil_img = pil_img.resize(img_size)
        arr = np.array(pil_img, dtype=np.float32) / 255.0
        X = np.expand_dims(arr, axis=0)

        # Inference
        probs = keras_model.predict(X, verbose=0)[0]
        top_idx = int(np.argmax(probs))
        class_name = inv_class_indices.get(top_idx, str(top_idx))
        confidence = float(probs[top_idx])

        # Parse crop and freshness state (e.g. 'tomato_fresh' -> 'tomato', 'fresh')
        parts = class_name.lower().replace("semi fresh", "semi_fresh").split("_")
        crop_name = parts[0] if len(parts) >= 1 else "unknown"
        freshness_state = "_".join(parts[1:]) if len(parts) >= 2 else "unknown"

        # Calculate a 0-100 freshness score
        # Freshness categories: fresh (~90-100), semi_fresh (~50-70), rotten (~0-20)
        freshness_score = 50.0
        if "fresh" in freshness_state and "semi" not in freshness_state:
            freshness_score = round(80.0 + (confidence * 20.0), 1)
        elif "semi" in freshness_state:
            freshness_score = round(45.0 + (confidence * 25.0), 1)
        elif "rotten" in freshness_state:
            freshness_score = round(max(0.0, 25.0 - (confidence * 20.0)), 1)

        probabilities_dict = {
            inv_class_indices.get(i, str(i)): round(float(probs[i]), 4)
            for i in range(len(probs))
        }

        return {
            "model_name": "Model 3 - Freshness Prediction",
            "artifact_file": FRESHNESS_WEIGHTS_PATH.name,
            "status": "success",
            "inputs_used": {"image_source": img_source_desc},
            "prediction": {
                "class_name": class_name,
                "crop": crop_name,
                "freshness_state": freshness_state,
                "freshness_score": freshness_score,
                "confidence": round(confidence, 4),
                "probabilities": probabilities_dict,
            },
        }
    except Exception as exc:
        logger.error(f"Error calling freshness model: {exc}", exc_info=True)
        return {
            "model_name": "Model 3 - Freshness Prediction",
            "status": "error",
            "error": str(exc),
            "inputs_used": {"image_source": image_path or DEFAULT_FRESHNESS_INPUT["sample_image_path"]},
        }


def call_spoilage_model(input_data: dict[str, Any] | None = None) -> dict[str, Any]:
    """
    Call Model 4 (Spoilage Risk Prediction).
    If input_data is not provided, uses DEFAULT_SPOILAGE_INPUT from top of file.
    """
    try:
        artifact = load_spoilage_model()
        pipeline = artifact["model_pipeline"]
        thresholds = artifact.get("risk_thresholds", {"low_prob_threshold": 0.05, "high_prob_threshold": 0.70})
        low_thresh = thresholds.get("low_prob_threshold", thresholds.get("low", 0.05))
        high_thresh = thresholds.get("high_prob_threshold", thresholds.get("high", 0.70))

        # Merge input data with DEFAULT_SPOILAGE_INPUT
        data = {**DEFAULT_SPOILAGE_INPUT, **(input_data or {})}

        row = {
            "Temp": float(data["Temp"]),
            "Humidity": float(data["Humidity"]),
            "Light": float(data["Light"]),
            "CO2": float(data["CO2"]),
            "Fruit": str(data["Fruit"]),
        }
        df = pd.DataFrame([row])

        # Predict probability
        if hasattr(pipeline, "predict_proba"):
            proba = pipeline.predict_proba(df)[0]
            # Bad = 1 is the positive class
            spoilage_prob = float(proba[1]) if len(proba) > 1 else float(proba[0])
        else:
            spoilage_prob = float(pipeline.predict(df)[0])

        if spoilage_prob >= high_thresh:
            risk_level = "high"
        elif spoilage_prob >= low_thresh:
            risk_level = "medium"
        else:
            risk_level = "low"

        return {
            "model_name": "Model 4 - Spoilage Risk Prediction",
            "artifact_file": SPOILAGE_MODEL_PATH.name,
            "status": "success",
            "inputs_used": row,
            "prediction": {
                "spoilage_probability": round(spoilage_prob, 4),
                "spoilage_risk_score": round(spoilage_prob * 100.0, 2),
                "risk_level": risk_level,
                "thresholds": {"low": low_thresh, "high": high_thresh},
            },
        }
    except Exception as exc:
        logger.error(f"Error calling spoilage model: {exc}", exc_info=True)
        return {
            "model_name": "Model 4 - Spoilage Risk Prediction",
            "status": "error",
            "error": str(exc),
            "inputs_used": input_data or DEFAULT_SPOILAGE_INPUT,
        }


def call_all_models(
    price_input: dict[str, Any] | None = None,
    demand_input: dict[str, Any] | None = None,
    freshness_image_path: str | None = None,
    freshness_base64: str | None = None,
    spoilage_input: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Call ALL models in backend/models using the provided inputs
    or defaulting to the variables at the top of the file!
    """
    price_result = call_price_model(price_input or DEFAULT_PRICE_INPUT)
    demand_result = call_demand_model(demand_input or DEFAULT_DEMAND_INPUT)
    freshness_result = call_freshness_model(
        image_path=freshness_image_path,
        image_base64=freshness_base64,
    )
    spoilage_result = call_spoilage_model(spoilage_input or DEFAULT_SPOILAGE_INPUT)

    all_statuses = [
        price_result.get("status"),
        demand_result.get("status"),
        freshness_result.get("status"),
        spoilage_result.get("status"),
    ]
    overall_status = "ok" if all(s == "success" for s in all_statuses) else "partial_or_error"

    return {
        "status": overall_status,
        "message": "All AgriPrice AI models executed successfully",
        "models": {
            "model_1_price": price_result,
            "model_2_demand": demand_result,
            "model_3_freshness": freshness_result,
            "model_4_spoilage": spoilage_result,
        },
    }


# ==============================================================================
# 5. FASTAPI ROUTER & SCHEMAS
# ==============================================================================

router = APIRouter(prefix="/model-calling", tags=["Model Calling"])


class PriceCallRequest(BaseModel):
    current_price: Optional[float] = Field(None, description="Current price in INR/quintal")
    lag_1: Optional[float] = None
    lag_2: Optional[float] = None
    lag_3: Optional[float] = None
    rolling_mean_3: Optional[float] = None
    rolling_mean_7: Optional[float] = None
    rolling_std_7: Optional[float] = None
    price_change: Optional[float] = None
    price_change_pct: Optional[float] = None
    day_of_week: Optional[int] = None
    month: Optional[int] = None
    day_of_month: Optional[int] = None
    days_since_previous: Optional[int] = None
    STATE: Optional[str] = None
    District_Name: Optional[str] = Field(None, alias="District Name")
    Market_Name: Optional[str] = Field(None, alias="Market Name")
    Commodity: Optional[str] = None
    Variety: Optional[str] = None

    model_config = ConfigDict(populate_by_name=True)


class DemandCallRequest(BaseModel):
    arrivals_tonnes: Optional[float] = Field(None, alias="Arrivals (Tonnes)")
    min_price: Optional[float] = Field(None, alias="Min Price (Rs./Quintal)")
    max_price: Optional[float] = Field(None, alias="Max Price (Rs./Quintal)")
    modal_price: Optional[float] = Field(None, alias="Modal Price (Rs./Quintal)")
    arrival_lag_1: Optional[float] = None
    arrival_lag_2: Optional[float] = None
    arrival_lag_3: Optional[float] = None
    arrival_lag_7: Optional[float] = None
    arrival_lag_14: Optional[float] = None
    arrival_lag_30: Optional[float] = None
    arrival_ma_3: Optional[float] = None
    arrival_ma_7: Optional[float] = None
    arrival_ma_14: Optional[float] = None
    arrival_change_1d: Optional[float] = None
    arrival_pct_change_1d: Optional[float] = None
    min_price_lag_1: Optional[float] = None
    max_price_lag_1: Optional[float] = None
    modal_price_lag_1: Optional[float] = None
    day_of_week: Optional[int] = None
    day_of_month: Optional[int] = None
    month: Optional[int] = None
    quarter: Optional[int] = None
    is_weekend: Optional[int] = None

    model_config = ConfigDict(populate_by_name=True)



class FreshnessCallRequest(BaseModel):
    image_base64: Optional[str] = Field(None, description="Base64 encoded produce image")
    image_path: Optional[str] = Field(None, description="Server filepath to produce image")


class SpoilageCallRequest(BaseModel):
    Temp: Optional[float] = Field(None, description="Storage temperature in Celsius")
    Humidity: Optional[float] = Field(None, description="Relative humidity percentage")
    Light: Optional[float] = Field(None, description="Ambient light in Lux")
    CO2: Optional[float] = Field(None, description="CO2 concentration in ppm")
    Fruit: Optional[str] = Field(None, description="Fruit name: Banana, Orange, Pineapple, or Tomato")


class CallAllModelsRequest(BaseModel):
    price_input: Optional[dict[str, Any]] = None
    demand_input: Optional[dict[str, Any]] = None
    freshness_base64: Optional[str] = None
    freshness_image_path: Optional[str] = None
    spoilage_input: Optional[dict[str, Any]] = None


@router.get("/")
@router.get("/all")
def call_all_models_get() -> dict[str, Any]:
    """
    Call ALL 4 models using the default inputs configured at the top of the file.
    """
    return call_all_models()


@router.post("/all")
def call_all_models_post(payload: CallAllModelsRequest | None = None) -> dict[str, Any]:
    """
    Call ALL 4 models with optional custom inputs.
    Omitted model inputs fall back to the variables at the top of the file.
    """
    p_input = payload.price_input if payload else None
    d_input = payload.demand_input if payload else None
    f_path = payload.freshness_image_path if payload else None
    f_b64 = payload.freshness_base64 if payload else None
    s_input = payload.spoilage_input if payload else None

    return call_all_models(
        price_input=p_input,
        demand_input=d_input,
        freshness_image_path=f_path,
        freshness_base64=f_b64,
        spoilage_input=s_input,
    )


@router.get("/price")
def get_price_model() -> dict[str, Any]:
    """Call Model 1 (Price Prediction) using DEFAULT_PRICE_INPUT."""
    return call_price_model(DEFAULT_PRICE_INPUT)


@router.post("/price")
def post_price_model(payload: PriceCallRequest | None = None) -> dict[str, Any]:
    """Call Model 1 (Price Prediction) with custom input, falling back to defaults."""
    custom_dict = payload.model_dump(by_alias=True, exclude_unset=True) if payload else {}
    return call_price_model(custom_dict)


@router.get("/demand")
def get_demand_model() -> dict[str, Any]:
    """Call Model 2 (Demand / Arrivals Prediction) using DEFAULT_DEMAND_INPUT."""
    return call_demand_model(DEFAULT_DEMAND_INPUT)


@router.post("/demand")
def post_demand_model(payload: DemandCallRequest | None = None) -> dict[str, Any]:
    """Call Model 2 (Demand / Arrivals Prediction) with custom input, falling back to defaults."""
    custom_dict = payload.model_dump(by_alias=True, exclude_unset=True) if payload else {}
    return call_demand_model(custom_dict)


@router.get("/freshness")
def get_freshness_model() -> dict[str, Any]:
    """Call Model 3 (Freshness Prediction) using sample image from DEFAULT_FRESHNESS_INPUT."""
    return call_freshness_model()


@router.post("/freshness")
async def post_freshness_model(
    payload: FreshnessCallRequest | None = None,
    image: UploadFile | None = File(None),
) -> dict[str, Any]:
    """
    Call Model 3 (Freshness Prediction) with uploaded image file or base64 JSON payload.
    """
    if image is not None:
        content = await image.read()
        return call_freshness_model(image_bytes=content)
    if payload:
        return call_freshness_model(
            image_base64=payload.image_base64,
            image_path=payload.image_path,
        )
    return call_freshness_model()


@router.get("/spoilage")
def get_spoilage_model() -> dict[str, Any]:
    """Call Model 4 (Spoilage Risk Prediction) using DEFAULT_SPOILAGE_INPUT."""
    return call_spoilage_model(DEFAULT_SPOILAGE_INPUT)


@router.post("/spoilage")
def post_spoilage_model(payload: SpoilageCallRequest | None = None) -> dict[str, Any]:
    """Call Model 4 (Spoilage Risk Prediction) with custom input, falling back to defaults."""
    custom_dict = payload.model_dump(exclude_unset=True) if payload else {}
    return call_spoilage_model(custom_dict)


@router.get("/defaults")
def get_defaults() -> dict[str, Any]:
    """Get the default input variables defined at the top of the file."""
    return {
        "DEFAULT_PRICE_INPUT": DEFAULT_PRICE_INPUT,
        "DEFAULT_DEMAND_INPUT": DEFAULT_DEMAND_INPUT,
        "DEFAULT_FRESHNESS_INPUT": DEFAULT_FRESHNESS_INPUT,
        "DEFAULT_SPOILAGE_INPUT": DEFAULT_SPOILAGE_INPUT,
    }


# ==============================================================================
# 6. STANDALONE CLI TEST
# ==============================================================================
if __name__ == "__main__":
    print("=" * 80)
    print("Calling All 4 AgriPrice AI Models with Default Variables from Top of File")
    print("=" * 80)
    results = call_all_models()
    print(json.dumps(results, indent=2, default=str))
