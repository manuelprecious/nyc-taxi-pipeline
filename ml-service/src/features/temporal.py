import pandas as pd
import numpy as np
import holidays

def apply_cyclical_features(df):
    # Extract components
    df['hour'] = df['lpep_pickup_datetime'].dt.hour
    df['day_of_week'] = df['lpep_pickup_datetime'].dt.dayofweek
    df['month'] = df['lpep_pickup_datetime'].dt.month
    
    # Hour Cycle (24h)
    df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
    df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
    
    # Day Cycle (7d)
    df['day_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
    df['day_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
    
    # Month Cycle (12m)
    df['month_sin'] = np.sin(2 * np.pi * (df['month']-1) / 12)
    df['month_cos'] = np.cos(2 * np.pi * (df['month']-1) / 12)
    
    return df

def apply_time_windows(df):
    # Weekday vs Weekend
    df['is_weekday'] = df['day_of_week'].map(lambda x: 1 if x < 5 else 0)
    
    # Define specific windows
    df['morning_rush'] = df['hour'].between(7, 9).astype(int)
    df['midday'] = df['hour'].between(10, 15).astype(int)
    df['evening_rush'] = df['hour'].between(16, 19).astype(int)
    df['night'] = df['hour'].between(20, 23).astype(int)
    df['overnight'] = df['hour'].between(0, 6).astype(int)
    
    # Party Hours: Friday/Saturday nights
    df['is_party_hours'] = ((df['day_of_week'] >= 4) & (df['hour'] >= 21)).astype(int)
    
    return df

def apply_holiday_features(df):
    """
    Calculates proximity to US holidays.
    """
    # 1. Get US Holiday list dynamically based on years in data
    unique_years = df['lpep_pickup_datetime'].dt.year.unique().tolist()
    us_holidays = holidays.US(years=unique_years)
    
    # Extract date for comparison
    trip_dates = df['lpep_pickup_datetime'].dt.date
    
    # 2. Days to next holiday
    df['is_holiday'] = trip_dates.apply(lambda x: 1 if x in us_holidays else 0)
    
    # 3. Pre-holiday evening (High demand for social/party trips)
    tomorrow_is_holiday = (trip_dates + pd.Timedelta(days=1)).apply(lambda x: 1 if x in us_holidays else 0)
    df['is_pre_holiday_evening'] = ((tomorrow_is_holiday == 1) & (df['hour'] >= 16)).astype(int)
    
    # 4. Days to Next Holiday
    holiday_dates = np.array(sorted(us_holidays.keys()), dtype='datetime64[D]')
    target_dates = pd.to_datetime(trip_dates).values.astype('datetime64[D]')
    
    idx = np.searchsorted(holiday_dates, target_dates, side='left')
    idx = np.clip(idx, 0, len(holiday_dates) - 1)
    
    df['days_to_next_holiday'] = (holiday_dates[idx] - target_dates).astype('timedelta64[D]').astype(int)
    
    return df

def apply_complex_windows(df):
    """
    Refines the basic windows into the specific categories listed.
    """
    # is_work_commute: Weekday morning or evening rush
    df['is_work_commute'] = ((df['is_weekday'] == 1) & 
                            ((df['morning_rush'] == 1) | (df['evening_rush'] == 1))).astype(int)
    
    # Specific categorical labels
    conditions = [
        (df['overnight'] == 1),
        (df['morning_rush'] == 1),
        (df['midday'] == 1),
        (df['evening_rush'] == 1),
        (df['night'] == 1)
    ]
    choices = ['Overnight', 'Morning_Rush', 'Midday', 'Evening_Rush', 'Night']
    df['time_of_day_label'] = np.select(conditions, choices, default='Unknown')
    
    return df