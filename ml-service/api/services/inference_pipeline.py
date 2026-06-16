# ml-service/api/services/inference_pipeline.py
import numpy as np
import pandas as pd
from typing import Dict, Any

# Import your unified model loader cache engine
from api.services.model_loader import load_all_models, get_model

# Import all factories bubbled up neatly via the transformers package namespace
from api.services.transformers import (
    TaxiPipelineTransformer,
    extract_duration_features,
    extract_revenue_features,
    extract_efficiency_features,
    extract_tip_presence_features,
    extract_demand_features,
    extract_intensity_features
)

# Import the GMM transformer
from api.services.transformers.gmm_transformer import extract_gmm_features

# Import the Pydantic model for type hinting
from api.schemas.input_validation import FrontendRidePayload


class LatentGmmEngine:
    """
    Orchestration layer for the Unsupervised spatial density extractor.
    Converts raw trip coordinates into a 130-dimensional spatial density map.
    """
    def __init__(self):
        # Ensure the GMM model binary is warm in memory on initialization
        load_all_models()
        self.gmm_model = get_model('gmm')
        self.scaler = get_model('scaler')

    def extract_latent_coordinates(self, master_df: pd.DataFrame) -> np.ndarray:
        """
        Extracts spatial vectors matching the original GMM training columns
        and computes the 130 probability density fields.
        """
        X_gmm = extract_gmm_features(master_df, trained_scaler=self.scaler)
        
        # Compute the 130 probability density values using the 53 sorted, scaled features
        gmm_probabilities = self.gmm_model.predict_proba(X_gmm)
        return gmm_probabilities


class SupervisedPredictorPool:
    """
    The master orchestration assembly line. Coordinates all 6 feature factories 
    and handles dependent stacked data distribution to the warm CatBoost models.
    """
    def __init__(self):
        # Warm up all 6 CatBoost binaries in RAM safely
        load_all_models()
        
        # Initialize the base engineering pipeline class
        self.base_transformer = TaxiPipelineTransformer()
        
        # Initialize the GMM feature extractor engine
        self.gmm_engine = LatentGmmEngine()
        
        # Map out explicit pointers to the 6 warm model targets in RAM
        self.models = {
            'duration': get_model('duration'),
            'revenue': get_model('revenue'),
            'efficiency': get_model('efficiency'),
            'tip_presence': get_model('tip_presence'),
            'demand': get_model('demand'),
            'intensity': get_model('intensity')
        }

    def predict_all(self, raw_payload: FrontendRidePayload) -> Dict[str, Any]:
        """
        Executes the full end-to-end multi-model stacked pipeline.
        Wraps the input in a DotDict so your existing transformers see dot-notation attributes.
        """
        
        # Helper class to bridge the gap between Pydantic/Dict and the Transformer's object expectations
        class DotDict:
            def __init__(self, d):
                for k, v in d.items():
                    setattr(self, k, v)
        
        # Convert to dictionary and then to dot-accessible object
        payload_obj = DotDict(raw_payload.model_dump())
        
        # --- PHASE 1: BASE DATA ENGINEERING ---
        # Mutate the raw frontend request payload into a 1-row Master DataFrame
        master_df = self.base_transformer.generate_master_dataframe(payload_obj)
        
        # --- PHASE 2: UNSUPERVISED LATENT STACKING ---
        # Generate the 130 probability spatial vector coordinates
        gmm_probs = self.gmm_engine.extract_latent_coordinates(master_df)

        # --- PHASE 3: INDEPENDENT MODELS INFERENCE ---
        # Model 1: Trip Duration (Regressor)
        X_duration = extract_duration_features(master_df)
        pred_duration = float(self.models['duration'].predict(X_duration)[0])

        # Model 2: Trip Revenue (Regressor)
        X_revenue = extract_revenue_features(master_df)
        pred_revenue = float(self.models['revenue'].predict(X_revenue)[0])

        # Model 3: Efficiency Score (Regressor)
        X_efficiency = extract_efficiency_features(master_df)
        pred_efficiency = float(self.models['efficiency'].predict(X_efficiency)[0])

        # --- PHASE 4: DEPENDENT STACKED MODELS INFERENCE ---
        # Model 4: Tip Presence (Classifier -> returns probability of class 1)
        X_tip = extract_tip_presence_features(master_df, gmm_probs)
        pred_tip_prob = float(self.models['tip_presence'].predict_proba(X_tip)[0][1])

        # Model 5: Zone Demand (Regressor)
        X_demand = extract_demand_features(master_df, gmm_probs)
        pred_demand = float(self.models['demand'].predict(X_demand)[0])

        # Model 6: Demand Intensity Index (Regressor via tip_amount_tf script logic)
        X_intensity = extract_intensity_features(master_df, gmm_probs)
        pred_intensity = float(self.models['intensity'].predict(X_intensity)[0])

        # --- PHASE 5: FLOORED AGGREGATION & METRIC RESPONSE PACKAGING ---
        return {
            "predicted_duration_minutes": max(0.0, pred_duration),
            "predicted_revenue_amount": max(0.0, pred_revenue),
            "efficiency_score": float(pred_efficiency),
            "tip_presence_probability": float(pred_tip_prob),
            "zone_demand_total_rides": max(0.0, pred_demand),
            "demand_intensity_index": max(0.0, pred_intensity)
        }