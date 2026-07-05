import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
import pickle, os

# Features UNIQUEMENT numériques — sans colonnes binaires de service
FEATURE_COLS = ['Time', 'Packet Loss Rate', 'Packet delay']

def map_to_slice(df):
    def assign_slice(row):
        if row.get('IoT', 0) == 1 or row.get('IoT Devices', 0) == 1:
            return 'mMTC'
        elif (row.get('Healthcare', 0) == 1 or
              row.get('Industry 4.0', 0) == 1 or
              row.get('Public Safety', 0) == 1):
            return 'URLLC'
        else:
            return 'eMBB'
    return df.apply(assign_slice, axis=1)

def train_xgboost(csv_path: str):
    df = pd.read_csv(csv_path)
    print(f"[XGB] Dataset : {df.shape[0]} lignes")

    df['slice_type'] = map_to_slice(df)
    print(f"[XGB] Distribution slices:\n{df['slice_type'].value_counts()}")

    cols = [c for c in FEATURE_COLS if c in df.columns]
    print(f"[XGB] Features : {cols}")

    X = df[cols].fillna(0).values
    le = LabelEncoder()
    y = le.fit_transform(df['slice_type'])
    n_classes = len(le.classes_)
    print(f"[XGB] Classes : {le.classes_} ({n_classes} classes)")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)

    model = xgb.XGBClassifier(
        n_estimators=300, max_depth=6,
        learning_rate=0.05, subsample=0.8,
        colsample_bytree=0.8,
        objective='binary:logistic' if n_classes == 2 else 'multi:softmax',
        eval_metric='logloss' if n_classes == 2 else 'mlogloss',
        random_state=42, verbosity=0)

    model.fit(X_train, y_train, verbose=False)

    acc = accuracy_score(y_test, model.predict(X_test))
    print(f"\n[XGBoost] ✅ Accuracy : {acc*100:.2f}%")
    print(classification_report(y_test, model.predict(X_test),
                                 target_names=le.classes_))

    os.makedirs('models', exist_ok=True)
    with open('models/xgb_model.pkl', 'wb') as f:
        pickle.dump((model, le, cols), f)
    print("[XGB] Modèle sauvegardé → models/xgb_model.pkl")
    return model, acc

if __name__ == "__main__":
    import sys
    csv = sys.argv[1] if len(sys.argv) > 1 else "dataset/network_slicing_5g.csv"
    train_xgboost(csv)
