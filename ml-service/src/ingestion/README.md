# NYC Taxi Pipeline: Ingestion & Cleaning Documentation

## Overview

The Ingestion Layer is the first stage of the ML pipeline. It is responsible for batch-loading raw Parquet files and transforming them into a high-integrity "Master DataFrame." By enforcing strict physical and financial constraints, we ensure that downstream models (GMM and Regressors) are trained on realistic data rather than sensor noise or system errors.

## Technical Architecture

The ingestion logic is decoupled to support both local development and containerized deployment:

- **Logic Hub:** `src/ingestion/loader.py` (Contains the cleaning and loading algorithms).
- **Module Exports:** `src/ingestion/__init__.py` (Enables clean, Node-style imports).
- **Execution Hub:** `main.py` (The entry point that triggers the ingestion).

## The Cleaning Protocol (`clean_taxi_data`)

Every record loaded from 2024 to 2026 is subjected to a 6-step validation process. Any row failing these checks is purged to prevent model distortion.


<table> <thead> <tr> <th>Step</th> <th>Target</th> <th>Logic</th> <th>Justification</th> </tr> </thead> <tbody> <tr> <td>1</td> <td>Redundant Columns</td> <td><code>drop('ehail_fee')</code></td> <td>This column is 100% null in recent datasets; removal reduces memory footprint.</td> </tr> <tr> <td>2</td> <td>Temporal Cast</td> <td><code>pd.to_datetime</code></td> <td>Converts raw strings into objects for cyclical feature engineering.</td> </tr> <tr> <td>3</td> <td>Financial Integrity</td> <td><code>total_amount > 0</code></td> <td>Purges disputes, system test records, and negative fare adjustments.</td> </tr> <tr> <td>4</td> <td>Spatial Logic</td> <td><code>0 < dist < 100</code></td> <td>Filters out GPS sensor errors (trips exceeding 100 miles or showing 0 movement).</td> </tr> <tr> <td>5</td> <td>Domain Filter</td> <td><code>RatecodeID [1-6]</code></td> <td>Ensures only official NYC transit categories are included (removes error code 99).</td> </tr> <tr> <td>6</td> <td>Coordinate Check</td> <td><code>dropna(LocationIDs)</code></td> <td>Guarantees every row can be mapped to a spatial centroid for GMM clustering.</td> </tr> </tbody> </table>


## Environment Configuration & Parameterization

To avoid hardcoded paths that break across different environments (VM vs. Docker), the system uses an Environment Variable strategy.

- **Variable:** `TAXI_DATA_DIR`
- **Default:** `data/raw`
- **Function:** `load_and_clean_range()` prioritizes this variable but allows for a manual override via the `data_path` parameter.

## How to Run (Production Command)

To execute the cleaning pipeline with a specific data path, use the following command in your terminal:

```bash
TAXI_DATA_DIR="/home/nyc-taxi-pipeline/ml-service/notebooks/data/raw" python main.py
```



## Ingestion Workflow (The Call Stack)

- **Trigger:** `main.py` is executed and checks for the `TAXI_DATA_DIR` environment variable.
- **Scan:** `load_and_clean_range` identifies all `.parquet` files between the `start_year` and `end_year`.
- **Batch Load:** Files are sorted chronologically and loaded one by one to manage RAM efficiently.
- **Clean-on-Load:** Each file is immediately passed to `clean_taxi_data` before being appended to the master list.
- **Unify:** `pd.concat` merges the cleaned chunks into a single high-quality dataset ready for Feature Engineering.


## Expected DataFrame Schema

After running `load_and_clean_range()`, the resulting `master_df` will contain the following primary columns:

<table>
  <thead>
    <tr>
      <th>Column</th>
      <th>Data Type</th>
      <th>Description</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>lpep_pickup_datetime</code></td>
      <td><code>datetime64[ns]</code></td>
      <td>The starting point for all temporal features.</td>
    </tr>
    <tr>
      <td><code>PULocationID</code></td>
      <td><code>int64</code></td>
      <td>The zone ID used for GMM clustering.</td>
    </tr>
    <tr>
      <td><code>trip_distance</code></td>
      <td><code>float64</code></td>
      <td>Cleaned: $0 < x < 100$.</td>
    </tr>
    <tr>
      <td><code>total_amount</code></td>
      <td><code>float64</code></td>
      <td>Cleaned: $> 0$.</td>
    </tr>
    <tr>
      <td><code>RatecodeID</code></td>
      <td><code>int64</code></td>
      <td>Validated: Range $[1, 6]$.</td>
    </tr>
  </tbody>
</table>


## 2. Terminal Output (Console Logs)

When the function is invoked, you should see a chronological log in your terminal. If a file is skipped or loaded, it will look like this:

```plaintext
--- Pipeline Started ---
Starting batch process for 14 files...
Processing: green_tripdata_2024-01.parquet...
Processing: green_tripdata_2024-02.parquet...
...
Successfully loaded 14 files. Final Shape: (245012, 18)
Data is ready with 245012 rows.
```

## 3. Data Quality Guarantee

- **Row Count:** The final count will always be less than the raw count due to the removal of noise (usually a 2–5% reduction).
- **Missing Values:** Zero `NaN` values in `PULocationID` and `DOLocationID`.
- **Memory Status:** The `ehail_fee` column is stripped, saving approximately 5-8% of memory per batch.