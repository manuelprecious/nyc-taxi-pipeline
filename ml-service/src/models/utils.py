# src/models/utils.py
import pandas as pd
import numpy as np

def apply_leakage_guardrail(X_train, X_test, feature_names, target_column):
    """
    Purges leakage metrics from either Pandas DataFrames or NumPy arrays.
    """
    LEAKAGE_BLACKLIST = [
        'fare_amount', 'extra', 'mta_tax', 'tolls_amount', 
        'improvement_surcharge', 'total_amount', 'congestion_surcharge', 
        'surcharge_ratio', 'efficiency_score', 'revenue_density'
    ]
    
    # 1. Handle Pandas DataFrame
    if isinstance(X_train, pd.DataFrame):
        cols_to_drop = [c for c in LEAKAGE_BLACKLIST if c in X_train.columns and c != target_column]
        if cols_to_drop:
            print(f"🛡️ GUARDRAIL ACTIVE (DF): Dropping {cols_to_drop}")
            X_train = X_train.drop(columns=cols_to_drop, errors='ignore')
            X_test = X_test.drop(columns=cols_to_drop, errors='ignore')
            feature_names = [f for f in feature_names if f not in cols_to_drop]

    # 2. Handle NumPy Array
    elif isinstance(X_train, np.ndarray):
        # Find indices of columns to drop based on feature_names
        indices_to_drop = [i for i, name in enumerate(feature_names) if name in LEAKAGE_BLACKLIST and name != target_column]
        
        if indices_to_drop:
            print(f"🛡️ GUARDRAIL ACTIVE (Array): Dropping indices {indices_to_drop}")
            X_train = np.delete(X_train, indices_to_drop, axis=1)
            X_test = np.delete(X_test, indices_to_drop, axis=1)
            feature_names = [name for i, name in enumerate(feature_names) if i not in indices_to_drop]
            
    return X_train, X_test, feature_names