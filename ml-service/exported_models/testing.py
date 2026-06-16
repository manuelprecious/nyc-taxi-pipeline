#!/usr/bin/env python3
import os
import joblib
from catboost import CatBoost

# Relative paths based on your tree layout
SUPERVISED_DIR = "./supervised"
UNSUPERVISED_DIR = "./unsupervised"

supervised_models = [
    "production_model_1_duration.cbm",
    "production_model_2_revenue.cbm",
    "production_model_3_efficiency.cbm",
    "production_model_4_tip_classifier.cbm",
    "production_model_5_demand.cbm",
    "production_model_6_intensity.cbm"
]

print("==================================================================")
print("🔍 EXTRACTING BINARY FEATURE SIGNATURES FROM CATBOOST MODELS")
print("==================================================================")

for model_file in supervised_models:
    path = os.path.join(SUPERVISED_DIR, model_file)
    if not os.path.exists(path):
        print(f"❌ Missing artifact: {path}")
        continue
        
    # Load raw CatBoost binary
    model = CatBoost()
    model.load_model(path)
    
    # Extract structural metadata via property attribute
    feature_names = model.feature_names_
    
    print(f"\n📦 Model File: {model_file}")
    if feature_names is not None:
        feature_count = len(feature_names)
        print(f"   └── Expected Total Columns: {feature_count}")
        print(f"   └── Full Ordered List:")
        print(f"       {feature_names}")
    else:
        print("   └── ⚠️  No feature names found inside this binary text map.")

print("\n==================================================================")
print("🧠 EXTRACTING METADATA FROM UNSUPERVISED ARTIFACTS")
print("==================================================================")

scaler_path = os.path.join(UNSUPERVISED_DIR, "scaler_gmm.pkl")
gmm_path = os.path.join(UNSUPERVISED_DIR, "gmm_final.pkl")

# 1. Audit the input tracking of the pre-GMM scaler
if os.path.exists(scaler_path):
    scaler = joblib.load(scaler_path)
    print(f"\n🎛️  Scaler Artifact: {scaler_path}")
    if hasattr(scaler, "feature_names_in_"):
        scaler_features = list(scaler.feature_names_in_)
        print(f"   └── Input Features Tracked: {len(scaler_features)}")
        print(f"   └── Features: {scaler_features}")
    else:
        print("   └── ⚠️  Scaler loaded but does not contain 'feature_names_in_' metadata.")
else:
    print(f"❌ Missing artifact: {scaler_path}")

# 2. Audit the dimension alignment of the Gaussian Mixture Model binary
if os.path.exists(gmm_path):
    gmm = joblib.load(gmm_path)
    print(f"\n🔮 GMM Artifact: {gmm_path}")
    
    # Derive structural shapes from the internal weight matrices
    if hasattr(gmm, "means_"):
        input_dims = gmm.means_.shape[1]
        latent_dims = gmm.n_components
        print(f"   └── Expected Input Feature Vector Dimensions: {input_dims}")
        print(f"   └── Output Component Layout (Stacked Latent Features): {latent_dims}")
    else:
        print("   └── ⚠️  Unable to read weight matrix shapes from the GMM object.")
else:
    print(f"❌ Missing artifact: {gmm_path}")

print("\n==================================================================")