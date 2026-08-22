import sys
sys.path.insert(0, ".")
import numpy as np
import pandas as pd
from src.config import SimConfig
from src.predictive_simulation import run_predictive_replay, run_predictive_replay_regime_aware

# Synthetic trajectory mimicking a DeepSense-style scenario: cruise -> brake -> cruise
n = 80
dt = 0.1
t = np.arange(n) * dt
v = np.piecewise(
    t,
    [t < 3, (t >= 3) & (t < 5), t >= 5],
    [30.0, lambda tt: 30.0 - 8.0 * (tt - 3.0), 14.0],
)
r = 250.0 - np.cumsum(v) * dt
traj = pd.DataFrame({"timestamp_s": t, "distance_m": r, "v_rel_mps": v})

cfg = SimConfig(n_monte_carlo=1)

print("Running classical (CV Kalman) predictive replay, split precomp...")
res_cv = run_predictive_replay(cfg, traj, snr_db=20.0, max_frames=n, precomp_mode="split")
print(f"  baseline range RMSE={res_cv.baseline_range_rmse_m:.3f} m   proposed={res_cv.proposed_range_rmse_m:.3f} m")
print(f"  baseline vel   RMSE={res_cv.baseline_velocity_rmse_mps:.3f} m/s proposed={res_cv.proposed_velocity_rmse_mps:.3f} m/s")
print(f"  prediction RMSE={res_cv.prediction_rmse_mps:.3f} m/s")

print("\nRunning regime-aware IMM predictive replay, split precomp...")
res_imm = run_predictive_replay_regime_aware(cfg, traj, snr_db=20.0, max_frames=n, precomp_mode="split")
print(f"  baseline range RMSE={res_imm.baseline_range_rmse_m:.3f} m   proposed={res_imm.proposed_range_rmse_m:.3f} m")
print(f"  baseline vel   RMSE={res_imm.baseline_velocity_rmse_mps:.3f} m/s proposed={res_imm.proposed_velocity_rmse_mps:.3f} m/s")
print(f"  prediction RMSE={res_imm.prediction_rmse_mps:.3f} m/s")
print(f"  mean blend weight={res_imm.blend_weight.mean():.3f}")
