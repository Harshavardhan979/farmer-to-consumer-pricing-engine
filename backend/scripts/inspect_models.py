# backend/scripts/inspect_models.py
import os
import sys
import pickle

import joblib

MODELS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "models"))

def print_separator(title=""):
    print("\n" + "=" * 70)
    if title:
        print(f" {title.upper()} ".center(70, "="))
        print("=" * 70)

def inspect_dict(d, depth=1):
    indent = "│   " * depth
    print(f"{indent}├── Dictionary Keys ({len(d)} keys):")
    for k, v in d.items():
        v_type = type(v).__name__
        if isinstance(v, (list, tuple)):
            print(f"{indent}│   ├── key: '{k}' | type: {v_type} | length: {len(v)}")
            if len(v) > 0 and len(v) <= 30:
                print(f"{indent}│   │   └── items: {v}")
            elif len(v) > 30:
                print(f"{indent}│   │   └── sample (first 5): {v[:5]}")
        elif isinstance(v, dict):
            print(f"{indent}│   ├── key: '{k}' | type: dict")
            inspect_dict(v, depth + 1)
        else:
            print(f"{indent}│   ├── key: '{k}' | type: {v_type} | value: {v}")

def inspect_pkl(file_path):
    file_name = os.path.basename(file_path)
    print_separator(f"MODEL: {file_name}")
    print("├── Artifact Type: .pkl / .joblib")
    
    try:
        if file_name == "demand_model.pkl":
            obj = joblib.load(file_path)
        else:
            with open(file_path, "rb") as f:
                obj = pickle.load(f)
    except Exception as e:
        print(f"└── ERROR loading pickle file: {e}")
        return

    print(f"├── Root Object Type: {type(obj).__module__}.{type(obj).__name__}")

    if isinstance(obj, dict):
        inspect_dict(obj)
    elif hasattr(obj, "__dict__"):
        print("├── Object Attributes:")
        inspect_dict(obj.__dict__)
    else:
        print(f"└── Object Representation: {repr(obj)[:300]}")

def inspect_h5(file_path):
    file_name = os.path.basename(file_path)
    print_separator(f"MODEL: {file_name}")
    print("├── Artifact Type: .h5 (Keras / HDF5)")
    print(f"├── File Size: {os.path.getsize(file_path) / (1024*1024):.2f} MB")
    print("└── Note: .h5 detailed layer structure will be mapped during framework initialization.")

def main():
    print(f"Python Executable: {sys.executable}")
    print(f"Python Version: {sys.version}")
    
    if not os.path.exists(MODELS_DIR):
        print(f"\nDirectory '{MODELS_DIR}' does not exist. Place your models in 'backend/models/'")
        return

    files = [f for f in os.listdir(MODELS_DIR) if f.endswith(('.pkl', '.h5', '.joblib'))]
    
    if not files:
        print(f"\nNo model files (.pkl, .h5, .joblib) found in '{MODELS_DIR}'")
        return

    print_separator(f"FOUND {len(files)} MODEL ARTIFACTS")
    for f in files:
        print(f" - {f}")

    for file_name in sorted(files):
        full_path = os.path.join(MODELS_DIR, file_name)
        if file_name.endswith('.h5'):
            inspect_h5(full_path)
        else:
            inspect_pkl(full_path)

    print_separator("INSPECTION COMPLETE")

if __name__ == "__main__":
    main()
