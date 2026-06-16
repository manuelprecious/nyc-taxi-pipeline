#!/bin/bash

# --- Environment Configuration ---
export TAXI_RAW_DIR="../data/raw"
export PIPELINE_START_YEAR=2021
export PIPELINE_END_YEAR=2021

# 1. Structured Parquet Data Layer Directories
export PROCESSED_NOT_TRAINED_DATA_DIR="../data/processed/untrained"
export UNTRAINED_DATA_PATH="../data/processed/untrained/master_taxi_untrained.parquet"
export TRAINED_DATA_DIR="../data/processed/trained"

# 2. Raw Numerical Matrix Layer Directory
# CLEANED: Shared, clean path configuration stripped of modeling phase suffixes
export BINARIES_FOLDER="../data/binaries"

# 3. Serialized Model Checkpoint Directories (Phase Specific Storage)
export MODEL_EXPORT_DIR_UNSUPERVISED="./exported_models/unsupervised"
export MODEL_EXPORT_DIR_SUPERVISED="./exported_models/supervised"

# 4. Model Hyperparameters
export GMM_N_COMPONENTS=130

# --- Execute the Python Pipeline ---
echo "🚀 Starting ML Pipeline for years $PIPELINE_START_YEAR to $PIPELINE_END_YEAR..."
python main.py
echo "✅ Pipeline execution finished."