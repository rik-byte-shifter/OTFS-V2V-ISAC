import sys
sys.path.insert(0, ".")
import numpy as np
from src.config import SimConfig
from src.channel import HighMobilityChannel
from src.otfs_modem import OTFSModulator, OTFSDemodulator
from src.isac_estimator import estimate_radar_parameters

cfg = SimConfig(n_monte_carlo=1)
mod = OTFSModulator(cfg)
dem = OTFSDemodulator(cfg)
ch = HighMobilityChannel(cfg)
rng = np.random.default_rng(1)
true_v = cfg.target_velocity_mps
true_r = cfg.target_range_m
pred_fd_hat = cfg.one_way_doppler_hz
n_trials = 60

def run_trial(mode, snr_db=20.0, forecast_err_hz=0.0):
    fd_hat = pred_fd_hat + forecast_err_hz
    range_errs, vel_errs = [], []
    for t in range(n_trials):
        tx = mod.modulate(rng)
        if mode == "baseline":
            r_comm, r_radar, noise_var, realiz = ch.apply(tx.time_signal, snr_db, rng)
            offset = 0.0
        elif mode == "shared_corrected":
            r_comm, r_radar, noise_var, realiz = ch.apply_with_precomp(
                tx.time_signal, snr_db, rng, predicted_comm_doppler_hz=fd_hat)
            offset = fd_hat
        elif mode == "split_corrected":
            r_comm, r_radar, noise_var, realiz = ch.apply_with_split_precomp(
                tx.time_signal, snr_db, rng, predicted_comm_doppler_hz=fd_hat)
            offset = 2.0 * fd_hat
        y_radar, _ = dem.demodulate_pair(r_radar)
        radar = estimate_radar_parameters(y_radar, tx.pilot_loc, config=cfg,
                                           pilot_value=tx.pilot_value, doppler_offset_hz=offset)
        range_errs.append(radar.range_m - true_r)
        vel_errs.append(radar.velocity_mps - true_v)
    range_errs = np.array(range_errs); vel_errs = np.array(vel_errs)
    print(f"  {mode:20s} err={forecast_err_hz:+7.1f}Hz  range RMSE={np.sqrt(np.mean(range_errs**2)):7.3f} m   "
          f"vel RMSE={np.sqrt(np.mean(vel_errs**2)):7.3f} m/s   vel bias={np.mean(vel_errs):+7.3f} m/s")

print("Perfect GPS forecast (f_hat = true one-way Doppler):")
run_trial("baseline")
run_trial("shared_corrected")
run_trial("split_corrected")

print("\nRealistic forecast error (+70 Hz, per report's measured ~0.75 m/s RMSE @ 28GHz):")
run_trial("baseline")
run_trial("shared_corrected", forecast_err_hz=70.0)
run_trial("split_corrected", forecast_err_hz=70.0)
