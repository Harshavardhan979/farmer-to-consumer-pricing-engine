"""
Model-calling entry point matching exact filename 'model-calling.py'.
Re-exports and runs everything from model_calling.py.
"""
import sys
from pathlib import Path

# Ensure backend root is in sys.path
backend_dir = Path(__file__).resolve().parent.parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.ml.model_calling import (  # noqa: F401, E402
    DEFAULT_DEMAND_INPUT,
    DEFAULT_FRESHNESS_INPUT,
    DEFAULT_PRICE_INPUT,
    DEFAULT_SPOILAGE_INPUT,
    call_all_models,
    call_demand_model,
    call_freshness_model,
    call_price_model,
    call_spoilage_model,
    router,
)

if __name__ == "__main__":
    import json
    print("=" * 80)
    print("Calling All 4 AgriPrice AI Models from model-calling.py")
    print("=" * 80)
    results = call_all_models()
    print(json.dumps(results, indent=2, default=str))
