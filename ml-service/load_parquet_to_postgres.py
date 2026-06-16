import pandas as pd
import pyarrow.parquet as pq
from sqlalchemy import create_engine
import sys
import os

def main():
    parquet_path = '/home/nyc-taxi-pipeline/data/processed/trained/master_taxi_trained.parquet'
    db_url = 'postgresql://postgres:postgres@localhost:5432/nyc_taxi_pipeline'
    
    if not os.path.exists(parquet_path):
        print(f"❌ Error: Cannot find the file at {parquet_path}")
        sys.exit(1)
        
    print("🔌 Connecting to PostgreSQL cluster...")
    engine = create_engine(db_url)
    
    print("🎯 Opening disk pointer to Parquet file (Lazy Loading)...")
    try:
        # This only reads the metadata/schema, NOT the actual data rows
        parquet_file = pq.ParquetFile(parquet_path)
        total_row_groups = parquet_file.num_row_groups
        print(f"📋 File opened. Contains {total_row_groups} internal row groups.")
    except Exception as e:
        print(f"❌ Error opening parquet file: {e}")
        sys.exit(1)

    print("📥 Starting true stream ingestion into 'master_taxi_features'...")
    
    total_rows_inserted = 0
    
    # iter_batches streams a fixed number of rows from disk into RAM sequentially
    # batch_size=50000 keeps memory capped at roughly a few megabytes per iteration
    try:
        for i, batch in enumerate(parquet_file.iter_batches(batch_size=50000)):
            # 1. Convert ONLY this specific 50k batch to a Pandas DataFrame
            chunk_df = batch.to_pandas()
            
            # 2. Append this batch directly to the database
            chunk_df.to_sql(
                name='master_taxi_features',
                con=engine,
                if_exists='append',
                index=False
            )
            
            total_rows_inserted += len(chunk_df)
            print(f"🚀 Streamed batch {i+1} | Rows in batch: {len(chunk_df)} | Total ingested: {total_rows_inserted}")
            
            # Explicitly clear temporary variables from memory context
            del chunk_df
            
        print(f"\n🎉 Success! Safely streamed a total of {total_rows_inserted} rows to Postgres with a flat memory footprint.")
        
    except Exception as e:
        print(f"\n❌ Pipeline failed during streaming: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()