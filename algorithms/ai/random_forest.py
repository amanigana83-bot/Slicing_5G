import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
import pickle, os

TOTAL_PRB = 52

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

def train_random_forest(csv_path: str):
    df = pd.read_csv(csv_path)
    print(f"[RF] Dataset : {df.shape[0]} lignes, {df.shape[1]} colonnes")

    df['slice_type'] = map_to_slice(df)
    print(f"[RF] Distribution slices:\n{df['slice_type'].value_counts()}")

    # Features numériques SEULEMENT (pas les colonnes de service binaires)
    service_cols = ['IoT','IoT Devices','Healthcare','Industry 4.0',
                    'Public Safety','AR/VR/Gaming','Smartphone',
                    'Smart City & Home','Smart Transportation',
                    'GBR','Non-GBR','LTE/5G']
    cols = [c for c in df.columns
            if c not in service_cols + ['slice_type', 'LTE/5g Category']
            and df[c].dtype in [np.float64, np.int64]]
    print(f"[RF] Features utilisées : {cols}")

    X = df[cols].fillna(0).values
    le = LabelEncoder()
    y = le.fit_transform(df['slice_type'])
    print(f"[RF] Classes : {le.classes_}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)

    model = RandomForestClassifier(
        n_estimators=200, max_depth=15,
        min_samples_split=5, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"\n[Random Forest] ✅ Accuracy : {acc*100:.2f}%")
    print(classification_report(y_test, y_pred, target_names=le.classes_))

    os.makedirs('models', exist_ok=True)
    with open('models/rf_model.pkl', 'wb') as f:
        pickle.dump((model, le, cols), f)
    print("[RF] Modèle sauvegardé → models/rf_model.pkl")
    return model, le, cols, acc

if __name__ == "__main__":
    import sys
    csv = sys.argv[1] if len(sys.argv) > 1 else "dataset/network_slicing_5g.csv"
    train_random_forest(csv)
