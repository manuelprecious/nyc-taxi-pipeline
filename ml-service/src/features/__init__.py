import os
import gc

# Import your 3 explicit modular steps directly from their local files
from .data_preparation import prepare_gmm_input_matrix
from .model_training import train_gmm_behavior_model
from .extraction_and_delivery import extract_and_persist_latent_features


def run_latent_training(untrained_path, trained_data_dir, binaries_folder, model_export_dir, n_components):
    """
    Orchestrates the 3 modular structural steps sequentially.
    Accepts explicit directory paths for data tables, raw tracking arrays, 
    and model weights down from the top-level orchestrator.
    """
    print(f"\n--- 🚀 Starting Latent Feature Phase (k={n_components}) ---")

    # Step 1: Prepare the data matrix
    print("[PIPELINE] Running Step 1: data_preparation...")
    X_scaled = prepare_gmm_input_matrix(untrained_path, model_export_dir)

    gc.collect()

    # Step 2: Fit GMM behavior model and save checkpoint (.pkl) directly to its dedicated weights directory
    print("[PIPELINE] Running Step 2: model_training...")
    _ = train_gmm_behavior_model(
        X_clean=X_scaled, 
        model_export_dir=model_export_dir, 
        n_components=n_components
    )

    del X_scaled
    gc.collect()

    # Step 3: Extract probabilities and route files to their respective structured layers
    print("[PIPELINE] Running Step 3: extraction_and_delivery...")
    extract_and_persist_latent_features(
        untrained_path=untrained_path,
        trained_data_dir=trained_data_dir, # Parquet tables go to data/processed/trained
        model_export_dir=model_export_dir,   # Reads gmm_final.pkl from models directory
        binaries_folder=binaries_folder     # NumPy arrays (.npy) go to data/binaries
    )

    print("✅ Latent Feature Phase Complete. State synchronized and bubbled up.")


class FeaturePipeline:
    """
    Orchestrator for the NYC Taxi Feature Engineering Pipeline.
    Coordinates the transition from raw cleaned data to a high-dimensional 
    feature set ready for unsupervised learning.
    """

    def __init__(self, target_dir=None):
        self.target_dir = target_dir or os.getenv(
            "PROCESSED_DATA_DIR", "../data/processed/untrained"
        )
        self.save_filename = os.getenv(
            "UNTRAINED_FILENAME", "master_taxi_untrained.parquet"
        )
        self.save_path = os.path.join(self.target_dir, self.save_filename)

    def run_extraction_pipeline(self, df):
        print("🚀 Starting Feature Extraction Pipeline...")
        
        # Scoped imports prevent heavy matrix sub-modules from flooding memory during isolated GMM tests
        from .temporal import (
            apply_cyclical_features,
            apply_time_windows,
            apply_holiday_features,
            apply_complex_windows,
        )
        from .spatial import fetch_and_map_centroids, apply_spatial_calculations
        from .time_series import apply_cyclical_time_features, apply_demand_time_series
        from .economic import apply_economic_metrics

        df = apply_cyclical_features(df)
        df = apply_time_windows(df)
        df = apply_holiday_features(df)
        df = apply_complex_windows(df)
        df = fetch_and_map_centroids(df)
        df = apply_spatial_calculations(df)
        df = apply_cyclical_time_features(df)
        df = apply_demand_time_series(df)
        df = apply_economic_metrics(df)
        return df

    def save_untrained_data(self, df):
        os.makedirs(self.target_dir, exist_ok=True)
        if df is not None and not df.empty:
            try:
                print(f"Starting write operation to {self.save_path}...")
                df.to_parquet(
                    self.save_path, index=False, engine="pyarrow", compression="snappy"
                )
                return True
            except Exception as e:
                print(f"❌ Export error: {e}")
                return False
        print("⚠️ Export skipped: DataFrame is empty or None.")
        return False