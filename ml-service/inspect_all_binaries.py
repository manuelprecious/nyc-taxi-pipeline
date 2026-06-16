# /home/nyc-taxi-pipeline/ml-service/inspect_all_binaries.py
import os
import pandas as pd
from catboost import CatBoostRegressor, CatBoostClassifier

# The exact 6 production model binaries from your directory structure
MODEL_PATHS = {
    'Model 1: Duration': 'exported_models/supervised/production_model_1_duration.cbm',
    'Model 2: Revenue': 'exported_models/supervised/production_model_2_revenue.cbm',
    'Model 3: Efficiency': 'exported_models/supervised/production_model_3_efficiency.cbm',
    'Model 4: Tip Classifier': 'exported_models/supervised/production_model_4_tip_classifier.cbm',
    'Model 5: Demand': 'exported_models/supervised/production_model_5_demand.cbm',
    'Model 6: Intensity': 'exported_models/supervised/production_model_6_intensity.cbm'
}

# The complete list of suspected target leakage variables across the entire stack
LEAKAGE_CANDIDATES = [
    # Primary Targets / Post-ride values
    'trip_duration_minutes', 'trip_duration', 'fare_amount', 'total_amount', 
    'tip_amount', 'tip_pct', 'efficiency_score',
    # Financial Surcharges
    'congestion_surcharge', 'mta_tax', 'extra', 'improvement_surcharge'
]

print("==================================================================")
print("🔮 PRODUCTION BINARY SOURCE-OF-TRUTH SCHEMA INSPECTION")
print("==================================================================")

all_model_features = {}

for model_name, relative_path in MODEL_PATHS.items():
    # Construct paths dynamically safely relative to current execution context
    base_dir = os.path.dirname(os.path.abspath(__file__))
    absolute_path = os.path.join(base_dir, relative_path)
    
    if not os.path.exists(absolute_path):
        print(f"❌ File not found for '{model_name}': {relative_path}")
        continue
        
    # Model 4 is your binary classifier; all others are regressions/vectors
    if 'Classifier' in model_name or 'tip_classifier' in relative_path:
        model = CatBoostClassifier()
    else:
        model = CatBoostRegressor()
        
    try:
        model.load_model(absolute_path)
        trained_features = model.feature_names_
        feature_count = len(trained_features)
        all_model_features[model_name] = trained_features
        
        print(f"\n📦 {model_name} | Total Features: {feature_count}")
        print(f"📂 Path: {relative_path}")
        
        # Cross-reference embedded array with leakage list
        found_leaks = [feat for feat in trained_features if feat in LEAKAGE_CANDIDATES]
        
        if found_leaks:
            print(f"🚨 TARGET LEAKAGE DETECTED: {found_leaks}")
        else:
            print("✅ Clean! No baseline financial leakage features found inside this weight file.")
            
        print(f"📋 Feature List:")
        print(list(trained_features))
        print("-" * 66)
        
    except Exception as e:
        print(f"💥 Failed to read weights for {model_name}: {str(e)}")

print("\n==================================================================")
print("🎯 INSPECTION COMPLETE")
print("==================================================================")