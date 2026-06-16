import pandas as pd
import numpy as np

def apply_economic_metrics(df):
    """
    Calculates efficiency, revenue, and congestion metrics.
    Hardened against division-by-zero and vectorized for 1M+ rows.
    """
    print("💸 Engineering Economic and Efficiency features...")
    
    try:
        # 1. Trip Duration in Minutes
        # Vectorized calculation is significantly faster than .apply
        df['trip_duration_minutes'] = (
            df['lpep_dropoff_datetime'] - df['lpep_pickup_datetime']
        ).dt.total_seconds() / 60
        
        # Guard: Clip duration at 30 seconds to prevent Inf efficiency
        df['trip_duration_minutes'] = df['trip_duration_minutes'].clip(lower=0.5)
        
        # 2. Tip Percentage (Proxy for high-income zones)
        # Using np.where is the safest way to handle zero-fare edge cases
        df['tip_pct'] = np.where(
            df['fare_amount'] > 0, 
            df['tip_amount'] / df['fare_amount'], 
            0
        )
        
        # 3. Efficiency Score (Revenue per Mile)
        # Adding 0.01 (epsilon) prevents the 'Inf' error on 0-distance trips
        df['efficiency_score'] = df['total_amount'] / (df['trip_distance'] + 0.01)
        
        # 4. Revenue Density (Revenue per 'Manhattan Block')
        # This ties your Spatial math to your Economic math
        df['revenue_density'] = df['total_amount'] / (df['manhattan_distance'] + 0.01)
        
        # 5. Average Speed & Congestion Penalty
        df['avg_speed_mpm'] = df['trip_distance'] / df['trip_duration_minutes']
        
        # 6. Binary flag: 1 if speed < ~6mph (0.1 miles per minute)
        df['congestion_penalty'] = (df['avg_speed_mpm'] < 0.1).astype(int)
        
        # 7. Surcharge Ratio (Economic)
        # Ratio of extra fees/congestion charges to the total fare
        # Ensure congestion_surcharge exists (might need fillna(0) depending on year)
        surcharge = df['extra'] + df.get('congestion_surcharge', 0).fillna(0)
        df['surcharge_ratio'] = surcharge / (df['total_amount'] + 0.01)
        
        # 8. Historical Speed (Economic/Contextual)
        # Average speed for this specific hour in this borough
        df['historical_speed'] = df.groupby(['hour', 'pickup_borough'])['avg_speed_mpm'].transform('mean')
        
        # Final cleanup for GMM stability: Replace any accidental Inf/NaN with 0
        cols = ['efficiency_score', 'revenue_density', 'tip_pct', 'avg_speed_mpm']
        df[cols] = df[cols].replace([np.inf, -np.inf], 0).fillna(0)
        
        print("✅ Economic metrics complete.")
        return df

    except Exception as e:
        print(f"❌ Error in Economic Engineering: {e}")
        return df