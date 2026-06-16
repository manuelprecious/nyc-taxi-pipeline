-- Create the master table matching all 74 parquet columns exactly
CREATE TABLE IF NOT EXISTS master_taxi_features (
    trip_id SERIAL PRIMARY KEY,
    
    -- 1. Base Raw Trip Fields (Double-quoted to protect mixed casing)
    "VendorID" INT,
    lpep_pickup_datetime TIMESTAMP WITHOUT TIME ZONE,
    lpep_dropoff_datetime TIMESTAMP WITHOUT TIME ZONE,
    store_and_fwd_flag VARCHAR(10),
    "RatecodeID" INT,
    "PULocationID" INT,
    "DOLocationID" INT,
    passenger_count INT,
    trip_distance DOUBLE PRECISION,
    fare_amount DOUBLE PRECISION,
    extra DOUBLE PRECISION,
    mta_tax DOUBLE PRECISION,
    tip_amount DOUBLE PRECISION,
    tolls_amount DOUBLE PRECISION,
    improvement_surcharge DOUBLE PRECISION,
    total_amount DOUBLE PRECISION,
    payment_type INT,
    trip_type INT,
    congestion_surcharge DOUBLE PRECISION,

    -- 2. Temporal & Cyclical Fields
    hour INT,
    day_of_week INT,
    month INT,
    hour_sin DOUBLE PRECISION,
    hour_cos DOUBLE PRECISION,
    day_sin DOUBLE PRECISION,
    day_cos DOUBLE PRECISION,
    month_sin DOUBLE PRECISION,
    month_cos DOUBLE PRECISION,
    is_weekday INT,
    morning_rush INT,
    midday INT,
    evening_rush INT,
    night INT,
    overnight INT,
    is_party_hours INT,
    is_holiday INT,
    is_pre_holiday_evening INT,
    days_to_next_holiday DOUBLE PRECISION,
    is_work_commute INT,
    time_of_day_label VARCHAR(50),

    -- 3. Spatial Coordinates & Proximity Engineering
    pickup_latitude DOUBLE PRECISION,
    pickup_longitude DOUBLE PRECISION,
    pickup_borough VARCHAR(100),
    dropoff_latitude DOUBLE PRECISION,
    dropoff_longitude DOUBLE PRECISION,
    dropoff_borough VARCHAR(100),
    manhattan_distance DOUBLE PRECISION,
    dist_to_jfk DOUBLE PRECISION,
    dist_to_lga DOUBLE PRECISION,
    dist_to_penn_station DOUBLE PRECISION,
    is_commercial_zone INT,
    borough_id INT,

    -- 4. Time-Series Windowing & Demand Lags
    time_window VARCHAR(50),
    demand_count INT,
    demand_t_minus_1 INT,
    demand_t_minus_2 INT,
    demand_t_minus_3 INT,
    rolling_mean_3h DOUBLE PRECISION,
    rolling_std_3h DOUBLE PRECISION,
    neighbor_demand_sum INT,
    demand_intensity_index INT,

    -- 5. Performance, Operational & Economic Metrics
    last_dropoff TIMESTAMP WITHOUT TIME ZONE,
    idle_time DOUBLE PRECISION,
    rush_hour INT,
    trip_duration_minutes DOUBLE PRECISION,
    tip_pct DOUBLE PRECISION,
    efficiency_score DOUBLE PRECISION,
    revenue_density DOUBLE PRECISION,
    avg_speed_mpm DOUBLE PRECISION,
    congestion_penalty DOUBLE PRECISION,
    surcharge_ratio DOUBLE PRECISION,
    historical_speed DOUBLE PRECISION,

    -- 6. Clustering Model Assignments
    gmm_cluster INT,
    cluster_confidence DOUBLE PRECISION
);

-- Indexing for rapid Leaflet Map rendering and time lookups
CREATE INDEX IF NOT EXISTS idx_master_pickup_time ON master_taxi_features (lpep_pickup_datetime DESC);
CREATE INDEX IF NOT EXISTS idx_master_spatial_lookup ON master_taxi_features (pickup_latitude, pickup_longitude);
CREATE INDEX IF NOT EXISTS idx_master_zones ON master_taxi_features ("PULocationID", "DOLocationID");