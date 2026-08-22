# Full campaign summary

- Generated (UTC): `2026-08-22T19:57:10.644966+00:00`
- `OTFS_MC_TRIALS`: `300`

## Steps

| Step | OK | Return code | Elapsed (s) |
|---|---|---:|---:|
| `verify_unified_precomp` | yes | 0 | 1.5 |
| `verify_horizon_linear` | yes | 0 | 4.9 |
| `build_gps_windows` | yes | 0 | 2.8 |
| `train_gps_predictor` | yes | 0 | 764.9 |
| `main_py` | yes | 0 | 1573.3 |
| `plot_azimuth_rates` | yes | 0 | 2.9 |
| `run_phase4_campaign` | yes | 0 | 269.7 |
| `run_synthetic_severity` | yes | 0 | 159.6 |
| `run_si_fec_sweep` | yes | 0 | 987.6 |
| `train_radar_bias` | yes | 0 | 333.9 |

## Models

- `gps_gru.json`
- `gps_gru.pth`
- `gps_gru_36to38.json`
- `gps_gru_36to38.pth`
- `gps_gru_38to39.json`
- `gps_gru_38to39.pth`
- `gps_gru_h1.json`
- `gps_gru_h1.pth`
- `gps_gru_hybrid.json`
- `gps_gru_hybrid.pth`
- `radar_bias_ridge.pkl`
- `radar_bias_split.pkl`

## Figures (PNG)

- `fig10_predictive_dfrc_architecture.png`
- `fig11_gps_trajectory_heatmap.png`
- `fig12_predictive_ber_vs_snr.png`
- `fig13_radar_rmse_vs_relative_velocity.png`
- `fig14_prediction_accuracy.png`
- `fig15_imm_radar_rmse_vs_relative_velocity.png`
- `fig16_imm_gating_weight.png`
- `fig17_predictive_beam_gain.png`
- `fig18_unified_ber_gain.png`
- `fig19_ablation_table.png`
- `fig19_ablation_table_s38_sanity.png`
- `fig1_delay_doppler_heatmap.png`
- `fig20_azimuth_prediction_error.png`
- `fig21_azimuth_rate_by_scenario.png`
- `fig22_ber_af_vs_turn_rate.png`
- `fig23_si_sensitivity.png`
- `fig24_coded_ber.png`
- `fig25_bias_calibration.png`
- `fig2_ber_vs_snr.png`
- `fig3_radar_rmse_vs_snr.png`
- `fig4_empirical_tracking_scenario36.png`
- `fig5_empirical_tracking_scenario38.png`
- `fig6_blockage_off_vs_on.png`
- `fig7_adaptive_ridge.png`
- `fig8_snr_timeseries_scenario36.png`
- `fig9_snr_timeseries_scenario38.png`

## Phase 4 headline (Scenario 39)

### gru

| Mode | BER mean±std | AF mean±std (dB) | Az RMSE mean |
|---|---|---|---|
| reactive_nobeam | 8.122e-02±2.866e-03 | -2.03±0.00 | 1.64 |
| reactive_beam_power | 3.607e-02±1.372e-03 | -0.03±0.00 | 1.64 |
| pred_doppler | 2.934e-02±1.657e-03 | -0.03±0.00 | 1.64 |
| pred_beam_power | 1.135e-01±1.114e-03 | -3.44±0.00 | 1.64 |
| unified | 1.079e-01±1.798e-03 | -3.44±0.00 | 1.64 |

### linear

| Mode | BER mean±std | AF mean±std (dB) | Az RMSE mean |
|---|---|---|---|
| reactive_nobeam | 8.122e-02±2.866e-03 | -2.03±0.00 | 1.64 |
| reactive_beam_power | 3.607e-02±1.372e-03 | -0.03±0.00 | 1.64 |
| pred_doppler | 4.245e-02±3.164e-03 | -0.28±0.00 | 0.18 |
| pred_beam_power | 3.939e-02±2.571e-03 | -0.04±0.00 | 0.18 |
| unified | 4.038e-02±2.741e-03 | -0.04±0.00 | 0.18 |

### hybrid

| Mode | BER mean±std | AF mean±std (dB) | Az RMSE mean |
|---|---|---|---|
| reactive_nobeam | 8.122e-02±2.866e-03 | -2.03±0.00 | 1.64 |
| reactive_beam_power | 3.607e-02±1.372e-03 | -0.03±0.00 | 1.64 |
| pred_doppler | 3.042e-02±1.751e-03 | -0.03±0.00 | 0.13 |
| pred_beam_power | 3.612e-02±1.373e-03 | -0.02±0.00 | 0.13 |
| unified | 3.053e-02±1.784e-03 | -0.02±0.00 | 0.13 |


## Phase 4 ablation: single-horizon H=1 on S39

| Mode | BER | AF (dB) | Az RMSE (deg) |
|---|---|---|---|
| reactive_beam_power | 3.708e-02 | -0.03 | 1.69 |
| pred_beam_power | 1.167e-01 | -4.56 | 1.69 |


## Phase 4 ablation: urban 38→39 on S39

| Mode | BER | AF (dB) | Az RMSE (deg) |
|---|---|---|---|
| reactive_beam_power | 3.708e-02 | -0.03 | 0.54 |
| pred_beam_power | 4.339e-02 | -0.33 | 0.54 |


## Phase 4 ablation: hybrid CTR+GRU on S39

| Mode | BER | AF (dB) | Az RMSE (deg) |
|---|---|---|---|
| reactive_beam_power | 3.708e-02 | -0.03 | 0.13 |
| pred_beam_power | 3.713e-02 | -0.02 | 0.13 |


## GRU offline metrics

```json
{
  "train36_test38": {
    "range_rmse_m": 4.455281565326789,
    "velocity_rmse_mps": 1.9903980321766785,
    "azimuth_rmse_deg": 8.69898720946457,
    "n": 86040.0
  },
  "train36plus38_test39": {
    "range_rmse_m": 1.2204085444220651,
    "velocity_rmse_mps": 2.1378626882448915,
    "azimuth_rmse_deg": 4.234522616012627,
    "n": 50673.0
  },
  "train36plus38_test38": {
    "range_rmse_m": 1.665455926164634,
    "velocity_rmse_mps": 1.7892373269000936,
    "azimuth_rmse_deg": 4.949504807560984,
    "n": 86040.0
  },
  "train36plus38_test39_h1": {
    "range_rmse_m": 4.248207459276598,
    "velocity_rmse_mps": 2.091567488026835,
    "azimuth_rmse_deg": 23.337642813243725,
    "n": 16893.0
  },
  "train38_test39": {
    "range_rmse_m": 2.552757559605118,
    "velocity_rmse_mps": 2.5118883827817324,
    "azimuth_rmse_deg": 12.66779021056923,
    "n": 50673.0
  },
  "train36plus38_test39_hybrid": {
    "hybrid_range_rmse_m": 1.1321186794178175,
    "hybrid_velocity_rmse_mps": 2.246354248421476,
    "hybrid_azimuth_rmse_deg": 3.6801453277372973,
    "linear_only_range_rmse_m": 1.3220828723353708,
    "linear_only_velocity_rmse_mps": 3.8630907444539346,
    "linear_only_azimuth_rmse_deg": 3.675287231179472,
    "n": 50673.0
  }
}
```
