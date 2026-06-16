#!/usr/bin/env python3
import os
import sys

try:
    from catboost import CatBoostRegressor
except ImportError:
    print("❌ Error: 'catboost' library not found in this environment.")
    sys.exit(1)

# Resolve paths
base_dir = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(base_dir, "exported_models", "supervised", "production_model_2_revenue.cbm")

if not os.path.exists(model_path):
    print(f"❌ Error: Model binary not found at: {model_path}")
    sys.exit(1)

print("🔄 Loading native CatBoost revenue model...")
model = CatBoostRegressor()
model.load_model(model_path)

# Extraction fix for native CBM objects
trained_features = model.feature_names_

if trained_features:
    print(f"\n📊 Total features expected by this model: {len(trained_features)}")
    print("==================================================================")
    print("📋 COMPLETE LIST OF TRAINED FEATURES:")
    print("==================================================================")
    for idx, feature in enumerate(trained_features, start=1):
        print(f"{idx:03d}. {feature}")
    print("==================================================================")
else:
    print("❌ Model loaded, but feature names could not be found in metadata.")