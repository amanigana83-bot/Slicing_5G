import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import glob
csv_files = glob.glob("dataset/*.csv")
if not csv_files:
    print("ERREUR : Aucun CSV trouvé dans dataset/")
    sys.exit(1)
CSV = csv_files[0]
print(f"[INFO] Dataset : {CSV}")

print("\n" + "="*55)
print("  5G Network Slicing — Entraînement IA")
print("="*55)

from algorithms.ai.random_forest import train_random_forest
rf_model, le, cols, rf_acc = train_random_forest(CSV)

from algorithms.ai.gradient_boosting import train_xgboost
xgb_model, xgb_acc = train_xgboost(CSV)

from algorithms.ai.lstm_predictor import train_lstm
lstm_model = train_lstm(CSV)

from algorithms.ai.rl_dqn import train_dqn
dqn_model = train_dqn()

# ── Résumé avec vraies valeurs ──────────────────────────────
print("\n" + "="*55)
print("  RÉSUMÉ DES PERFORMANCES RÉELLES")
print("="*55)
print(f"  Random Forest  : {rf_acc*100:.2f}% accuracy")
print(f"  XGBoost        : {xgb_acc*100:.2f}% accuracy")
print(f"  LSTM           : RMSE réel dans les logs ci-dessus")
print(f"  DQN  (RL)      : Reward final dans les logs ci-dessus")
print("="*55)
print("\n[OK] Modèles sauvegardés dans ml_training/models/")
