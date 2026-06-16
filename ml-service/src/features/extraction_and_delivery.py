import os
import gc
import sys
import joblib
import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.preprocessing import StandardScaler

def log_debug(msg):
    """Force print with timestamp for monitoring heavy fit."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] DEBUG: {msg}")
    sys.stdout.flush()

def extract_and_persist_latent_features(untrained_path, trained_data_dir, model_export_dir, binaries_folder):
    """
    Exact duplicate of notebook cell 3 recovery extraction logic.
    Accepts all directories and files directly from upper architecture parameters.
    Extracts continuous probability distributions, syncs parquet rows, and flushes 
    uncorrupted matrices to disk with atomic data persistence.
    """
    model_path = os.path.join(model_export_dir, "gmm_final.pkl")
    scaler_path = os.path.join(model_export_dir, "scaler_gmm.pkl")
    parquet_save_path = os.path.join(trained_data_dir, "master_taxi_trained.parquet")
    npy_path = os.path.join(binaries_folder, "probs_matrix.npy")

    try:
        log_debug("Loading pre-trained model...")
        if not os.path.exists(model_path):
            print(f"❌ Error: Trained GMM checkpoint not found at {model_path}")
            sys.exit(1)
            
        final_gmm = joblib.load(model_path) 

        # 1. Load the raw untrained master dataframe to determine its true size dynamically
        log_debug("Loading Master Untrained Dataframe...")
        df_raw = pd.read_parquet(untrained_path)
        
        # 2. Recalculate the finite mask directly on this loaded dataframe's actual layout
        # This ensures the boolean index length will ALWAYS match the dataframe row count perfectly
        log_debug("Recalculating fresh alignment mask...")
        # Find all numeric columns present in this dataframe to look for NaN/Inf artifacts
        numeric_cols = df_raw.select_dtypes(include=[np.number]).columns.tolist()
        
        # Exclude any targets that haven't been processed yet or shouldn't clip rows
        cols_to_check = [col for col in numeric_cols if col not in ['gmm_cluster', 'cluster_confidence']]
        
        # Generate the exact row-mask matching the loaded memory block
        local_is_finite = np.isfinite(df_raw[cols_to_check].values).all(axis=1)
        
        # 3. Filter down to the clean data slice
        df_final = df_raw.iloc[local_is_finite].copy()
        
        
        FINANCIAL_METADATA = [
    'congestion_surcharge', 'extra', 'mta_tax', 'improvement_surcharge'
]   
        
        # Isolate training feature columns using your first cell's dynamic filtering logic
        metadata_purge = [
            'VendorID', 'lpep_pickup_datetime', 'lpep_dropoff_datetime', 'store_and_fwd_flag',
            'time_of_day_label', 'pickup_borough', 'dropoff_borough', 'time_window', 
            'last_dropoff', '__fragment_index', '__batch_index', '__last_in_fragment', '__filename',
            
            # 🔥 ADDED: Financial transaction metadata to pull out of spatial clustering
            *FINANCIAL_METADATA
        ]

        supervised_targets = [
            'trip_duration_minutes', 'trip_duration', 'efficiency_score', 'avg_speed_mpm', 'r_min',
            'total_amount', 'fare_amount', 'tip_amount', 'tip_pct', 't_pct', 'high_tip_flag', 'revenue_density',
            'demand_count', 'demand_intensity_index', 'gmm_cluster', 'cluster_confidence',
            *FINANCIAL_METADATA
        ]
        
        gmm_features = [col for col in df_final.columns if col not in (metadata_purge + supervised_targets)]
        
        # 🔥 FIX 1: Enforce alphabetical sorting to guarantee exact column index alignment with Step 1
        gmm_features = sorted(list(set(gmm_features)))
        
        # 🔥 FIX 2: Load the baseline training scaler from disk instead of instantiating a new one
        log_debug("Loading baseline training scaler for probability extraction...")
        if not os.path.exists(scaler_path):
            print(f"❌ Error: Baseline scaler parameters not found at {scaler_path}")
            sys.exit(1)
            
        local_scaler = joblib.load(scaler_path)

        # 🔥 FIX 3: Shift from .fit_transform() to a pure .transform() to freeze coordinate systems
        log_debug("Transforming aligned slice using baseline scale coordinates...")
        X_clean_local = local_scaler.transform(df_final[gmm_features].astype(np.float32))

        # 🔥 FIX 4: Removed the old joblib.dump() block to protect baseline parameters from overwrites

        # 5. Extract probabilities from the exact scaled dimensions
        log_debug("Calculating high-feature probabilities...")
        probs = final_gmm.predict_proba(X_clean_local)
        
        # Pull proxies out safely
        gmm_clusters = np.argmax(probs, axis=1).astype(np.int16)
        confidences = np.max(probs, axis=1).astype(np.float32)
        
        # 6. Apply updated feature vectors straight to our aligned rows
        df_final['gmm_cluster'] = gmm_clusters
        df_final['cluster_confidence'] = confidences

        # 7. Write proxy data structures cleanly to the trained directory path
        log_debug("Writing to Parquet (No list column = No crash)...")
        os.makedirs(trained_data_dir, exist_ok=True)
        df_final.to_parquet(parquet_save_path, index=False)
        log_debug(f"SUCCESS: Proxy values saved at {parquet_save_path}")

        # 8. Step-Up: Direct binary memory dump of the raw continuous distributions
        log_debug(f"Saving continuous distribution matrix directly to: {npy_path}")
        
        # Open an atomic write context channel to guarantee immediate file closure and flushing
        with open(npy_path, "wb") as f:
            np.save(f, probs.astype(np.float32))
            f.flush()            # Flush Python internal buffers straight to the OS kernel
            os.fsync(f.fileno()) # Force the operating system to commit the cache blocks straight to disk physical hardware
            
        log_debug("SUCCESS: Continuous probability percentages updated on disk.")

    except Exception as e:
        log_debug(f"DETAILED ERROR: {e}")
        raise
    finally:
        # Aggressively release references to keep your notebook RAM clear
        if 'probs' in locals(): del probs
        if 'final_gmm' in locals(): del final_gmm
        if 'df_raw' in locals(): del df_raw
        if 'df_final' in locals(): del df_final
        gc.collect()