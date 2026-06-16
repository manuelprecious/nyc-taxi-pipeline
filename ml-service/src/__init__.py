"""
ML Service: NYC Taxi Behavioral Intelligence Pipeline
Modular entry point for Ingestion, Extraction, Latent Training, and Supervised Optimization.
"""

# Core Data Ingestion logic
from .ingestion.loader import load_and_clean_range

# Feature Orchestration and GMM Training logic
from .features import FeaturePipeline, run_latent_training

# Supervised Phase 3 Orchestration logic
from .models import run_supervised_pipeline

__version__ = "0.1.0"
__author__ = "Emma Precious Nangoye"

# Defines the public API for the 'src' package
__all__ = [
    "load_and_clean_range", 
    "FeaturePipeline", 
    "run_latent_training",
    "run_supervised_pipeline"
]