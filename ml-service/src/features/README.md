# Feature Engineering Documentation: Technical Architecture

## 1. The Engineering Philosophy: From Telemetry to Behavior

Raw taxi data is essentially "telemetry"—it records where a car was and when. However, to understand a city, we must move toward "Behavioral Intelligence." This pipeline assumes that every trip is an intersection of three distinct domains: **Temporality** (the city's pulse), **Spatiality** (the city's skeleton), and **Economics** (the city's motivation).

By engineering 24 continuous and binary features, we provide the Gaussian Mixture Model (GMM) with a "high-resolution" view of the city. Instead of seeing a trip from Zone A to Zone B, the model sees a "Low-Efficiency, High-Revenue, Post-Holiday Nightlife surge." This transition is what allows the discovery of 185 distinct latent archetypes of movement.

## 2. Temporal Domain: Modeling NYC's Cyclical Pulse

Time is the most significant driver of taxi demand. In New York, the behavior of the city changes by the minute, but it does so in predictable cycles.

### 2.1 Trigonometric Cyclical Encoding

Standard integer representations of time (e.g., Hour 0-23) create a "cliff" at midnight. To a machine learning model, 23 (11 PM) and 0 (Midnight) appear to be at opposite ends of a spectrum. We resolve this by projecting time onto a unit circle using Sine and Cosine Transforms:

- **`hour_sin & hour_cos`**: Ensures the model understands that 11:59 PM is mathematically adjacent to 12:01 AM.
- **`day_sin & day_cos`**: Captures the weekly rhythm (e.g., Monday morning vs. Friday evening).
- **`month_sin & month_cos`**: Captures annual seasonality (e.g., Summer tourism peaks vs. Winter holiday surges).


### 2.2 Institutional Window Flags

Beyond raw time, we engineer binary "flags" that align with the city's institutional life. These features act as "priors" for the GMM:

- **Rush Hour:** Captures the commuter-heavy windows (07:00–09:00 and 16:00–19:00).
- **Party Hours:** Late-night windows (22:00–03:00) where demand shifts toward social centers.
- **Work Commute:** Specifically targets the mid-morning and early-evening professional transit patterns.


### 2.3 Holiday Momentum

The city's behavior changes dramatically in the lead-up to holidays. We calculate `days_to_next_holiday` to capture the "Getaway Effect." As this number approaches zero, the GMM can identify clusters of movement toward transit hubs (JFK, LGA, Penn Station) that would otherwise look like standard traffic.


## 3. Spatial Domain: The Geography of Demand

Raw data uses `locationid`, which is a categorical label with no inherent mathematical meaning. We transform these labels into Spatial Vectors.

### 3.1 Coordinate Injection

Using NYC GeoJSON data, we map every Zone ID to its physical Latitude and Longitude. This allows the model to calculate distances and recognize that two zones are neighbors even if their IDs are numerically far apart.

### 3.2 Manhattan Distance (L_1 Norm)

While Euclidean (straight-line) distance is common, New York is a grid. Drivers must navigate streets and avenues. We calculate the Manhattan Distance:

**`Distance = |Lat_1 - Lat_2| + |Lon_1 - Lon_2|`**

This "Taxicab Geometry" is a far more accurate representation of the fuel and time "effort" required for a trip.

### 3.3 Gateway Proximity (Hub Intelligence)

Trips to transit hubs have unique behavioral signatures—they are usually longer, have higher luggage requirements, and have specific surcharge patterns. We engineer distance-to-hub features for:

- **JFK Airport**
- **LGA Airport**
- **Penn Station**

These features help the model isolate "The Traveler" archetype from "The Local Commuter."



## 4. Time-Series Dynamics: The Momentum of Movement

NYC demand is highly autocorrelated. What is happening in a zone right now is the best predictor of what will happen in the next 15 minutes.

### 4.1 Demand Lags and Intensity

- **Demand t-1:** Total pickups in the same zone during the previous window.
- **Demand Intensity Index:** A normalized score that determines if the current demand is "extreme" relative to the historical average for that specific day and time. This helps identify "Surge Events" (e.g., a concert letting out or a sudden rainstorm).

### 4.2 Spatial Spillover (Neighbor Demand)

If Zone A is saturated with passengers and there are no taxis, passengers will walk to Zone B. We calculate the **`Neighbor Demand Sum`** to capture this "Spillover Effect." This allows the model to see demand as a "wave" moving across the city rather than isolated points.



## 5. Economic & Efficiency Domain: The Driver's Perspective

This domain focuses on how "valuable" a trip is. This is critical for identifying clusters that represent high-performing driver strategies versus low-performing ones.

### 5.1 Revenue Density

Calculated as **`Total_Fare / Trip_Duration`**. This feature allows the model to distinguish between a "Fast-Cash" trip (short, high fare with tip) and a "Time-Sink" (long crawl in traffic with a low fare).

### 5.2 Efficiency Score

The ratio of **`Trip_Distance / Trip_Duration`**. This measures "Free-Flow" vs. "Gridlock." A trip with a low efficiency score indicates heavy traffic, which is a key behavioral feature for daytime Manhattan clusters.

### 5.3 Congestion Penalty

By comparing the current trip's speed to the Historical Average Speed for that specific route, we identify anomalies. A high penalty flags trips caught in accidents, protests, or extreme weather, allowing the GMM to group these anomalous behaviors together.


## 6. Mathematical Precision & Memory Constraint Optimization

Processing 1.1 million rows on an 8GB RAM system required rigorous numerical discipline.

### 6.1 Bit-Depth Reduction

Standard Python/Pandas floats use 64-bit precision. For a matrix of 1.1M x 24, this is unnecessary. We cast all continuous features to `float32` and labels to `int16`. This simple change reduced the RAM footprint by 50% without sacrificing any predictive accuracy.

### 6.2 The "Snappy" Persistence Protocol

Because of the RAM ceiling, we cannot keep the raw data and the engineered features in memory at the same time.

- **Snappy-Compressed Parquet:** We use the Snappy codec because it provides sub-second decompression speeds.
- **The Handoff:** The pipeline engineers the features, saves to disk, and then triggers a total RAM purge (`gc.collect()`). This ensures the Gaussian Mixture Model has a "clean slate" of 8GB to perform its Expectation-Maximization (EM) iterations.


## 7. The 24-Feature Contract (The Input Vector)

For the model to function, every trip must be represented as a 24-dimensional vector in the following strict order. This order ensures that the centroids ($K=185$) remain aligned across training and inference.

1. `hour_sin` / `hour_cos`: Daily cycle.
2. `day_sin` / `day_cos`: Weekly cycle.
3. `month_sin` / `month_cos`: Annual cycle.
4. `is_weekday`: Work vs. Leisure toggle.
5. `rush_hour`: Congestion window.
6. `is_work_commute`: Professional transit.
7. `is_party_hours`: Social surge.
8. `days_to_next_holiday`: Getaway momentum.
9. `pickup_latitude` / `longitude`: Spatial anchors.
10. `manhattan_distance`: Grid-based effort.
11. `dist_to_jfk` / `lga` / `penn`: Hub proximity.
12. `is_commercial_zone`: Land-use signature.
13. `neighbor_demand_sum`: Spatial spillover.
14. `demand_t_minus_1`: Recent momentum.
15. `demand_intensity_index`: Surge index.
16. `efficiency_score`: Movement quality.
17. `congestion_penalty`: Traffic deviation.
18. `surcharge_ratio`: Toll/tax impact.
19. `historical_speed`: Route-specific benchmark.



## 8. Conclusion

This feature engineering layer transforms a simple list of taxi rides into a high-fidelity map of human behavior in New York City. By quantifying the grid geometry, the economic efficiency of drivers, and the cyclical nature of urban time, we have created a foundation that allows unsupervised models to "see" the city's latent structures. This dataset is now ready for Phase 3 (Supervised Prediction), where these behavioral clusters will serve as the primary labels for predicting demand and optimizing driver revenue.