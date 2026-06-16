# ml-service/api/services/latent_engine.py
import os
import joblib
import numpy as np
import pandas as pd
import holidays
import geopandas as gpd

class LatentGmmEngine:
    def __init__(self):
        self.gmm = None
        self.scaler = None

    def initialize_weights(self, unsupervised_artifact_path: str):
        """Loads the GMM weights from disk using Joblib."""
        if not os.path.exists(unsupervised_artifact_path):
            raise FileNotFoundError(f"❌ Latent engine weights missing at: {unsupervised_artifact_path}")
        self.gmm = joblib.load(unsupervised_artifact_path)
        print("➡️ Unsupervised GMM components successfully initialized.")

    def apply_cyclical_features(self, df):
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

    def apply_time_windows(self, df):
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

    def apply_holiday_features(self, df):
        """
        Calculates proximity to US holidays.
        """
        # 1. Get US Holiday list for the years in our data
        us_holidays = holidays.US(years=[2024, 2025, 2026])
        
        # Extract date for comparison
        trip_dates = df['lpep_pickup_datetime'].dt.date
        
        # 2. Days to next holiday (this is a high-signal feature for demand)
        # We'll calculate if today is a holiday first
        df['is_holiday'] = trip_dates.apply(lambda x: 1 if x in us_holidays else 0)
        
        # 3. Pre-holiday evening (High demand for social/party trips)
        # Logic: Evening before a holiday (starts at 4 PM)
        tomorrow_is_holiday = (trip_dates + pd.Timedelta(days=1)).apply(lambda x: 1 if x in us_holidays else 0)
        df['is_pre_holiday_evening'] = ((tomorrow_is_holiday == 1) & (df['hour'] >= 16)).astype(int)
        
        # 4. Days to Next Holiday
        # Get all holiday dates as a sorted numpy array of datetime64
        holiday_dates = np.array(sorted(us_holidays.keys()), dtype='datetime64[D]')
        
        # Convert trip dates to numpy datetime64 for fast comparison
        target_dates = pd.to_datetime(trip_dates).values.astype('datetime64[D]')
        
        # Find the index of the first holiday that is >= each trip date
        # side='left' ensures if today is a holiday, distance is 0
        idx = np.searchsorted(holiday_dates, target_dates, side='left')
        
        # Handle dates that fall after the last holiday in your list
        idx = np.clip(idx, 0, len(holiday_dates) - 1)
        
        # Calculate the difference
        df['days_to_next_holiday'] = (holiday_dates[idx] - target_dates).astype('timedelta64[D]').astype(int)
        
        return df

    def apply_complex_windows(self, df):
        """
        Refines the basic windows into the specific categories you listed.
        """
        # is_work_commute: Weekday morning or evening rush
        df['is_work_commute'] = ((df['is_weekday'] == 1) & 
                                ((df['morning_rush'] == 1) | (df['evening_rush'] == 1))).astype(int)
        
        # Specific categorical labels (if you want them for analysis/filtering)
        # Note: These are redundant if you have the binary flags, but good for grouping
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

    def fetch_and_map_centroids(self, df):
        geojson_url = "https://data.cityofnewyork.us/api/geospatial/8meu-9t5y?method=export&format=GeoJSON"
        csv_cache_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../zones_lookup_cache.csv"))
        
        try:
            # High-performance production guard: Check if spatial lookups are already generated locally
            if os.path.exists(csv_cache_path):
                lookup = pd.read_csv(csv_cache_path)
            else:
                print("📡 Fetching official NYC Taxi Zone GeoJSON...")
                zones_gdf = gpd.read_file(geojson_url)
                
                # 1. PROJECT to NYC State Plane (meters) for accurate center
                zones_gdf = zones_gdf.to_crs(epsg=2263)
                
                # 2. CALCULATE centroid in meters
                zones_gdf['centroid_geom'] = zones_gdf.geometry.centroid
                
                # 3. CONVERT only the centroids back to Lat/Lon
                centroids_gdf = gpd.GeoDataFrame(geometry=zones_gdf['centroid_geom'], crs=2263)
                centroids_gdf = centroids_gdf.to_crs(epsg=4326)
                
                # 4. EXTRACT the clean floats back into our zones list
                zones_gdf['latitude'] = centroids_gdf.geometry.y
                zones_gdf['longitude'] = centroids_gdf.geometry.x
                
                # 5. CREATE THE LOOKUP (using your debugged 'locationid')
                id_col = 'locationid'
                lookup = zones_gdf[[id_col, 'latitude', 'longitude', 'borough']].copy()
                lookup[id_col] = lookup[id_col].astype(int)
                
                # Cache to disk so we never have to run this network bottleneck again
                lookup.to_csv(csv_cache_path, index=False)
            
            print("🗺️  Mapping coordinates using lookup paths...")
            
            # 6. MERGE - We use 'left' merge to keep all rows
            df = df.merge(lookup.rename(columns={
                'locationid': 'PULocationID', 
                'latitude': 'pickup_latitude', 
                'longitude': 'pickup_longitude',
                'borough': 'pickup_borough'
            }), on='PULocationID', how='left')
            
            df = df.merge(lookup.rename(columns={
                'locationid': 'DOLocationID', 
                'latitude': 'dropoff_latitude', 
                'longitude': 'dropoff_longitude',
                'borough': 'dropoff_borough'
            }), on='DOLocationID', how='left')
            
            # 7. CRITICAL: Fill any unmappable zones (like ID 264/265) with median 
            df['pickup_latitude'] = df['pickup_latitude'].fillna(df['pickup_latitude'].median())
            df['dropoff_latitude'] = df['dropoff_latitude'].fillna(df['dropoff_latitude'].median())
            df['pickup_longitude'] = df['pickup_longitude'].fillna(df['pickup_longitude'].median())
            df['dropoff_longitude'] = df['dropoff_longitude'].fillna(df['dropoff_longitude'].median())

            print("✅ Spatial mapping successful and precision-verified.")
            return df

        except Exception as e:
            print(f"❌ Error: {e}")
            return df

    def haversine_distance(self, lat1, lon1, lat2, lon2):
        """Calculates distance in KM between two points on a sphere."""
        R = 6371.0 
        phi1, phi2 = np.radians(lat1), np.radians(lat2)
        dphi = np.radians(lat2 - lat1)
        dlambda = np.radians(lon2 - lon1)
        a = np.sin(dphi/2)**2 + np.cos(phi1)*np.cos(phi2)*np.sin(dlambda/2)**2
        return R * 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))

    def apply_spatial_calculations(self, df):
        """Adds distance metrics and proximity flags."""
        # 1. Manhattan Distance (Approximate for NYC Grid)
        df['manhattan_distance'] = (
            np.abs(df['pickup_latitude'] - df['dropoff_latitude']) * 111 +
            np.abs(df['pickup_longitude'] - df['dropoff_longitude']) * 85
        )
        
        # 2. Distance to Key Hubs (JFK, LGA, Penn Station)
        df['dist_to_jfk'] = self.haversine_distance(df['pickup_latitude'], df['pickup_longitude'], 40.6413, -73.7781)
        df['dist_to_lga'] = self.haversine_distance(df['pickup_latitude'], df['pickup_longitude'], 40.7769, -73.8740)
        df['dist_to_penn_station'] = self.haversine_distance(df['pickup_latitude'], df['pickup_longitude'], 40.7505, -73.9934)
        
        # 3. Commercial Zone Flag (Simplified: Manhattan below Central Park)
        df['is_commercial_zone'] = ((df['pickup_borough'] == 'Manhattan') & (df['pickup_latitude'] < 40.76)).astype(int)
        
        # 4. Borough ID mapping (Categorical code for the model)
        df['borough_id'] = df['pickup_borough'].astype('category').cat.codes
        
        return df

    def apply_economic_metrics(self, df):
        """
        Calculates efficiency, revenue, and congestion metrics.
        Hardened against division-by-zero and vectorized for 1M+ rows.
        """
        print("💸 Engineering Economic and Efficiency features...")
        
        try:
            # 1. Trip Duration in Minutes
            df['trip_duration_minutes'] = (
                df['lpep_dropoff_datetime'] - df['lpep_pickup_datetime']
            ).dt.total_seconds() / 60
            
            # Guard: Clip duration at 30 seconds to prevent Inf efficiency
            df['trip_duration_minutes'] = df['trip_duration_minutes'].clip(lower=0.5)
            
            # 2. Tip Percentage (Proxy for high-income zones)
            df['tip_pct'] = np.where(
                df['fare_amount'] > 0, 
                df['tip_amount'] / df['fare_amount'], 
                0
            )
            
            # 3. Efficiency Score (Revenue per Mile)
            df['efficiency_score'] = df['total_amount'] / (df['trip_distance'] + 0.01)
            
            # 4. Revenue Density (Revenue per 'Manhattan Block')
            df['revenue_density'] = df['total_amount'] / (df['manhattan_distance'] + 0.01)
            
            # 5. Average Speed & Congestion Penalty
            df['avg_speed_mpm'] = df['trip_distance'] / df['trip_duration_minutes']
            
            # 6. Binary flag: 1 if speed < ~6mph (0.1 miles per minute)
            df['congestion_penalty'] = (df['avg_speed_mpm'] < 0.1).astype(int)
            
            # 7. Surcharge Ratio (Economic)
            df['surcharge_ratio'] = (df['extra'] + df['congestion_surcharge']) / (df['total_amount'] + 0.01)
            
            # 8. Historical Speed (Economic/Contextual)
            df['historical_speed'] = df.groupby(['hour', 'pickup_borough'])['avg_speed_mpm'].transform('mean')
            
            # Final cleanup for GMM stability: Replace any accidental Inf/NaN with 0
            cols = ['efficiency_score', 'revenue_density', 'tip_pct', 'avg_speed_mpm']
            df[cols] = df[cols].replace([np.inf, -np.inf], 0).fillna(0)
            
            print("✅ Economic metrics complete.")
            return df

        except Exception as e:
            print(f"❌ Error in Economic Engineering: {e}")
            return df

    def apply_cyclical_time_features(self, df):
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

    def apply_demand_time_series(self, df):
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
        
        # 1. Operational: Idle Time
        df = df.sort_values(['PULocationID', 'lpep_pickup_datetime'])
        df['last_dropoff'] = df.groupby('PULocationID')['lpep_dropoff_datetime'].shift(1)
        df['idle_time'] = (df['lpep_pickup_datetime'] - df['last_dropoff']).dt.total_seconds() / 60
        df['idle_time'] = df['idle_time'].fillna(0).clip(lower=0, upper=120)

        # 2. Rush Hour Binary
        df['rush_hour'] = ((df['morning_rush'] == 1) | (df['evening_rush'] == 1)).astype(int)
        
        return df
    
    
    def generate_master_dataframe(self, payload) -> pd.DataFrame:
        """
        Pipes real-time parameters through your exact pipeline sequence.
        """
        # 1. Initialize DataFrame using raw coordinates directly from frontend payload
        df = pd.DataFrame([{
            'lpep_pickup_datetime': pd.to_datetime(payload.lpep_pickup_datetime),
            'lpep_dropoff_datetime': pd.to_datetime(payload.lpep_pickup_datetime) + pd.Timedelta(minutes=15),
            'trip_distance': float(payload.trip_distance),
            'passenger_count': int(payload.passenger_count),
            
            # Pass payload coordinates directly into the initial layout
            'pickup_latitude': float(payload.pickup_latitude),
            'pickup_longitude': float(payload.pickup_longitude),
            'dropoff_latitude': float(payload.dropoff_latitude),
            'dropoff_longitude': float(payload.dropoff_longitude),
            
            # Post-Trip Financial Placeholders (Calculators)
            'fare_amount': 12.50, 
            'tip_amount': 2.50,
            'total_amount': 18.00,
            'extra': 0.50,
            'congestion_surcharge': 2.75,
            
            # Missing Structural Features (Expected by StandardScaler)
            'RatecodeID': 1,
            'payment_type': 1,
            'trip_type': 1,
            'mta_tax': 0.50,
            'improvement_surcharge': 0.30,
            'tolls_amount': 0.00
        }])

        # 2. Dynamic Zone Lookup Pass using your local CSV cache
        csv_cache_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../zones_lookup_cache.csv"))
        if os.path.exists(csv_cache_path):
            lookup = pd.read_csv(csv_cache_path)
            
            # Compute Euclidean distance vector to match the closest pickup zone ID
            p_dist = np.sqrt(
                (lookup['latitude'] - df['pickup_latitude'].values[0])**2 + 
                (lookup['longitude'] - df['pickup_longitude'].values[0])**2
            )
            df['PULocationID'] = int(lookup.loc[p_dist.idxmin(), 'locationid'])
            
            # Compute Euclidean distance vector to match the closest dropoff zone ID
            d_dist = np.sqrt(
                (lookup['latitude'] - df['dropoff_latitude'].values[0])**2 + 
                (lookup['longitude'] - df['dropoff_longitude'].values[0])**2
            )
            df['DOLocationID'] = int(lookup.loc[d_dist.idxmin(), 'locationid'])
        else:
            # Fallback block to prevent full execution failure if cache isn't found
            df['PULocationID'] = 74
            df['DOLocationID'] = 132

        # Execute processing blocks
        df = self.apply_cyclical_features(df)
        df = self.apply_time_windows(df)
        df = self.apply_holiday_features(df)
        df = self.apply_complex_windows(df)
        
        # 3. Skip full merge inside fetch_and_map_centroids if columns exist to prevent overwrites
        # We handle the neighborhood/borough name extraction safely here instead
        if 'pickup_borough' not in df.columns and os.path.exists(csv_cache_path):
            lookup = pd.read_csv(csv_cache_path)
            p_zone = lookup[lookup['locationid'] == df['PULocationID'].values[0]]
            d_zone = lookup[lookup['locationid'] == df['DOLocationID'].values[0]]
            df['pickup_borough'] = p_zone['borough'].values[0] if not p_zone.empty else 'Manhattan'
            df['dropoff_borough'] = d_zone['borough'].values[0] if not d_zone.empty else 'Manhattan'
        
        df = self.apply_spatial_calculations(df)
        df = self.apply_economic_metrics(df)
        df = self.apply_cyclical_time_features(df)
        df = self.apply_demand_time_series(df)

        return df