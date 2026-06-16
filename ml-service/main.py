import os
import gc
import sys
import src  # Pulls in load_and_clean_range, FeaturePipeline, run_latent_training, and run_supervised_pipeline


def main():
    # Force the threadpoolctl skip flag into environment space for MLOps stability
    os.environ["THREADPOOLCTL_SKIP_INSPECTION"] = "True"

    # --- 1. Environment & Path Configurations ---
    RAW_DATA_DIR = os.getenv("TAXI_RAW_DIR", "data/raw")
    START_YEAR = int(os.getenv("PIPELINE_START_YEAR", 2024))
    END_YEAR = int(os.getenv("PIPELINE_END_YEAR", 2025))

    # Output Destination Mappings
    TRAINED_DATA_DIR = os.getenv("TRAINED_DATA_DIR")                  # data/processed/trained
    BINARIES_FOLDER = os.getenv("BINARIES_FOLDER")                   # data/binaries (Clean unified path)
    MODEL_DIR_UNSUPERVISED = os.getenv("MODEL_EXPORT_DIR_UNSUPERVISED") # ./exported_models/unsupervised
    MODEL_DIR_SUPERVISED = os.getenv("MODEL_EXPORT_DIR_SUPERVISED")     # ./exported_models/supervised
    
    # Extract dynamic structural scale ceiling for GMM
    env_components = os.getenv("GMM_N_COMPONENTS")
    if not env_components:
        print("❌ Error: GMM_N_COMPONENTS must be explicitly exported in the environment wrapper.")
        sys.exit(1)
    n_components = int(env_components)

    print(f"--- 🚀 End-to-End NYC Taxi Pipeline Started ---")
    print(f"📥 Source Ingestion: {RAW_DATA_DIR} | Years: {START_YEAR}-{END_YEAR}")
    print(f"📤 Processed Tables: {TRAINED_DATA_DIR}")
    print(f"🔢 Binary Matrices:  {BINARIES_FOLDER}")
    print(f"📦 Model Checkpoints: {MODEL_DIR_UNSUPERVISED} (Latent) | {MODEL_DIR_SUPERVISED} (Supervised)\n")

    try:
        #--- PHASE 1: INGESTION & DATA CLEANING ---
        print("[PIPELINE] Running Phase 1: Data Ingestion...")
        df = src.load_and_clean_range(
            data_path=RAW_DATA_DIR, start_year=START_YEAR, end_year=END_YEAR
        )

        # Validation Gate
        if df is None or df.empty:
            print(f"❌ Error: No data found or ingested for years {START_YEAR}-{END_YEAR} in {RAW_DATA_DIR}.")
            sys.exit(1)

        print(f"✅ Ingestion Complete. {len(df):,} rows loaded into memory.")

        # --- PHASE 2: FEATURE EXTRACTION PIPELINE ---
        print("\n[PIPELINE] Running Phase 2: High-Dimensional Feature Extraction...")
        pipeline = src.FeaturePipeline()
        df = pipeline.run_extraction_pipeline(df)
        
        # Capture the exact path where step 4 persists the untrained data layer
        untrained_path = pipeline.save_path

        # Save Matrix & Purge RAM (Strictly required to respect the 8GB ceiling before GMM fitting)
        print("\n[PIPELINE] Persisting Untrained Features Layer to Disk...")
        if not pipeline.save_untrained_data(df):
            print("❌ Pipeline failed during data persistence of untrained layer.")
            sys.exit(1)

        del df
        gc.collect()
        print("✅ RAM Purged and Cleared. Transitioning to Latent Feature Space Phase...")

        # --- PHASE 3: LATENT GMM TRAINING & LABELLING ---
        # Fixed Package Signature: Accepts all 5 explicit variables natively 
        src.run_latent_training(
            untrained_path=untrained_path,
            trained_data_dir=TRAINED_DATA_DIR,
            binaries_folder=BINARIES_FOLDER,
            model_export_dir=MODEL_DIR_UNSUPERVISED,
            n_components=n_components
        )

        # --- PHASE 4: SUPERVISED OPTIMIZATION ENGINE ---
        print("\n[PIPELINE] Running Phase 4: Supervised Optimization Engine...")
        src.run_supervised_pipeline(
            output_models_dir=MODEL_DIR_SUPERVISED,
            trained_data_dir=TRAINED_DATA_DIR,
            binaries_folder=BINARIES_FOLDER
        )

        print("\n--- ✨ End-to-End Pipeline Executed Successfully ---")

    except Exception as e:
        print(f"\n❌ Pipeline Critical Execution Failure: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()