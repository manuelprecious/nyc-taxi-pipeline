import os
import gc
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor, Pool
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Standard local import
import data_loader
import utils  # <--- Guardrail utility import

# UPDATED: Accept binaries_folder as an explicit third parameter
def train_intensity_model(output_models_dir, trained_data_dir, binaries_folder):
    
    # 1. Load data
    X_train, X_test, y_train, y_test, feature_names = data_loader.load_catboost_high_capacity_matrix(
        'demand_intensity_index', 
        trained_dir=trained_data_dir,
        binaries_folder=binaries_folder
    )

    # 🛡️ THE PURGE: Apply guardrail immediately after loading
    # We pass 'demand_intensity_index' as the target to keep, ensuring it is NOT purged.
    X_train, X_test, feature_names = utils.apply_leakage_guardrail(
        X_train, X_test, feature_names, target_column='demand_intensity_index'
    )

    # 2. Package data inside optimized CatBoost Pools
    print("📦 Packing 190-dimensional intensity matrices into symmetric training Pools...")
    train_pool = Pool(X_train, y_train, feature_names=feature_names)
    test_pool = Pool(X_test, y_test, feature_names=feature_names)

    # 3. Configure symmetric hyperparameters for the intensity regression target
    cat_params = {
        'iterations': 250,
        'learning_rate': 0.05,
        'depth': 8,                    
        'loss_function': 'RMSE',
        'eval_metric': 'RMSE',
        'random_seed': 42,
        'thread_count': 2,            # Guardrail to protect 8GB RAM
        'verbose': 25,                # Monitor convergence every 25 trees
        'used_ram_limit': '6gb'       # Prevent system freezing
    }

    print("🚀 Training High-Capacity CatBoost Demand Intensity Indexer (Model 6/6)...")
    cb_model = CatBoostRegressor(**cat_params)
    cb_model.fit(train_pool, eval_set=test_pool, use_best_model=True)

    # 4. Generate Predictions for Comprehensive Metrics
    print("🔮 Extracting evaluation metrics...")
    preds = cb_model.predict(test_pool)

    mae = mean_absolute_error(y_test, preds)
    mse = mean_squared_error(y_test, preds)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, preds)

    # Baseline MAPE calculation
    non_zero_mask = y_test > 0.001
    mape = np.mean(np.abs((y_test[non_zero_mask] - preds[non_zero_mask]) / y_test[non_zero_mask])) * 100

    # Advanced Residual Analytics
    residuals = y_test - preds
    mean_residual = np.mean(residuals)
    skewness_residual = pd.Series(residuals).skew()

    print(f"\n======= OFFICIAL PERFORMANCE PROFILE: MODEL 6 (DEMAND INTENSITY INDEXER) =======")
    print(f"-------------------------------------------------------------------------")
    print(f"🔹 MAE    (Mean Absolute Error):            {mae:.4f}")
    print(f"🔹 MSE    (Mean Squared Error):             {mse:.4f}")
    print(f"🔹 RMSE   (Root Mean Squared Error):        {rmse:.4f}")
    print(f"🔹 R²     (Variance Explained Index):       {r2:.4f}  ({r2*100:.2f}% explained)")
    print(f"🔹 MAPE   (Mean Absolute Percent Error):    {mape:.2f}%")
    print(f"-------------------------------------------------------------------------")
    print(f"🔸 Symmetric Mean Error Bias (Avg Residual): {mean_residual:.4f}")
    print(f"🔸 Residual Skewness Profile:              {skewness_residual:.4f}")
    print(f"-------------------------------------------------------------------------")

    # 5. Checkpoint the production weights
    os.makedirs(output_models_dir, exist_ok=True)
    cb_model.save_model(os.path.join(output_models_dir, "production_model_6_intensity.cbm"))
    print("💾 Model 6 production weights successfully finalized on disk.")

    # Clean up memory spaces
    del X_train, X_test, y_train, y_test, train_pool, test_pool, cb_model, preds
    gc.collect()