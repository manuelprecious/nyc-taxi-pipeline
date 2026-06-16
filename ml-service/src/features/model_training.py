import os
import sys
import gc
import time
import joblib
from datetime import datetime
from sklearn.mixture import GaussianMixture
from tqdm.auto import tqdm

def log_debug(msg):
    """Force print with timestamp for monitoring heavy fit."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] DEBUG: {msg}")
    sys.stdout.flush()

def train_gmm_behavior_model(X_clean, model_export_dir, n_components=130):
    """
    Exact duplicate of notebook cell 2 training loop.
    Accepts data matrices, target export paths, and components dynamically.
    Executes the manual EM iterative loop and serializes the model checkpoint.
    """
    model_path = os.path.join(model_export_dir, "gmm_final.pkl")
    
    # Ensure directories exist before we even start
    os.makedirs(model_export_dir, exist_ok=True)

    # --- 1. INITIALIZATION & CLEANUP ---
    log_debug("Cleaning RAM for fresh start...")
    gc.collect()

    final_gmm = GaussianMixture(
        n_components=n_components, 
        covariance_type='diag', 
        random_state=42, 
        warm_start=True,
        max_iter=1,
        reg_covar=1e-2
    )

    # --- 2. TRAINING LOOP ---
    log_debug(f"Starting EM Loop (k={n_components}, diag)...")
    
    try:
        with tqdm(total=60, desc="GMM Training") as pbar:
            for i in range(60):
                final_gmm.fit(X_clean)
                pbar.set_postfix({"LB": f"{final_gmm.lower_bound_:.4f}"})
                pbar.update(1)
                
                if final_gmm.converged_:
                    log_debug(f"Convergence reached at iteration {i+1}")
                    break
                
                if i % 5 == 0:
                    gc.collect()

        # --- 3. PERSIST THE MODEL BRAIN ---
        log_debug(f"Saving model to {model_path}...")
        joblib.dump(final_gmm, model_path)
        
        return final_gmm
        
    except Exception as e:
        log_debug(f"CRITICAL ERROR DURING TRAINING: {e}")
        raise