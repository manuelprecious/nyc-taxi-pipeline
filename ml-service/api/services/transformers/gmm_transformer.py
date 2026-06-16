# ml-service/api/services/transformers/gmm_transformer.py
import numpy as np
import pandas as pd
import os
import warnings

# Suppress version warnings to keep your output clean
warnings.filterwarnings('ignore', category=UserWarning, module='scipy')

# This prevents threadpoolctl from trying to introspect the threads, 
# which stops the AttributeError spam.
os.environ["THREADPOOLCTL_SKIP_INSPECTION"] = "True"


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

def extract_gmm_features(master_df: pd.DataFrame, trained_scaler) -> np.ndarray:
    """
    Applies your exact dynamic feature selection and scaling logic using 
    the incoming live web dataframe as the data source.
    """
    # Force the exact structural feature alignment used during training
    if trained_scaler and hasattr(trained_scaler, "feature_names_in_"):
        gmm_features = list(trained_scaler.feature_names_in_)
    else:
        # Fallback to the original logic if no scaler metadata exists
        raw_columns = master_df.columns.tolist()
        gmm_features = [col for col in raw_columns if col not in (metadata_purge + supervised_targets)]
        gmm_features = sorted(list(set(gmm_features)))

    # Slice and align the matrix directly using the explicit training layout
    X_df = master_df[gmm_features].copy()

    # Clean out any non-finite entries to prevent standardizer and GMM mathematical breaks
    is_finite = np.isfinite(X_df.values).all(axis=1)
    X_df = X_df.iloc[is_finite].copy()

    # Scaling using pre-fit training weights (No fit_transform on a single web row!)
    if trained_scaler:
        X_scaled = trained_scaler.transform(X_df.astype(np.float32))
    else:
        X_scaled = X_df.astype(np.float32).values

    return X_scaled