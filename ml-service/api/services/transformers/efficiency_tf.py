# ml-service/api/services/transformers/efficiency_tf.py
import numpy as np
import pandas as pd

# 🔥 CLEAN 48-COLUMN SEQUENCE FOR EFFICIENCY
# Aligned perfectly to the source-of-truth production model binary weights
EFFICIENCY_FEATURE_ORDER = [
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

def extract_efficiency_features(master_df: pd.DataFrame, trained_scaler=None) -> np.ndarray:
    """
    Slices the pre-calculated features from the live web dataframe 
    in the exact order expected by the Efficiency Regressor.
    """
    # Isolate and align the feature columns to match the efficiency model layout precisely
    X_df = master_df[EFFICIENCY_FEATURE_ORDER].copy()
    
    # Clean out any non-finite entries to protect scaling metrics
    is_finite = np.isfinite(X_df.values).all(axis=1)
    X_df = X_df.iloc[is_finite].copy()
    
    # Apply your exact scaling scheme if a training scaler was saved for this step
    if trained_scaler:
        return trained_scaler.transform(X_df.astype(np.float32))
        
    print(len(X_df.columns), "columns in the efficiency feature matrix")
    return X_df.astype(np.float32).values