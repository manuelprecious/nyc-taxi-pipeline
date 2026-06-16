import os
import gc
import numpy as np
import pandas as pd
from catboost import Pool, CatBoostClassifier
from sklearn.metrics import classification_report, accuracy_score, roc_auc_score

# Standard local import
import data_loader
import utils  # <--- Guardrail utility import

# UPDATED: Accept binaries_folder as an explicit third parameter
def train_tipping_model(output_models_dir, trained_data_dir, binaries_folder):
    
    # 1. Load data
    X_train, X_test, y_train, y_test, feature_names = data_loader.load_catboost_tipping_presence_matrix(
        trained_dir=trained_data_dir,
        binaries_folder=binaries_folder
    )

    # 🛡️ THE PURGE: Apply guardrail immediately after loading
    # We pass 'tip_amount' as the target to keep, ensuring it is NOT purged.
    X_train, X_test, feature_names = utils.apply_leakage_guardrail(
        X_train, X_test, feature_names, target_column='tip_amount'
    )

    # 2. Package arrays into training Pools
    print("📦 Packing 190-dimensional classification matrices into Pools...")
    train_pool = Pool(X_train, y_train, feature_names=feature_names)
    test_pool = Pool(X_test, y_test, feature_names=feature_names)

    # 3. Configure classification parameters
    clf_params = {
        'iterations': 250,
        'learning_rate': 0.05,
        'depth': 8,
        'loss_function': 'Logloss',
        'eval_metric': 'AUC',          
        'random_seed': 42,
        'thread_count': 2,              # Guardrail to protect 8GB RAM
        'verbose': 25,
        'used_ram_limit': '6gb'
    }

    print("🚀 Training High-Capacity CatBoost Tip Propensity Classifier (Model 4/6)...")
    cb_clf = CatBoostClassifier(**clf_params)
    cb_clf.fit(train_pool, eval_set=test_pool, use_best_model=True)

    # 4. Generate Evaluation Analytics
    print("🔮 Computing boundary probability matrices...")
    preds = cb_clf.predict(test_pool)
    pred_probs = cb_clf.predict_proba(test_pool)[:, 1]

    acc = accuracy_score(y_test, preds)
    roc_auc = roc_auc_score(y_test, pred_probs)
    report = classification_report(y_test, preds, digits=4)

    print(f"\n======= PRODUCTION PERFORMANCE PROFILE: MODEL 4 (TIP CLASSIFIER) =======")
    print(f"---------------------------------------------------------------------------------")
    print(f"🔹 Accuracy Score:                 {acc:.4f} ({acc*100:.2f}%)")
    print(f"🔹 ROC-AUC Discrimination Index:    {roc_auc:.4f}")
    print(f"---------------------------------------------------------------------------------")
    print(f"📋 Realized Confusion Space Metrics Breakdown:\n")
    print(report)
    print(f"---------------------------------------------------------------------------------")

    # 5. Save verified production binary weights
    os.makedirs(output_models_dir, exist_ok=True)
    cb_clf.save_model(os.path.join(output_models_dir, "production_model_4_tip_classifier.cbm"))
    print("💾 Model 4 classification weights successfully locked to disk.")

    # Clean up memory allocation
    del X_train, X_test, y_train, y_test, train_pool, test_pool, cb_clf, preds, pred_probs
    gc.collect()