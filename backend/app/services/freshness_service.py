from __future__ import annotations

import io
from dataclasses import dataclass
from typing import Any

import numpy as np
from PIL import Image

from app.core.config import settings
from app.ml.registry import model_registry
from app.models.enums import PredictionModelType


@dataclass
class FreshnessPredictionOutput:
    class_name: str
    crop: str
    freshness_state: str
    confidence: float
    probabilities: dict[str, float]
    status: str
    error: str | None = None


def _parse_class_name(class_name: str) -> tuple[str, str]:
    """Parse 'tomato_fresh' -> ('tomato', 'fresh')."""
    parts = class_name.lower().replace("semi fresh", "semi_fresh").split("_")
    if len(parts) >= 2:
        crop = parts[0]
        state = "_".join(parts[1:])
        state = state.replace("semi_fresh", "semi_fresh")
        return crop, state
    return class_name, "unknown"


def _preprocess_image(image_bytes: bytes, img_size: tuple[int, int]) -> np.ndarray:
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize(img_size)
    arr = np.array(img, dtype=np.float32)

    mode = settings.FRESHNESS_PREPROCESSING_MODE
    if mode == "divide_255":
        arr = arr / 255.0
    # Other modes can be added when training pipeline is validated

    return np.expand_dims(arr, axis=0)


def predict_freshness(image_bytes: bytes) -> FreshnessPredictionOutput:
    bundle = model_registry.load(PredictionModelType.freshness)
    if bundle is None:
        return FreshnessPredictionOutput(
            class_name="",
            crop="",
            freshness_state="",
            confidence=0,
            probabilities={},
            status="model_unavailable",
            error="Freshness model not loaded (tensorflow may be missing)",
        )

    metadata = bundle["metadata"]
    keras_model = bundle.get("keras_model")
    if keras_model is None:
        return FreshnessPredictionOutput(
            class_name="",
            crop="",
            freshness_state="",
            confidence=0,
            probabilities={},
            status="model_unavailable",
            error="Keras model weights not loaded",
        )

    img_size = tuple(metadata.get("img_size", (224, 224)))
    inv_class_indices = metadata.get("inv_class_indices", {})

    try:
        X = _preprocess_image(image_bytes, img_size)
        probs = keras_model.predict(X, verbose=0)[0]
        class_idx = int(np.argmax(probs))
        class_name = inv_class_indices.get(class_idx, str(class_idx))
        crop, freshness_state = _parse_class_name(class_name)
        confidence = float(probs[class_idx])

        probabilities = {
            inv_class_indices.get(i, str(i)): float(probs[i])
            for i in range(len(probs))
        }

        return FreshnessPredictionOutput(
            class_name=class_name,
            crop=crop,
            freshness_state=freshness_state,
            confidence=round(confidence, 4),
            probabilities=probabilities,
            status="ok",
        )
    except Exception as exc:
        return FreshnessPredictionOutput(
            class_name="",
            crop="",
            freshness_state="",
            confidence=0,
            probabilities={},
            status="error",
            error=str(exc),
        )
