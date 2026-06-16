import os
import sys

# 1. Capture dynamic hyperparameter scaling from the environment space
COMPONENTS = int(os.getenv("GMM_N_COMPONENTS", 130))

# 2. Hardcode relative paths relative to running inside the 'ml-service' directory
UNTRAINED_PATH = "../data/processed/untrained/master_taxi_untrained.parquet"
TRAINED_DIR = "../data/processed/trained"
MODEL_CHECKPOINT_DIR = "exported_models/unsupervised"

print(f"--- 🛠️ PIPELINE INTEGRATION TEST RUNNER (k={COMPONENTS}) ---")
print(f"📥 Input Parquet:  {UNTRAINED_PATH}")
print(f"📤 Saved Parquet: {TRAINED_DIR}")
print(f"💾 Model Brain:   {MODEL_CHECKPOINT_DIR}\n")

# --- PHASE 1: DATA PREPARATION ---
print("Executing: Step 1 - Data Preparation Matrix Inversion...")
from src.features.data_preparation import prepare_gmm_input_matrix
X_scaled, X_df, is_finite = prepare_gmm_input_matrix(UNTRAINED_PATH)

# --- PHASE 2: MODEL TRAINING ---
print("\nExecuting: Step 2 - Iterative EM Behavioral Model Fitting...")
from src.features.model_training import train_gmm_behavior_model
trained_gmm = train_gmm_behavior_model(
    X_clean=X_scaled, 
    model_export_dir=MODEL_CHECKPOINT_DIR, 
    n_components=COMPONENTS
)

# --- PHASE 3: EXTRACTION & CONTINUOUS DELIVERY ---
print("\nExecuting: Step 3 - Continuous Probability Matrix Flushing...")
from src.features.extraction_and_delivery import extract_and_persist_latent_features
extract_and_persist_latent_features(
    untrained_path=UNTRAINED_PATH,
    trained_data_dir=TRAINED_DIR,
    model_export_dir=MODEL_CHECKPOINT_DIR
)

print("\n🚀 SUCCESS: Latent pipeline test completed successfully. All artifacts written cleanly.")