# ml-service/api/services/model_loader.py
import os
import joblib  # <-- Change this back to joblib
from catboost import CatBoostRegressor, CatBoostClassifier

# Absolute paths to your 8 production model binaries on the VM
GMM_PATH = '/home/nyc-taxi-pipeline/ml-service/exported_models/unsupervised/gmm_final.pkl'
SCALER_PATH = '/home/nyc-taxi-pipeline/ml-service/exported_models/unsupervised/scaler_gmm.pkl'
MODELS_DIR = '/home/nyc-taxi-pipeline/ml-service/exported_models/supervised'

MODEL_PATHS = {
    'duration': os.path.join(MODELS_DIR, 'production_model_1_duration.cbm'),
    'revenue': os.path.join(MODELS_DIR, 'production_model_2_revenue.cbm'),
    'efficiency': os.path.join(MODELS_DIR, 'production_model_3_efficiency.cbm'),
    'tip_presence': os.path.join(MODELS_DIR, 'production_model_4_tip_classifier.cbm'),
    'demand': os.path.join(MODELS_DIR, 'production_model_5_demand.cbm'),
    'intensity': os.path.join(MODELS_DIR, 'production_model_6_intensity.cbm')
}

_MODEL_CACHE = {}

def load_all_models():
    """
    Loads all 8 model binaries from disk into RAM exactly once.
    This prevents slow disk reads during live API inference requests.
    """
    global _MODEL_CACHE
    model = None
    
    if _MODEL_CACHE:
        return
        
    print("⏳ Loading 8 model binaries into memory cache...")
    
    # 1. Load the Unsupervised Gaussian Mixture Model
    if not os.path.exists(GMM_PATH):
        raise FileNotFoundError(f"❌ GMM binary missing at: {GMM_PATH}")
        
    # Read using joblib directly even though the extension is .pkl
    _MODEL_CACHE['gmm'] = joblib.load(GMM_PATH)
    print("✅ Loaded: GMM Spatial Model")

    # Load the Unsupervised StandardScaler weights
    if not os.path.exists(SCALER_PATH):
        raise FileNotFoundError(f"❌ Scaler binary missing at: {SCALER_PATH}")
        
    _MODEL_CACHE['scaler'] = joblib.load(SCALER_PATH)
    print("✅ Loaded: GMM StandardScaler Weights")
    
    # 2. Load the Supervised CatBoost Regressors and Classifiers
    for model_key, path in MODEL_PATHS.items():
        if not os.path.exists(path):
            raise FileNotFoundError(f"❌ Model binary missing at: {path}")
            
        if model_key == 'tip_presence':
            model = CatBoostClassifier()
        else:
            model = CatBoostRegressor()
            
        model.load_model(path)
        _MODEL_CACHE[model_key] = model
        print(f"✅ Loaded: Model '{model_key}'")
        
    print("🚀 All models are warm in memory and ready for inference!")

def get_model(model_key: str):
    """
    Retrieves a warm model pointer directly from RAM.
    """
    if not _MODEL_CACHE:
        load_all_models()
        
    if model_key not in _MODEL_CACHE:
        raise KeyError(f"Model key '{model_key}' does not exist in the loader cache.")
        
    return _MODEL_CACHE[model_key]