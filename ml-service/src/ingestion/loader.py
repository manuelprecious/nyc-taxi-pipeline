import pandas as pd
import numpy as np
import glob
import os

# Use an environment variable with a fallback default
DATA_DIR = os.getenv("TAXI_DATA_DIR", "data/raw")

def clean_taxi_data(df, start_year=2000, end_year=2030):
    """
    Standardizes and cleans raw NYC Green Taxi parquet data.
    """
    # 0. Dynamic Temporal Filter
    df = df[df['lpep_pickup_datetime'].dt.year.between(start_year, end_year)]
    
    # 1. Drop columns that are entirely NaN or useless for ML
    # ehail_fee is always empty in recent datasets
    df = df.drop(columns=['ehail_fee'], errors='ignore')
    
    # 2. Convert timestamps to datetime objects
    df['lpep_pickup_datetime'] = pd.to_datetime(df['lpep_pickup_datetime'])
    df['lpep_dropoff_datetime'] = pd.to_datetime(df['lpep_dropoff_datetime'])
    
    # 3. Filter Financial Anomilies
    # We only want trips that resulted in a positive charge
    df = df[df['total_amount'] > 0]
    df = df[df['fare_amount'] > 0]
    
    # 4. Filter Spatial Anomilies
    # Remove trips with 0 distance or impossible NYC distances (> 100 miles)
    df = df[(df['trip_distance'] > 0) & (df['trip_distance'] < 100)]
    
    # 5. Filter RateCodes
    # Official NYC RateCodes are 1-6. 99 is a common error code.
    df = df[df['RatecodeID'].isin([1, 2, 3, 4, 5, 6])]
    
    # 6. Basic Trip Validation
    # Drop rows where coordinates (Location IDs) are missing
    df = df.dropna(subset=['PULocationID', 'DOLocationID'])
    
    
    return df





def load_and_clean_range(data_path=None, start_year=2024, end_year=2026):
    """
    Iterates through the directory and collects ALL files within the specified year range.
    """
    
    """
    If data_path is passed, use it. Otherwise, look for TAXI_DATA_DIR env var.
    """
    path = data_path if data_path else DATA_DIR
    
    
    # 1. Identify all parquet files in the directory
    all_files = glob.glob(os.path.join(path, "*.parquet"))
    valid_files = []
    
    # 2. Filter files based on the year extracted from the filename
    for f in all_files:
        try:
            # Assumes format: green_tripdata_YYYY-MM.parquet
            file_name = os.path.basename(f)
            year_part = int(file_name.split('_')[2].split('-')[0])
            
            if start_year <= year_part <= end_year:
                valid_files.append(f)
        except (IndexError, ValueError):
            print(f"Skipping incompatible filename: {file_name}")
            continue
            
    # 3. Process every valid file found (No limits)
    dfs = []
    sorted_files = sorted(valid_files)
    
    print(f"Starting batch process for {len(sorted_files)} files...")
    
    for f in sorted_files:
        file_name = os.path.basename(f)
        print(f"Processing: {file_name}...")
        
        # Load the raw data
        raw_df = pd.read_parquet(f)
        
        # Clean using your standardized cleaning function
        cleaned_df = clean_taxi_data(raw_df, start_year=start_year, end_year=end_year)
        
        # Append to our list of dataframes
        dfs.append(cleaned_df)
        
    # 4. Concatenate into one master dataframe
    if not dfs:
        print("No files found in that year range.")
        return pd.DataFrame()
        
    master_df = pd.concat(dfs, ignore_index=True)
    print(f"Successfully loaded {len(sorted_files)} files. Final Shape: {master_df.shape}")
    
    return master_df