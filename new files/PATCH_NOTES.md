# Sin/Cos Azimuth Encoding Fix — Patch Notes

## What changed and why

The GRU forecaster previously treated azimuth as a raw radian scalar:
one input feature, one linear output head, a wrapped-Huber loss. Angles
wrap at ±π, and a linear layer cannot represent that discontinuity — this
is a well-documented failure mode for periodic/circular regression and is
the most likely root cause of the Phase 4 result (GRU beam steering losing
13.6 dB of array gain relative to a trivial lag-1 baseline).

**The fix:** azimuth is now represented as a point on the unit circle,
`(sin(az), cos(az))`, in both the input features and the two output heads.
The wrapped angle itself is only reconstructed via `atan2` at the point of
use (prediction / evaluation) — never inside the network or the loss.

## Files changed

- `src/data_generator.py` — window builder now emits 5-wide features
  `[R, v, sin(az), cos(az), Δv]` and 4-wide targets `[R, v, sin(az), cos(az)]`
  instead of 4-wide features / 3-wide targets with a raw angle column.
- `src/ml_predictor.py` — `MultiTaskGPSPredictor` now has two linear heads
  (`head_az_sin`, `head_az_cos`) instead of one (`head_az`); the loss is
  plain MSE on the sin/cos pair plus a small unit-norm penalty (keeps
  `sin_hat^2 + cos_hat^2 ≈ 1` so the `atan2` reconstruction stays
  well-conditioned) instead of wrapped-Huber on a raw angle;
  `evaluate_predictions` and `MLKinematicPredictor.predict_horizon`
  reconstruct the angle via `atan2` before computing azimuth RMSE / before
  returning `PredictionResult`.

## Files that do NOT need to change

`scripts/train_gps_predictor.py`, `main.py`, `src/predictive_simulation.py`,
`src/channel.py`, and everything in Phase 1–4 are unaffected. They only
ever call `.predict_horizon(horizon_s)` and consume the same
`PredictionResult` dataclass as before — the sin/cos encoding is fully
internal to the window builder and the model. I checked this by grepping
every call site of `FEATURE_DIM`, `TARGET_DIM`, and `predict_horizon`
across the repo before writing the patch.

## What you need to do to use this

1. Copy `data_generator.py` and `ml_predictor.py` over the existing files
   in `src/`.
2. **Delete any cached window files** — `data/ml/s36_train.npz`,
   `s38_train.npz`, `s39_train.npz` — since they were built with the old
   4-wide feature format. (I added a width-mismatch guard in
   `load_windows_npz` that will raise a clear `ValueError` instead of
   silently misfeeding stale data if you forget this step.)
3. **Delete or ignore existing `.pth` checkpoints** — `models/gps_gru.pth`,
   `gps_gru_36to38.pth`, `gps_gru_h1.pth`, `gps_gru_38to39.pth`. These were
   trained with the old raw-angle architecture and their weights are
   shape-incompatible with the new two-head model. I added a guard in
   `load_checkpoint` that will raise a clear error (checkpoint missing the
   `azimuth_encoding: "sincos"` meta tag) rather than crash confusingly on
   a `state_dict` shape mismatch.
4. Retrain: `python -m scripts.train_gps_predictor` — no changes needed to
   this script, it will rebuild the windows from the trajectory HDF5 files
   automatically once the stale `.npz` files are gone, and will save new
   checkpoints under the new encoding.
5. Rerun Phase 4: `python main.py` (or
   `python -m scripts.run_phase4_campaign`) and compare the new
   `tab:phase4` numbers (BER, range RMSE, azimuth RMSE, mean AF for
   C3/C4/C5 with the GRU predictor) against the old ones.

## What to expect / how to report it either way

- **If the GRU recovers** (AF gap narrows, azimuth RMSE drops well below
  the previous 8.45°/38.3° offline/online numbers) — you now have a
  positive result: report the new numbers, note the fix in the paper's
  method section, and the "GRU doesn't beat lag-1" claim goes away or
  softens.
- **If the GRU still underperforms lag-1 after this fix** — that is now a
  defensible negative result, because the most likely non-physical
  confound (angle-encoding pathology) has been ruled out. Report it as:
  "even with a unit-circle azimuth encoding, a windowed GRU trained on GPS
  history from two trajectories does not out-predict a lag-1 kinematic
  baseline on these DeepSense scenarios" — that is a real, citable
  finding, not an implementation artifact.

Either outcome is fine for the paper. What matters is that you now know
which one you're reporting.

## Verified before delivery

I ran an end-to-end smoke test (synthetic GPS-like trajectory: closing
range, slowly turning azimuth) through the full patched pipeline —
`windows_from_arrays` → `train_multitask_gru` → `save_checkpoint` →
`load_checkpoint` → `MLKinematicPredictor.ingest`/`predict_horizon` — and
confirmed: correct feature/target shapes `(N, 30, 5)` / `(N, 4)`, training
runs without shape errors, checkpoint round-trips correctly, and the
stale-checkpoint guard correctly rejects an old-format checkpoint. I did
not have your actual DeepSense `.h5` trajectory files or existing
checkpoints in this environment, so I could not run it against your real
Scenario 36/38/39 data — please run the actual retrain (step 4 above) and
check the printed per-epoch loss curves look sane before trusting the
Phase 4 rerun.
