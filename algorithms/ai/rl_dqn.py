import numpy as np
import gymnasium as gym
from gymnasium import spaces
from stable_baselines3 import DQN
import os

TOTAL_PRB = 52

class SlicingEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(self):
        super().__init__()
        self.observation_space = spaces.Box(
            low=0.0, high=float(TOTAL_PRB), shape=(9,), dtype=np.float32)
        self.action_space = spaces.Discrete(27)
        self.current_alloc = np.array([25.0, 15.0, 12.0], dtype=np.float32)
        self.step_count = 0

    def _decode_action(self, action):
        deltas = []
        for _ in range(3):
            deltas.append((action % 3 - 1) * 4.0)
            action //= 3
        return np.array(deltas, dtype=np.float32)

    def step(self, action):
        delta = self._decode_action(action)
        self.current_alloc = np.clip(self.current_alloc + delta, 5, 40)
        total = self.current_alloc.sum()
        if total > TOTAL_PRB:
            self.current_alloc = (self.current_alloc / total * TOTAL_PRB)

        demand     = np.random.uniform(5, 30, 3).astype(np.float32)
        latency    = max(0.001, 1.0 - self.current_alloc[1] / 30.0)
        throughput = self.current_alloc[0] * 6.5
        loss       = max(0.0, 0.05 - self.current_alloc[2] / 500.0)

        reward  =  min(throughput / 200.0, 1.0)
        reward -= max(latency - 0.002, 0) * 10
        reward -= loss * 5
        reward -= 0.01 * abs(self.current_alloc.sum() - TOTAL_PRB)

        obs = np.concatenate([
            self.current_alloc, demand, [latency, throughput, loss]
        ]).astype(np.float32)
        self.step_count += 1
        terminated = self.step_count >= 1000
        return obs, float(reward), terminated, False, {}

    def reset(self, seed=None, options=None):   # ← seed accepté ici
        super().reset(seed=seed)
        self.current_alloc = np.array([25.0, 15.0, 12.0], dtype=np.float32)
        self.step_count = 0
        obs = np.zeros(9, dtype=np.float32)
        return obs, {}

def train_dqn():
    env = SlicingEnv()
    model = DQN(
        'MlpPolicy', env,
        learning_rate=1e-4,
        buffer_size=50000,
        batch_size=64,
        gamma=0.99,
        exploration_fraction=0.3,
        verbose=1
    )
    print("[DQN] Entraînement (100 000 steps)...")
    model.learn(total_timesteps=100_000)
    os.makedirs('models', exist_ok=True)
    model.save("models/dqn_slicing")
    print("[DQN] ✅ Modèle sauvegardé → models/dqn_slicing.zip")
    return model

if __name__ == "__main__":
    train_dqn()
