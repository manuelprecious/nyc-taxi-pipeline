import os
import sys

# Maintain relative lookup safety if this module is called standalone
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

# Internal module imports
import duration_predictor
import revenue_estimator
import efficiency_scorer
import tip_classifier
import demand_predictor
import intensity_indexer

# Only expose the orchestrator function to external callers
__all__ = ["run_supervised_pipeline"]

def run_supervised_pipeline(output_models_dir, trained_data_dir, binaries_folder):
    """
    Production MLOps Pipeline Orchestrator.
    Strictly requires explicit paths for data sources and export directories.
    """
    # Enforce output directory presence
    if not output_models_dir:
        raise ValueError("❌ Execution failed: 'output_models_dir' must be explicitly provided.")
        
    # Enforce input data directory presence and disk existence
    if not trained_data_dir or not os.path.exists(trained_data_dir):
        raise ValueError(f"❌ Execution failed: 'trained_data_dir' is missing or invalid: {trained_data_dir}")
        
    os.makedirs(output_models_dir, exist_ok=True)
    
    print("🏁 Starting Full Production Supervised Training Pipeline...\n")
    
    # 1. Base Feature Architecture
    duration_predictor.train_duration_model(output_models_dir, trained_data_dir)
    revenue_estimator.train_revenue_model(output_models_dir, trained_data_dir)
    efficiency_scorer.train_efficiency_model(output_models_dir, trained_data_dir)
    
    # 2. High-Capacity Behavioral GMM Features Architecture
    tip_classifier.train_tipping_model(output_models_dir, trained_data_dir, binaries_folder)
    demand_predictor.train_demand_model(output_models_dir, trained_data_dir, binaries_folder)
    intensity_indexer.train_intensity_model(output_models_dir, trained_data_dir, binaries_folder)
    
    print("\n✅ SUCCESS: All 6 production model weights successfully trained and updated.")
    