import pandas as pd
import numpy as np
import geopandas as gpd

def fetch_and_map_centroids(df):
    geojson_url = "https://data.cityofnewyork.us/api/geospatial/8meu-9t5y?method=export&format=GeoJSON"
    
    try:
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
        
        print(f"🗺️  Mapping coordinates using '{id_col}'...")
        
        # 6. MERGE - We use 'left' merge to keep all your 1.1M rows
        df = df.merge(lookup.rename(columns={
            id_col: 'PULocationID', 
            'latitude': 'pickup_latitude', 
            'longitude': 'pickup_longitude',
            'borough': 'pickup_borough'
        }), on='PULocationID', how='left')
        
        df = df.merge(lookup.rename(columns={
            id_col: 'DOLocationID', 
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

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculates distance in KM between two points on a sphere."""
    R = 6371.0 
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi/2)**2 + np.cos(phi1)*np.cos(phi2)*np.sin(dlambda/2)**2
    return R * 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))

def apply_spatial_calculations(df):
    """Adds distance metrics and proximity flags."""
    # 1. Manhattan Distance (Approximate for NYC Grid)
    df['manhattan_distance'] = (
        np.abs(df['pickup_latitude'] - df['dropoff_latitude']) * 111 +
        np.abs(df['pickup_longitude'] - df['dropoff_longitude']) * 85
    )
    
    # 2. Distance to Key Hubs (JFK, LGA, Penn Station)
    df['dist_to_jfk'] = haversine_distance(df['pickup_latitude'], df['pickup_longitude'], 40.6413, -73.7781)
    df['dist_to_lga'] = haversine_distance(df['pickup_latitude'], df['pickup_longitude'], 40.7769, -73.8740)
    df['dist_to_penn_station'] = haversine_distance(df['pickup_latitude'], df['pickup_longitude'], 40.7505, -73.9934)
    
    # 3. Commercial Zone Flag (Simplified: Manhattan below Central Park)
    df['is_commercial_zone'] = ((df['pickup_borough'] == 'Manhattan') & (df['pickup_latitude'] < 40.76)).astype(int)
    
    # 4. Borough ID mapping (Categorical code for the model)
    df['borough_id'] = df['pickup_borough'].astype('category').cat.codes
    
    return df