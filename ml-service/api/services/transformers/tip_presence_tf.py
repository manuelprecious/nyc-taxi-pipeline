# ml-service/api/services/transformers/tip_presence_tf.py
import numpy as np
import pandas as pd

# 🔥 CLEAN 48-COLUMN BASELINE SEQUENCE FOR TIP CLASSIFIER
# Stripped of financial leakage features to perfectly match the binary weight file
TIP_BASE_FEATURES = [
    'RatecodeID', 'PULocationID', 'DOLocationID', 'passenger_count', 'trip_distance', 
    'payment_type', 'trip_type', 'hour', 'day_of_week', 'month', 'hour_sin', 'hour_cos', 
    'day_sin', 'day_cos', 'month_sin', 'month_cos', 'is_weekday', 'morning_rush', 
    'midday', 'evening_rush', 'night', 'overnight', 'is_party_hours', 'is_holiday', 
    'is_pre_holiday_evening', 'days_to_next_holiday', 'is_work_commute', 
    'pickup_latitude', 'pickup_longitude', 'dropoff_latitude', 'dropoff_longitude', 
    'manhattan_distance', 'dist_to_jfk', 'dist_to_lga', 'dist_to_penn_station', 
    'is_commercial_zone', 'borough_id', 'demand_count', 'demand_t_minus_1', 'demand_t_minus_2', 
    'demand_t_minus_3', 'rolling_mean_3h', 'rolling_std_3h', 'neighbor_demand_sum', 
    'demand_intensity_index', 'rush_hour', 'congestion_penalty', 'historical_speed'
]

# Generate the 130 stacked GMM feature strings sequentially
GMM_FEATURE_NAMES = [f'gmm_prob_dim_{i}' for i in range(130)]

# Combine both mappings into the exact 178-column layout signature
TIP_PRESENCE_FEATURE_ORDER = TIP_BASE_FEATURES + GMM_FEATURE_NAMES

def extract_tip_presence_features(master_df: pd.DataFrame, gmm_probs: np.ndarray, trained_scaler=None) -> np.ndarray:
    """
    Combines the 48 baseline tabular features with the 130 GMM probability densities
    in the exact stacked layout required by the Tip Classifier.
    """
    global TIP_PRESENCE_FEATURE_ORDER
    
    # Safeguard check to ensure all required baseline features exist in incoming web df
    for col in TIP_BASE_FEATURES:
        if col not in master_df.columns:
            master_df[col] = 0.0

    # 1. Clone the master dataframe space for the baseline columns
    working_df = master_df[TIP_BASE_FEATURES].copy()
    
    # Defensive handling if a single-dimensional array is passed during single live inferences
    if gmm_probs.ndim == 1:
        gmm_probs = gmm_probs.reshape(1, -1)
    
    # 2. Add the 130 GMM probability coordinates into the row match layout
    gmm_df = pd.DataFrame(gmm_probs, columns=GMM_FEATURE_NAMES, index=working_df.index)
    combined_df = pd.concat([working_df, gmm_df], axis=1)
    
    # 3. Enforce order matching the model binary layout precisely (178 features total)
    X_df = combined_df[TIP_PRESENCE_FEATURE_ORDER].copy()
    
    # Clean out non-finite variants
    is_finite = np.isfinite(X_df.values).all(axis=1)
    X_df = X_df.iloc[is_finite].copy()
    
    # Apply your scaling sequence if a training standardizer exists for this step
    if trained_scaler:
        return trained_scaler.transform(X_df.astype(np.float32))
    
    print(len(X_df.columns), "columns in the tip presence feature matrix")
    return X_df.astype(np.float32).values