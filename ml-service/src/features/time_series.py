import pandas as pd
import numpy as np

def apply_cyclical_time_features(df):
    """
    Encodes temporal cycles into 2D space using Fourier components.
    Ensures midnight (23:59 and 00:01) is seen as continuous by the GMM.
    """
    print("🔄 Modeling Seasonality with Fourier components...")
    
    # Pre-calculate hour, day, and month once to save CPU
    hour = df['lpep_pickup_datetime'].dt.hour
    day_of_week = df['lpep_pickup_datetime'].dt.dayofweek
    month = df['lpep_pickup_datetime'].dt.month - 1 # 0-indexed for cleaner math
    
    # 1. Daily Fourier Component (24h period)
    df['hour_sin'] = np.sin(2 * np.pi * hour / 24)
    df['hour_cos'] = np.cos(2 * np.pi * hour / 24)
    
    # 2. Weekly Fourier Component (7d period)
    df['day_sin'] = np.sin(2 * np.pi * day_of_week / 7)
    df['day_cos'] = np.cos(2 * np.pi * day_of_week / 7)
    
    # 3. Yearly Fourier Component (12m period)
    df['month_sin'] = np.sin(2 * np.pi * month / 12)
    df['month_cos'] = np.cos(2 * np.pi * month / 12)
    
    return df

def apply_demand_time_series(df):
    """
    Calculates time-lagged demand and borough-level pressure.
    """
    print("🕰️ Calculating Time-Series demand signals...")
    
    # 1. Create a 1-hour time window column (The 'Bucket')
    df['time_window'] = df['lpep_pickup_datetime'].dt.floor('H')
    
    # 2. Compute "Current Demand" per Zone per Hour
    demand_map = df.groupby(['time_window', 'PULocationID']).size().reset_index(name='demand_count')
    
    # 3. Create Lags (T-1, T-2, T-3 hours)
    demand_map = demand_map.sort_values(['PULocationID', 'time_window'])
    for i in [1, 2, 3]:
        demand_map[f'demand_t_minus_{i}'] = demand_map.groupby('PULocationID')['demand_count'].shift(i)
    
    # 4. Rolling Statistics (Mean and Volatility of the last 3 hours)
    demand_map['rolling_mean_3h'] = demand_map.groupby('PULocationID')['demand_t_minus_1'].transform(lambda x: x.rolling(window=3).mean())
    demand_map['rolling_std_3h'] = demand_map.groupby('PULocationID')['demand_t_minus_1'].transform(lambda x: x.rolling(window=3).std())
    
    # 5. Neighbor Demand Sum (Borough Pressure)
    borough_demand = df.groupby(['time_window', 'pickup_borough']).size().reset_index(name='neighbor_demand_sum')
    
    # 6. Merge everything back to the Master DataFrame
    df = df.merge(demand_map, on=['time_window', 'PULocationID'], how='left')
    df = df.merge(borough_demand, on=['time_window', 'pickup_borough'], how='left')
    
    # 7. Demand Intensity Index
    df['demand_intensity_index'] = df['demand_count'] / (df['rolling_mean_3h'] + 1)
    
    # Fill NaNs for the start of the dataset
    fill_cols = ['demand_t_minus_1', 'demand_t_minus_2', 'demand_t_minus_3', 
                 'rolling_mean_3h', 'rolling_std_3h', 'demand_intensity_index']
    df[fill_cols] = df[fill_cols].fillna(0)
    
    # --- Operational: Idle Time ---
    df = df.sort_values(['PULocationID', 'lpep_pickup_datetime'])
    df['last_dropoff'] = df.groupby('PULocationID')['lpep_dropoff_datetime'].shift(1)
    df['idle_time'] = (df['lpep_pickup_datetime'] - df['last_dropoff']).dt.total_seconds() / 60
    df['idle_time'] = df['idle_time'].fillna(0).clip(lower=0, upper=120)

    # --- Rush Hour Binary ---
    # morning_rush and evening_rush must exist (called in temporal sequence)
    df['rush_hour'] = ((df['morning_rush'] == 1) | (df['evening_rush'] == 1)).astype(int)
    
    return df