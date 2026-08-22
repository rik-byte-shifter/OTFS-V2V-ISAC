import sys
sys.path.insert(0, ".")
import numpy as np
from src.gps_predictor import GPSVelocityPredictor
from src.regime_predictor import IMMVelocityPredictor, uncertainty_gated_doppler

# Synthetic trajectory: cruise at 30 m/s, then hard brake to 15 m/s, then cruise again
dt = 0.1
t = np.arange(0, 20, dt)
v_true = np.piecewise(
    t,
    [t < 8, (t >= 8) & (t < 11), t >= 11],
    [30.0, lambda tt: 30.0 - 5.0 * (tt - 8.0), 15.0],
)
r_true = 80.0 - np.cumsum(v_true) * dt

carrier = 28e9

cv = GPSVelocityPredictor(carrier_hz=carrier)
imm = IMMVelocityPredictor(carrier_hz=carrier)

cv_err, imm_err = [], []
for i in range(len(t)):
    horizon = 0.05
    if i > 3:
        p_cv = cv.predict_horizon(horizon)
        p_imm = imm.predict_horizon(horizon)
        # true velocity ~horizon later (nearest sample)
        idx_future = min(i + int(horizon/dt), len(t)-1)
        cv_err.append(p_cv.predicted_velocity_mps - v_true[idx_future])
        imm_err.append(p_imm.predicted_velocity_mps - v_true[idx_future])
    cv.ingest(t[i], r_true[i], v_true[i])
    imm.ingest(t[i], r_true[i], v_true[i])

cv_err = np.array(cv_err); imm_err = np.array(imm_err)
print(f"CV  predictor: RMSE={np.sqrt(np.mean(cv_err**2)):.3f} m/s, max|err|={np.max(np.abs(cv_err)):.3f}")
print(f"IMM predictor: RMSE={np.sqrt(np.mean(imm_err**2)):.3f} m/s, max|err|={np.max(np.abs(imm_err)):.3f}")

# Check mode probability rises for CA model during the braking event
imm2 = IMMVelocityPredictor(carrier_hz=carrier)
modes = []
for i in range(len(t)):
    imm2.ingest(t[i], r_true[i], v_true[i])
    modes.append(imm2.mu[1])  # P(CA)
modes = np.array(modes)
print(f"\nMean P(CA) during cruise (t<7s):   {modes[t<7].mean():.3f}")
print(f"Mean P(CA) during braking (8-11s): {modes[(t>=8)&(t<11)].mean():.3f}")
print(f"Mean P(CA) after re-cruise (>13s): {modes[t>13].mean():.3f}")

# Uncertainty gating sanity check
p_imm = imm.predict_horizon(0.05)
blended, w = uncertainty_gated_doppler(p_imm, doppler_resolution_hz=839.0)
print(f"\nFinal predicted v_std={p_imm.predicted_velocity_std_mps:.3f} m/s, blend weight={w:.3f}")
