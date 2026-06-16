import os
import gc
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor, Pool
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Standard local import
import data_loader
import utils  # <--- Guardrail utility import

# Change 2: Accept trained_data_dir as an explicit argument alongside output_models_dir
def train_efficiency_model(output_models_dir, trained_data_dir):
    
    # 1. Load data
    X_train, X_test, y_train, y_test, feature_names = data_loader.load_pure_baseline_matrix(
        'efficiency_score', 
        trained_dir=trained_data_dir
    )

    # 🛡️ THE PURGE: Apply guardrail immediately after loading
    # We pass 'efficiency_score' as the target to keep, ensuring it is NOT purged.
    X_train, X_test, feature_names = utils.apply_leakage_guardrail(
        X_train, X_test, feature_names, target_column='efficiency_score'
    )

    # 🌲 TARGET TRANSFORMATION: Squelch extreme right-tail skewness
    print("🌲 Applying log1p transformation to efficiency targets to neutralize outliers...")
    y_train_log = np.log1p(y_train)
    y_test_log = np.log1p(y_test)

    # 2. Package data inside optimized CatBoost Pools (using log-transformed targets)
    print("📦 Packing efficiency data matrices into symmetric training Pools...")
    train_pool = Pool(X_train, y_train_log, feature_names=feature_names)
    test_pool = Pool(X_test, y_test_log, feature_names=feature_names)

    # 3. Configure symmetric hyperparameters for the optimization target
    cat_params = {
        'iterations': 250,
        'learning_rate': 0.05,
        'depth': 8,                    
        'loss_function': 'RMSE',
        'eval_metric': 'RMSE',
        'random_seed': 42,
        'thread_count': 2,            # Protect 8GB RAM
        'verbose': 25,                # Monitor convergence every 25 trees
        'used_ram_limit': '6gb'       # Prevent system freezing
    }

    print("🚀 Training Level-Wise Symmetric CatBoost Efficiency Scorer (Model 3/6)...")
    cb_model = CatBoostRegressor(**cat_params)
    cb_model.fit(train_pool, eval_set=test_pool, use_best_model=True)

    # 4. Generate Predictions for Metrics Evaluation
    print("🔮 Extracting evaluation metrics...")
    log_preds = cb_model.predict(test_pool)

    # 🔄 INVERSE TRANSFORMATION: Restore raw scale for true production validation logs
    preds = np.expm1(log_preds)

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

    print(f"\n======= OFFICIAL PERFORMANCE PROFILE: MODEL 3 (EFFICIENCY SCORER) =======")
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
    cb_model.save_model(os.path.join(output_models_dir, "production_model_3_efficiency.cbm"))
    print("💾 Model 3 production weights successfully finalized on disk.")

    # Clean up memory spaces
    del X_train, X_test, y_train, y_test, y_train_log, y_test_log, train_pool, test_pool, cb_model, log_preds, preds
    gc.collect()