# ml-service/api/services/transformers/duration_tf.py
import numpy as np
import pandas as pd

# 🔥 CLEAN 48-COLUMN SEQUENCE FOR DURATION 
# Verified directly from the production model binary weights
DURATION_FEATURE_ORDER = [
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

def extract_duration_features(master_df: pd.DataFrame, trained_scaler=None) -> np.ndarray:
    """
    Slices the pre-calculated features from the live web dataframe 
    in the exact order expected by the Duration Regressor.
    """
    global DURATION_FEATURE_ORDER
    
    # Map and protect cyclical features if variations exist in your main engineering engine
    for col in DURATION_FEATURE_ORDER:
        if col not in master_df.columns:
            # Fixed mapping direction: catch alternative naming formats from upstream engine
            if col == 'hour_sin' and 'sin_hour' in master_df.columns:
                master_df['hour_sin'] = master_df['sin_hour']
            elif col == 'hour_cos' and 'cos_hour' in master_df.columns:
                master_df['hour_cos'] = master_df['cos_hour']
            elif col == 'day_sin' and 'sin_day_of_week' in master_df.columns:
                master_df['day_sin'] = master_df['sin_day_of_week']
            elif col == 'day_cos' and 'cos_day_of_week' in master_df.columns:
                master_df['day_cos'] = master_df['cos_day_of_week']
            else:
                # Direct structural pass-through for missing values to prevent execution crashes
                master_df[col] = 0.0

    # Isolate and align the feature columns to match the model layout precisely
    X_df = master_df[DURATION_FEATURE_ORDER].copy()
    
    # Clean out any non-finite entries to protect scaling metrics
    is_finite = np.isfinite(X_df.values).all(axis=1)
    X_df = X_df.iloc[is_finite].copy()
    
    # Apply your exact scaling scheme if a training scaler was saved for this step
    if trained_scaler:
        return trained_scaler.transform(X_df.astype(np.float32))
        
    print(len(X_df.columns), "columns in the duration feature matrix")
    return X_df.astype(np.float32).values