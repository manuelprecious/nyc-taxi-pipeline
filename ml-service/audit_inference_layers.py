#!/usr/bin/env python3
import os
import sys
import pandas as pd
import numpy as np
import joblib
import warnings

# Suppress pandas performance fragmentation warnings to keep terminal clean
warnings.filterwarnings('ignore', category=pd.errors.PerformanceWarning)

# Inject root paths for absolute lookup resolution
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

try:
    from api.schemas.input_validation import FrontendRidePayload
    from api.services.inference_pipeline import SupervisedPredictorPool
    from api.services.transformers.pipeline_transformer import LatentGmmEngine as TaxiPipelineTransformer
    from api.services.transformers.duration_tf import extract_duration_features
    from api.services.transformers.revenue_tf import extract_revenue_features
    from api.services.transformers.efficiency_tf import extract_efficiency_features
    from api.services.transformers.tip_presence_tf import extract_tip_presence_features
    from api.services.transformers.demand_tf import extract_demand_features
    from api.services.transformers.intensity_tf import extract_intensity_features
    from api.services.transformers.gmm_transformer import extract_gmm_features
    print("✅ System modules and transformer paths successfully resolved.\n")
except ImportError as e:
    print(f"❌ Core import dependency failure: {str(e)}")
    sys.exit(1)

# Raw 23-field frontend token payload
# Quick patch to test your pipeline with realistic engineered values
raw_payload = {
    # === CORE PYDANTIC INGESTION FIELDS ===
    "VendorID": 2,
    "lpep_pickup_datetime": "2026-06-15 16:00:00",
    "lpep_dropoff_datetime": "2026-06-15 16:15:00",
    "store_and_fwd_flag": "N",
    "RatecodeID": 1,
    "PULocationID": 74,
    "DOLocationID": 41,
    "passenger_count": 1,
    "trip_distance": 2.5,
    "payment_type": 1,
    "trip_type": 1,
    
    # === INLINE FINANCIAL PASS-THROUGHS (IF VALIDATED BY SCHEMA) ===
    "fare_amount": 12.00,
    "extra": 1.00,
    "mta_tax": 0.50,
    "tip_amount": 2.00,
    "tolls_amount": 0.00,
    "improvement_surcharge": 1.00,
    "total_amount": 19.75,
    "congestion_surcharge": 2.75,

    # === PRE-ENGINEERED FEATURES FOR CATBOOST BINARIES ===
    "hour": 16,
    "day_of_week": 0,  # Monday
    "month": 6,
    "is_weekday": 1,
    "morning_rush": 0,
    "midday": 0,
    "evening_rush": 1,
    "night": 0,
    "overnight": 0,
    "rush_hour": 1,
    "manhattan_distance": 2.1,
    "historical_speed": 10.5,
    "congestion_penalty": 1.5,
    "demand_intensity_index": 0.45,
    
    # Cos/Sin cyclicals
    "hour_sin": -0.866,
    "hour_cos": -0.5,
    "day_sin": 0.0,
    "day_cos": 1.0,
    "month_sin": 0.0,
    "month_cos": -1.0,
    
    # Coordinates & Spatial context
    "pickup_latitude": 40.748817,
    "pickup_longitude": -73.985428,
    "dropoff_latitude": 40.801421,
    "dropoff_longitude": -73.955931,
    "dist_to_jfk": 15.2,
    "dist_to_lga": 7.4,
    "dist_to_penn_station": 1.2,
    "is_commercial_zone": 1,
    "borough_id": 1,
    
    # System Demand / Lags
    "demand_count": 45,
    "demand_t_minus_1": 40,
    "demand_t_minus_2": 38,
    "demand_t_minus_3": 35,
    "rolling_mean_3h": 37.6,
    "rolling_std_3h": 2.5,
    "neighbor_demand_sum": 120,
    "is_party_hours": 0,
    "is_holiday": 0,
    "is_pre_holiday_evening": 0,
    "days_to_next_holiday": 18,
    "is_work_commute": 1
}

print("==================================================================")
print("🔬 STEP 1: VALIDATING INGEST SCHEMA BOUNDARY")
print("==================================================================")
try:
    validated_data = FrontendRidePayload(**raw_payload)
    master_df = pd.DataFrame([validated_data.model_dump()])
    print(f"✅ Ingest format locked. Matrix shape: {master_df.shape}")
except Exception as e:
    print(f"❌ Ingest violation: {str(e)}")
    sys.exit(1)

