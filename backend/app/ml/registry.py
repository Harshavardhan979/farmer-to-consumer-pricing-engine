from __future__ import annotations

import logging
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import joblib

from app.core.config import settings
from app.models.enums import PredictionModelType

logger = logging.getLogger(__name__)

ARTIFACT_FILES: dict[PredictionModelType, dict[str, str]] = {
    PredictionModelType.price: {"artifact": "price_model-model-1.pkl"},
    PredictionModelType.demand: {"artifact": "demand_model.pkl"},
    PredictionModelType.freshness: {
        "metadata": "freshness_model-model-3.pkl",
        "weights": "freshness_model-model-3.h5",
    },
    PredictionModelType.spoilage: {"artifact": "spoilage_model-model-4.pkl"},
}


@dataclass
class ModelLoadStatus:
    model_type: str
    loaded: bool
    artifact_path: str | None = None
    warnings: list[str] = field(default_factory=list)
    error: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class ModelRegistry:
    """Centralized model loader — loads artifacts once and caches them."""

    def __init__(self, models_dir: Path) -> None:
        self.models_dir = models_dir
        self._cache: dict[PredictionModelType, Any] = {}
        self._status: dict[PredictionModelType, ModelLoadStatus] = {}
        self._keras_model: Any = None

    def _record_status(
        self,
        model_type: PredictionModelType,
        loaded: bool,
        artifact_path: str | None = None,
        error: str | None = None,
        load_warnings: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        self._status[model_type] = ModelLoadStatus(
            model_type=model_type.value,
            loaded=loaded,
            artifact_path=artifact_path,
            warnings=load_warnings or [],
            error=error,
            metadata=metadata or {},
        )

    def load(self, model_type: PredictionModelType) -> Any | None:
        if model_type in self._cache:
            return self._cache[model_type]

        files = ARTIFACT_FILES.get(model_type)
        if not files:
            self._record_status(model_type, False, error="Unknown model type")
            return None

        if model_type == PredictionModelType.freshness:
            return self._load_freshness(files)

        artifact_name = files.get("artifact")
        if not artifact_name:
            self._record_status(model_type, False, error="No artifact configured")
            return None

        path = self.models_dir / artifact_name
        if not path.exists():
            self._record_status(
                model_type, False, str(path), error=f"Artifact not found: {path}"
            )
            return None

        load_warnings: list[str] = []
        try:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                artifact = joblib.load(path)
                for w in caught:
                    msg = str(w.message)
                    load_warnings.append(msg)
                    logger.warning("Model load warning [%s]: %s", model_type.value, msg)

            self._cache[model_type] = artifact
            meta: dict[str, Any] = {}
            if isinstance(artifact, dict):
                if "feature_columns" in artifact:
                    meta["feature_columns"] = artifact["feature_columns"]
                if "categorical_columns" in artifact:
                    meta["categorical_columns"] = artifact["categorical_columns"]
                if "feature_names" in artifact:
                    meta["feature_names"] = artifact["feature_names"]
                if "target" in artifact:
                    meta["target"] = artifact["target"]

            self._record_status(model_type, True, str(path), load_warnings=load_warnings, metadata=meta)
            logger.info("Loaded model %s from %s", model_type.value, path)
            return artifact
        except Exception as exc:
            self._record_status(model_type, False, str(path), error=str(exc))
            logger.error("Failed to load model %s: %s", model_type.value, exc)
            return None

    def _load_freshness(self, files: dict[str, str]) -> dict[str, Any] | None:
        meta_path = self.models_dir / files["metadata"]
        weights_path = self.models_dir / files["weights"]

        if not meta_path.exists() or not weights_path.exists():
            self._record_status(
                PredictionModelType.freshness,
                False,
                str(meta_path),
                error=f"Freshness artifacts missing: {meta_path}, {weights_path}",
            )
            return None

        load_warnings: list[str] = []
        try:
            metadata = joblib.load(meta_path)
            keras_model = None
            try:
                import tensorflow as tf  # noqa: PLC0415

                keras_model = tf.keras.models.load_model(weights_path, compile=False)
                self._keras_model = keras_model
            except ImportError:
                load_warnings.append(
                    "tensorflow not installed; freshness inference unavailable"
                )
            except Exception as exc:
                load_warnings.append(f"Keras model load failed: {exc}")

            bundle = {"metadata": metadata, "keras_model": keras_model, "weights_path": str(weights_path)}
            self._cache[PredictionModelType.freshness] = bundle
            self._record_status(
                PredictionModelType.freshness,
                keras_model is not None,
                str(meta_path),
                load_warnings=load_warnings,
                metadata={
                    "img_size": metadata.get("img_size"),
                    "n_classes": len(metadata.get("class_indices", {})),
                },
            )
            return bundle
        except Exception as exc:
            self._record_status(PredictionModelType.freshness, False, str(meta_path), error=str(exc))
            return None

    def get_status(self, model_type: PredictionModelType | None = None) -> list[ModelLoadStatus]:
        if model_type:
            status = self._status.get(model_type)
            return [status] if status else []
        return list(self._status.values())

    def health_check(self) -> dict[str, Any]:
        """Attempt to load all models and return health summary."""
        results: list[dict[str, Any]] = []
        for mt in ARTIFACT_FILES:
            artifact = self.load(mt)
            status = self._status.get(mt)
            results.append(
                {
                    "model": mt.value,
                    "loaded": artifact is not None,
                    "artifact_path": status.artifact_path if status else None,
                    "warnings": status.warnings if status else [],
                    "error": status.error if status else None,
                    "metadata": status.metadata if status else {},
                }
            )
        all_loaded = all(r["loaded"] for r in results)
        any_warnings = any(r["warnings"] for r in results)
        return {
            "status": "ok" if all_loaded else "degraded",
            "sklearn_note": "Price model pickled with sklearn 1.8.0; runtime uses installed sklearn version",
            "models": results,
            "has_warnings": any_warnings,
        }


model_registry = ModelRegistry(settings.models_path)
