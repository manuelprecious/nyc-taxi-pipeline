# ml-service/src/data/training_loaders.py (Or your corresponding loader path)
import os
import gc
import numpy as np
import pandas as pd

# 🛡️ GLOBAL FEATURE BOUNDARY DEFINITIONS
METADATA_PURGE = [
    "VendorID", "lpep_pickup_datetime", "lpep_dropoff_datetime", "store_and_fwd_flag",
    "time_of_day_label", "pickup_borough", "dropoff_borough", "time_window", "last_dropoff",
    "__fragment_index", "__batch_index", "__last_in_fragment", "__filename"
]

GMM_PROXIES = ["gmm_cluster", "cluster_confidence"]

# Any metric created after the meter stops or when the trip concludes
POST_RIDE_FINANCIALS = [
    'fare_amount', 'total_amount', 'tip_amount', 'tip_pct', 't_pct', 'high_tip_flag',
    'congestion_surcharge', 'mta_tax', 'extra', 'improvement_surcharge', 'tolls_amount', 
    'surcharge_ratio', 'revenue_density', 'r_min'
]

# Physical realities that are only confirmed when the trip completes
POST_RIDE_PHYSICALS = [
    'trip_duration_minutes', 'trip_duration', 'idle_time', 'avg_speed_mpm'
]


def get_clean_feature_columns(all_columns, target_column, model_context):
    """
    Enforces strict operational boundaries across models based on data availability.
    """
    to_drop = METADATA_PURGE + GMM_PROXIES + [target_column]
    
    if model_context in ['duration', 'demand', 'intensity']:
        # Physical/Macro models are completely blind to post-ride financial and physical values
        to_drop += POST_RIDE_FINANCIALS + POST_RIDE_PHYSICALS
        
    elif model_context in ['revenue', 'efficiency']:
        # Cost models cannot see final billing components or actual physical outputs
        to_drop += ['fare_amount', 'total_amount', 'tip_amount', 'tip_pct', 't_pct', 'high_tip_flag', 'revenue_density'] + POST_RIDE_PHYSICALS
        
    elif model_context == 'tip_classifier':
        # Tipping models can see estimated totals, but cannot see true tipping targets
        to_drop += ['tip_amount', 'tip_pct', 't_pct', 'high_tip_flag'] + POST_RIDE_PHYSICALS
        
    return [col for col in all_columns if col not in to_drop]


def load_pure_baseline_matrix(target_column, trained_dir):
    """Extracts clean baseline features, applying comprehensive leakage protections."""
    if not trained_dir or not os.path.exists(trained_dir):
        raise ValueError(f"❌ Invalid trained_dir: {trained_dir}")

    data_path = os.path.join(trained_dir, "master_taxi_trained.parquet")
    
    init_df = pd.read_parquet(data_path, engine="pyarrow")
    all_columns = init_df.columns.tolist()
    del init_df
    gc.collect()

    # Determine model context contextually
    context = 'duration' if 'duration' in target_column else 'efficiency' if 'efficiency' in target_column else 'revenue'
    
    clean_features = get_clean_feature_columns(all_columns, target_column, context)
    columns_to_load = clean_features + [target_column]

    print(f"📥 Loading isolated base features for {target_column.upper()}...")
    df = pd.read_parquet(data_path, columns=columns_to_load)
    split_point = int(len(df) * 0.8)

    y = df[target_column].astype(np.float32).values.ravel()
    df_features = df.drop(columns=[target_column], errors="ignore")
    feature_names = df_features.columns.tolist()
    X = df_features.astype(np.float32).values

    del df, df_features
    gc.collect()

    return X[:split_point], X[split_point:], y[:split_point], y[split_point:], feature_names


def load_catboost_tipping_presence_matrix(trained_dir, binaries_folder):
    """Loads feature matrix for binary tipping classifications without target exposure."""
    data_path = os.path.join(trained_dir, "master_taxi_trained.parquet")
    binary_path = os.path.join(binaries_folder, "probs_matrix.npy")

    init_df = pd.read_parquet(data_path, engine="pyarrow")
    all_columns = init_df.columns.tolist()
    del init_df
    gc.collect()

    clean_features = get_clean_feature_columns(all_columns, "tip_pct", 'tip_classifier')
    columns_to_load = clean_features + ["tip_pct"]

    print("📥 Loading leak-free feature space for Tip Classification...")
    df = pd.read_parquet(data_path, columns=columns_to_load)
    split_point = int(len(df) * 0.8)

    y = (df["tip_pct"].values > 0.01).astype(np.int32).ravel()
    df_features = df.drop(columns=["tip_pct"], errors="ignore")
    base_feature_names = df_features.columns.tolist()
    X_base = df_features.astype(np.float32).values

    del df, df_features
    gc.collect()

    # Link GMM Components via Memory-Mapping
    full_probs = np.load(binary_path, mmap_mode="r", allow_pickle=True)
    if full_probs.shape[0] != X_base.shape[0]:
        full_probs = full_probs[: X_base.shape[0], :]

    gmm_feature_names = [f"gmm_prob_dim_{i}" for i in range(full_probs.shape[1])]
    X = np.hstack((X_base, full_probs))
    combined_feature_names = base_feature_names + gmm_feature_names

    return X[:split_point], X[split_point:], y[:split_point], y[split_point:], combined_feature_names


def load_catboost_high_capacity_matrix(target_column, trained_dir, binaries_folder):
    """Loads high-capacity matrices for macro vector layers with full feature isolation."""
    data_path = os.path.join(trained_dir, "master_taxi_trained.parquet")
    binary_path = os.path.join(binaries_folder, "probs_matrix.npy")

    init_df = pd.read_parquet(data_path, engine="pyarrow")
    all_columns = init_df.columns.tolist()
    del init_df
    gc.collect()

    context = 'demand' if 'demand' in target_column else 'intensity'
    clean_features = get_clean_feature_columns(all_columns, target_column, context)
    columns_to_load = clean_features + [target_column]

    print(f"📥 Loading macro features for Vector engine [{target_column.upper()}]...")
    df = pd.read_parquet(data_path, columns=columns_to_load)
    split_point = int(len(df) * 0.8)

    y = df[target_column].astype(np.int32).values.ravel()
    df_features = df.drop(columns=[target_column], errors="ignore")
    base_feature_names = df_features.columns.tolist()
    X_base = df_features.astype(np.float32).values

    del df, df_features
    gc.collect()

    full_probs = np.load(binary_path, mmap_mode="r", allow_pickle=True)
    if full_probs.shape[0] != X_base.shape[0]:
        full_probs = full_probs[: X_base.shape[0], :]

    gmm_feature_names = [f"gmm_prob_dim_{i}" for i in range(full_probs.shape[1])]
    X = np.hstack((X_base, full_probs))
    combined_feature_names = base_feature_names + gmm_feature_names

    return X[:split_point], X[split_point:], y[:split_point], y[split_point:], combined_feature_names