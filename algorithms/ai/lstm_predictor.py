import numpy as np
import pandas as pd
import os

SEQ_LEN = 10
TARGET_COL = 'LTE/5g Category'

def create_sequences(data, seq_len=SEQ_LEN):
    X, y = [], []
    for i in range(len(data) - seq_len):
        X.append(data[i:i+seq_len])
        y.append(data[i+seq_len])
    return np.array(X), np.array(y)

def train_lstm(csv_path: str):
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout
    from tensorflow.keras.callbacks import EarlyStopping

    df = pd.read_csv(csv_path).fillna(0)
    print(f"[LSTM] Dataset : {df.shape[0]} lignes")

    # Utiliser 'Packet delay' comme série temporelle principale
    series_col = 'Packet delay'
    if series_col not in df.columns:
        series_col = df.select_dtypes(include=[np.number]).columns[0]
    print(f"[LSTM] Série temporelle : {series_col}")

    series = df[series_col].values.reshape(-1, 1).astype(np.float32)
    mn, mx = series.min(), series.max()
    series = (series - mn) / (mx - mn + 1e-8)

    X, y = create_sequences(series)
    split = int(0.8 * len(X))
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    model = Sequential([
        LSTM(64, return_sequences=True, input_shape=(SEQ_LEN, 1)),
        Dropout(0.2),
        LSTM(32),
        Dropout(0.2),
        Dense(1)
    ])
    model.compile(optimizer='adam', loss='mse')

    es = EarlyStopping(patience=5, restore_best_weights=True)
    model.fit(X_train, y_train, epochs=50, batch_size=32,
              validation_data=(X_test, y_test),
              callbacks=[es], verbose=1)

    preds = model.predict(X_test)
    rmse = np.sqrt(np.mean((preds - y_test)**2))
    print(f"\n[LSTM] ✅ RMSE normalisé : {rmse:.4f}")

    os.makedirs('models', exist_ok=True)
    model.save('models/lstm_model.h5')
    print("[LSTM] Modèle sauvegardé → models/lstm_model.h5")
    return model

if __name__ == "__main__":
    import sys
    csv = sys.argv[1] if len(sys.argv) > 1 else "dataset/network_slicing_5g.csv"
    train_lstm(csv)