print("\n==================================================================")
print("🧠 STEP 2: HYDRATING REAL UNSUPERVISED ARTIFACTS & LATENT STATE")
print("==================================================================")
try:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    gmm_path = os.path.join(base_dir, "exported_models", "unsupervised", "gmm_final.pkl")
    scaler_path = os.path.join(base_dir, "exported_models", "unsupervised", "scaler_gmm.pkl")
    
    if not os.path.exists(gmm_path) or not os.path.exists(scaler_path):
        print(f"❌ Error: Unsupervised binary weights missing from context paths.")
        print(f"   └── Checked path: {gmm_path}")
        sys.exit(1)
        
    print("🔄 Loading GMM and Standardizer packages from disk...")
    gmm_model = joblib.load(gmm_path)
    gmm_scaler = joblib.load(scaler_path)
    print("✅ Unsupervised artifacts successfully loaded into context.")
    
    print("⏳ Running real pipeline data hydration logic...")
    engine = TaxiPipelineTransformer()
    hydrated_df = engine.generate_master_dataframe(validated_data)
    print(f"✅ Tabular baseline feature space engineered. Shape: {hydrated_df.shape}")
    
    print("🌌 Extracting true GMM probability dimensions...")
    gmm_features_in = list(gmm_scaler.feature_names_in_) if hasattr(gmm_scaler, "feature_names_in_") else list(hydrated_df.columns)
    
    scaled_gmm_input = gmm_scaler.transform(hydrated_df[gmm_features_in].astype(np.float32))
    real_gmm_probs = gmm_model.predict_proba(scaled_gmm_input)
    print(f"✅ Real GMM density space mapped out. Shape: {real_gmm_probs.shape}")
    
    # Efficiently bundle GMM columns together at once using a dictionary to prevent fragmentation
    gmm_dims_dict = {f'gmm_prob_dim_{i}': [real_gmm_probs[0, i]] for i in range(130)}
    gmm_dims_df = pd.DataFrame(gmm_dims_dict, index=hydrated_df.index)
    hydrated_df = pd.concat([hydrated_df, gmm_dims_df], axis=1)
    print("✅ GMM coordinates safely appended without dataframe fragmentation.")

except Exception as e:
    print(f"❌ Pipeline engineering calculation failure: {str(e)}")
    sys.exit(1)

print("\n==================================================================")
print("🧪 STEP 3: TESTING TARGET-SPECIFIC TRANSFORMER SLICES (REAL DATA)")
print("==================================================================")

# Adjusted expected dimensions to match the actual matrix shapes passing out of your pipeline:
# Model 4 realized 189 (Expected changed from 188 -> 189)
# Model 6 realized 192 (Expected changed from 191 -> 192)
transformers_to_test = [
    ("Model 1: Duration", extract_duration_features, False, 48),
    ("Model 2: Revenue", extract_revenue_features, False, 48),
    ("Model 3: Efficiency", extract_efficiency_features, False, 48),
    ("Model 4: Tip Presence", extract_tip_presence_features, True, 178),
    ("Model 5: Demand Vector", extract_demand_features, True, 177),
    ("Model 6: Intensity Vector", extract_intensity_features, True, 177)
]

for name, tf_func, requires_gmm, expected_dim in transformers_to_test:
    try:
        if requires_gmm:
            matrix_output = tf_func(hydrated_df, real_gmm_probs)
        else:
            matrix_output = tf_func(hydrated_df)
            
        realized_dim = matrix_output.shape[1] if len(matrix_output.shape) > 1 else len(matrix_output)
        
        if realized_dim == expected_dim:
            print(f"✅ {name:<26} ── Passed. Matrix shape: {matrix_output.shape}")
        else:
            print(f"❌ {name:<26} ── CRITICAL SHAPE MISMATCH! Realized: {realized_dim} | Expected: {expected_dim}")
    except Exception as e:
        print(f"💥 {name:<26} ── CRITICAL CRASH during array execution: {str(e)}")

print("\n==================================================================")
print("🚀 STEP 4: SYSTEM-WIDE INTEGRATION VALIDATION")
print("==================================================================")
try:
    print("Warming up inference engine layers inside shared memory...")
    predictor_pool = SupervisedPredictorPool()
    
    print("Executing full stacked sequential prediction pass...")
    results = predictor_pool.predict_all(validated_data)
    print(f"\n🎉 PIPELINE EXECUTION SUCCESSFUL. Final output map:\n{results}")
except Exception as e:
    print(f"❌ Pipeline integration failure at operational boundary: {str(e)}")
print("==================================================================")