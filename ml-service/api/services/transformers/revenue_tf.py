# ml-service/api/services/transformers/revenue_tf.py
import numpy as np
import pandas as pd

# 🔥 CLEAN 48-COLUMN SEQUENCE FOR REVENUE
# Aligned perfectly to the source-of-truth production model binary weights
REVENUE_FEATURE_ORDER = [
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

def extract_revenue_features(master_df: pd.DataFrame, trained_scaler=None) -> np.ndarray:
    """
    Slices the pre-calculated features from the live web dataframe 
    in the exact order expected by the CatBoost Revenue Regressor binary.
    """
    global REVENUE_FEATURE_ORDER
    
    # Ensure all required features exist in the master dataframe
    for col in REVENUE_FEATURE_ORDER:
        if col not in master_df.columns:
            # Fallback if your pipeline uses different naming conventions for cyclicals
            if col == 'sin_hour' and 'hour_sin' in master_df.columns:
                master_df['sin_hour'] = master_df['hour_sin']
            elif col == 'cos_hour' and 'hour_cos' in master_df.columns:
                master_df['cos_hour'] = master_df['hour_cos']
            elif col == 'sin_day_of_week' and 'day_sin' in master_df.columns:
                master_df['sin_day_of_week'] = master_df['day_sin']
            elif col == 'cos_day_of_week' and 'day_cos' in master_df.columns:
                master_df['cos_day_of_week'] = master_df['day_cos']
            else:
                # Direct structural pass-through for missing values to prevent array breaks
                master_df[col] = 0.0

    # Isolate and align the feature matrix to match the model layout precisely
    X_df = master_df[REVENUE_FEATURE_ORDER].copy()
    
    # Clean out non-finite entries to protect scaling metrics
    is_finite = np.isfinite(X_df.values).all(axis=1)
    X_df = X_df.iloc[is_finite].copy()
    
    # Apply standard scaling if an unsupervised standardizer package is passed
    if trained_scaler:
        return trained_scaler.transform(X_df.astype(np.float32))
    
    print(len(X_df.columns), "columns in the revenue feature matrix")
    return X_df.astype(np.float32).values