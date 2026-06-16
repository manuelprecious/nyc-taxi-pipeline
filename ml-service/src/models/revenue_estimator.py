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
def train_revenue_model(output_models_dir, trained_data_dir):
    # 1. Load data
    X_train, X_test, y_train, y_test, feature_names = data_loader.load_pure_baseline_matrix(
        'total_amount', 
        trained_dir=trained_data_dir
    )

    # 🛡️ THE PURGE: Apply guardrail immediately after loading
    # We pass 'total_amount' as the target to keep, ensuring it is NOT purged.
    # Other leaked metrics (like efficiency_score) will still be purged.
    X_train, X_test, feature_names = utils.apply_leakage_guardrail(
        X_train, X_test, feature_names, target_column='total_amount'
    )

    # 2. Package data inside optimized CatBoost Pools
    print("📦 Packing revenue data matrices into symmetric training Pools...")
    train_pool = Pool(X_train, y_train, feature_names=feature_names)
    test_pool = Pool(X_test, y_test, feature_names=feature_names)

    # 3. Configure CatBoost hyperparameters for the financial target space
    cat_params = {
        'iterations': 250,
        'learning_rate': 0.05,
        'depth': 8,                    
        'loss_function': 'RMSE',
        'eval_metric': 'RMSE',
        'random_seed': 42,
        'thread_count': 2,            # Guardrail to protect 8GB RAM
        'verbose': 25,                # Prints metrics every 25 trees
        'used_ram_limit': '6gb'       # Hard floor to prevent system freezing
    }

    print("🚀 Training Level-Wise Symmetric CatBoost Revenue Estimator (Model 2/6)...")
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
    non_zero_mask = y_test > 0.5
    mape = np.mean(np.abs((y_test[non_zero_mask] - preds[non_zero_mask]) / y_test[non_zero_mask])) * 100

    # Advanced Residual Analytics
    residuals = y_test - preds
    mean_residual = np.mean(residuals)
    skewness_residual = pd.Series(residuals).skew()

    print(f"\n======= OFFICIAL PERFORMANCE PROFILE: MODEL 2 (REVENUE ESTIMATOR) =======")
    print(f"-------------------------------------------------------------------------")
    print(f"🔹 MAE    (Mean Absolute Error):            ${mae:.4f}")
    print(f"🔹 MSE    (Mean Squared Error):             {mse:.4f}")
    print(f"🔹 RMSE   (Root Mean Squared Error):        ${rmse:.4f}")
    print(f"🔹 R²     (Variance Explained Index):       {r2:.4f}  ({r2*100:.2f}% explained)")
    print(f"🔹 MAPE   (Mean Absolute Percent Error):    {mape:.2f}%")
    print(f"-------------------------------------------------------------------------")
    print(f"🔸 Symmetric Mean Error Bias (Avg Residual): ${mean_residual:.4f}")
    print(f"🔸 Residual Skewness Profile:              {skewness_residual:.4f}")
    print(f"-------------------------------------------------------------------------")

    # 5. Checkpoint the production weights
    os.makedirs(output_models_dir, exist_ok=True)
    cb_model.save_model(os.path.join(output_models_dir, "production_model_2_revenue.cbm"))
    print("💾 Model 2 production weights successfully finalized on disk.")

    # Clean up memory spaces
    del X_train, X_test, y_train, y_test, train_pool, test_pool, cb_model, preds
    gc.collect()