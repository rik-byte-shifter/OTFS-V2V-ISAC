# GPS-Enabled Predictive Spatial-Temporal Control for mmWave V2V ISAC

Physical-layer simulator for millimetre-wave vehicle-to-vehicle dual-functional radar-communication (DFRC / ISAC) using OTFS, with a GPS multi-task GRU that forecasts $(R, v, \theta)$ and proactively sets **beam**, **power**, and **Doppler**.

## What this repository does

- **Phase 1.** Monte Carlo OTFS-ISAC PHY: 3GPP TDL-D fading, UMi / radar-equation link budget, DD-domain radar estimation, linear MMSE and iterative IC, OFDM baseline, blockage ablation, adaptive ridge.
- **Phase 2.** DeepSense 6G GPS replay (Scenarios 36 and 38) through the same PHY, plus a constant-velocity Kalman tracker.
- **Phase 3.** GPS-predictive Doppler pre-compensation (CV Kalman and IMM). Accurate forecasts, small PHY gain — OTFS already handles Doppler.
- **Phase 4.** Unified proactive control: horizon-conditioned GRU with unit-circle `(sin θ, cos θ)` azimuth encoding, linear CTR baseline, and a **hybrid** residual CTR+GRU (`models/gps_gru_hybrid.pth`), 32-element ULA, lag-1-honest power, five-way ablation (C1–C5). Channel geometry always uses **true** kinematics; forecasts only actuate the transmitter. Headline split: train **36+38**, test **unseen 39**. Companion ablations: single-horizon `gps_gru_h1.pth` and urban-only `gps_gru_38to39.pth`.

## Main modules

- `src/otfs_modem.py` — OTFS modulation, demodulation, pilot/guard placement.
- `src/channel.py` — two-receiver V2V channel, `apply_with_unified_precomp`.
- `src/isac_estimator.py` — radar estimation and communication equalization.
- `src/simulation.py` — Monte Carlo engine and per-frame PHY trials.
- `src/dataset_loader.py` — DeepSense `.mat` kinematics extraction.
- `src/gps_aggregator.py` — raw GPS `.txt` aggregation (auto-unzips 37/39).
- `src/gps_predictor.py` — Kalman + `LinearExtrapolationPredictor` and Doppler ramps.
- `src/data_generator.py` — multi-horizon causal sliding windows with sin/cos azimuth features.
- `src/ml_predictor.py` — horizon-conditioned multi-task GRU (sin/cos azimuth heads).
- `src/hybrid_predictor.py` — residual hybrid: linear CTR baseline + learned GRU correction.
- `src/synthetic_trajectory.py` — controlled turn/brake tracks (secondary figures only).
- `src/predictive_simulation.py` — Phase 3/4 replay, bootstrap CIs, `CONTROL_MODES`.
- `src/regime_predictor.py` — IMM (CV+CA) predictor with uncertainty gating.
- `src/array_factor.py` — ULA array factor from GPS azimuth.
- `docs/OTFS_V2V_ISAC_Technical_Report.tex` — technical report.

## Data

Raw DeepSense GPS logs are expected under:

- `scenario 36/part 1/scenario36_gps.zip/scenario36/`
- `scenario 37/scenario37_gps.zip` (auto-extracted to `data/extracted/scenario37/`)
- `scenario 38/scenario38_gps.zip/scenario38/`
- `scenario 39/scenario39_gps.zip` (auto-extracted to `data/extracted/scenario39/`)

Aggregated trajectories: `data/scenario3X_trajectory.h5`.
Window dumps: `data/ml/s3X_train.npz`.

## Installation

```bash
pip install -r requirements.txt
```

GPS model:

```bash
python -m scripts.build_gps_windows
python -m scripts.train_gps_predictor
```

This writes `models/gps_gru.pth` (train 36+38, val 39) and `models/gps_gru_36to38.pth` (sanity).

## Running the simulator

```bash
python main.py
```

Development sweep:

```bash
set OTFS_MC_TRIALS=40
python main.py
```

Campaign scripts (do not inflate default `main.py`):

```bash
python -m scripts.plot_azimuth_rates
python -m scripts.run_phase4_campaign
python -m scripts.run_synthetic_severity
python -m scripts.run_si_fec_sweep
python -m scripts.train_radar_bias
```

Causal PHY checks:

```bash
python verification/verify_unified_precomp.py
python verification/verify_horizon_linear.py
```

Outputs go to `results/figures/` (PNG + PDF, 300 dpi) and `results/*.npz` / `*.json`.

## Figures

| Stem | Content |
|------|---------|
| `fig1`–`fig9` | Phase 1–2 PHY, tracking, SNR time series |
| `fig10`–`fig16` | Phase 3 Doppler-only predictive DFRC and IMM |
| `fig17_predictive_beam_gain` | Lag-1 vs GRU vs genie array factor |
| `fig18_unified_ber_gain` | C1–C5 BER vs SNR |
| `fig19_ablation_table` | BER, range RMSE, azimuth RMSE, mean AF |
| `fig20_azimuth_prediction_error` | GRU / linear vs lag-1 azimuth error |
| `fig21_azimuth_rate_by_scenario` | \|dθ/dt\| for S36–S39 |
| `fig22_ber_af_vs_turn_rate` | Synthetic turning-severity complement |
| `fig23_si_sensitivity` | SI cancellation sweep |
| `fig24_coded_ber` | Hamming FEC companion |
| `fig25_bias_calibration` | Corrected vs uncorrected vs CRLB |

## Physics rules (Phase 4)

1. Realize the channel with true $(R, v, \theta)$.
2. Forecasts only set steer, $P_{tx}(\hat R)$, and Doppler ramps.
3. Reactive power uses lag-1 range, not the current true range.
4. Headline data = DeepSense 36+38 → 39; synthetic turn/brake is a secondary characterization figure only. Synthetic range kinematics intentionally under-drive radial motion (`×0.05`); claim AF/BER vs turn rate, not synthetic range RMSE.
5. Default prediction horizon is **100 ms** (one GPS sample at 10 Hz); the GRU is conditioned on `horizon_s`. Companion ablations: single-horizon `models/gps_gru_h1.pth` and urban-only `models/gps_gru_38to39.pth`.

## Technical report

From `docs/`:

```bash
pdflatex OTFS_V2V_ISAC_Technical_Report.tex
pdflatex OTFS_V2V_ISAC_Technical_Report.tex
```
