import os
import sys
import warnings
import pandas as pd
import numpy as np
import joblib
from sklearn.preprocessing import StandardScaler

def prepare_gmm_input_matrix(input_path, model_export_dir):
    """
    Exact duplicate of notebook cell 1 initialization logic.
    Accepts the input path directly from upper orchestrator arguments.
    Scans full schema, filters target leakage/metadata, isolates finite rows,
    and returns the scaled matrix alongside the raw dataframe features.
    """
    # Suppress version warnings to keep output clean
    warnings.filterwarnings('ignore', category=UserWarning, module='scipy')
    os.environ["THREADPOOLCTL_SKIP_INSPECTION"] = "True"
        
    if not os.path.exists(input_path):
        print(f"❌ Error: Input file not found at passed path: {input_path}")
        sys.exit(1)

    print("Scanning parquet schema for full feature space...")
    raw_columns = pd.read_parquet(input_path, engine='pyarrow').columns.tolist()
    
    
    FINANCIAL_METADATA = [
    'congestion_surcharge', 'extra', 'mta_tax', 'improvement_surcharge'
]

    # 2. Define non-numeric metadata to drop from unsupervised clustering
    metadata_purge = [
        'VendorID', 'lpep_pickup_datetime', 'lpep_dropoff_datetime', 'store_and_fwd_flag',
        'time_of_day_label', 'pickup_borough', 'dropoff_borough', 'time_window', 
        'last_dropoff', '__fragment_index', '__batch_index', '__last_in_fragment', '__filename',
        *FINANCIAL_METADATA
    ]

    # 3. Define supervised labels to drop (protects GMM patterns from target leakage)
    supervised_targets = [
        'trip_duration_minutes', 'trip_duration', 'efficiency_score', 'avg_speed_mpm', 'r_min',
        'total_amount', 'fare_amount', 'tip_amount', 'tip_pct', 't_pct', 'high_tip_flag', 'revenue_density',
        'demand_count', 'demand_intensity_index', 'gmm_cluster', 'cluster_confidence',
        *FINANCIAL_METADATA
    ]

    # 4. Invert columns: Grab everything EXCEPT metadata and supervised labels
    gmm_features = [col for col in raw_columns if col not in (metadata_purge + supervised_targets)]
    
    # Enforce alphabetical sorting to freeze column order across both functions
    gmm_features = sorted(list(set(gmm_features)))

    print(f"Loading inverted feature matrix ({len(gmm_features)} columns)...")
    X_df = pd.read_parquet(input_path, columns=gmm_features)

    # Clean out any non-finite entries to prevent standardizer and GMM mathematical breaks
    is_finite = np.isfinite(X_df.values).all(axis=1)
    X_df = X_df.iloc[is_finite].copy()

    # 5. Scaling
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_df.astype(np.float32))

    # Save the true baseline training scaler right here 
    scaler_path = os.path.join(model_export_dir, "scaler_gmm.pkl")
    os.makedirs(model_export_dir, exist_ok=True)
    joblib.dump(scaler, scaler_path)
    print(f"✅ Baseline training state captured: Saved scaler parameters to {scaler_path}")

    print(f"Matrix Shape: {X_scaled.shape}")
    print(f"Memory Usage: {X_df.memory_usage().sum() / 1024**2:.2f} MB")
    
    return X_scaled