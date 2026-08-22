# Hybrid (Linear CTR + GRU Residual) Predictor — Notes

## What this is

A third predictor option, `src/hybrid_predictor.py`, alongside the existing
`"gru"` (raw-state GRU) and `"linear"` (constant-turn-rate) modes in your
Phase 4 ablation. Instead of asking the network to learn `(R, v, azimuth)`
from scratch, it learns the **residual** on top of the linear CTR baseline:

    final_prediction = linear_CTR(history) + GRU_residual(history, horizon)

## Why this might help (and why it might not)

Your own Phase 4 headline table already shows the linear CTR baseline
essentially tying lag-1 (AF −0.04 dB vs. −0.03 dB) while the raw-state GRU
loses 3.4 dB. That's consistent with: the GRU is spending its limited
2-trajectory training budget re-deriving constant-turn-rate extrapolation
that a two-line formula gets for free, rather than learning something the
formula is missing. The residual formulation removes that burden — the
network only has to learn where the CTR model is wrong, which is a smaller
and more stationary target.

**Important, honest caveat:** I tested this on a synthetic trajectory with a
deliberate nonlinear (accelerating) component, not your real DeepSense
data. Result: the hybrid **matched** the linear-only baseline closely
(range RMSE 0.075 m vs. 0.074 m linear-only; azimuth RMSE 2.55° vs. 1.13°
linear-only in that short run) and clearly avoided the raw-GRU collapse
(30.7 m range RMSE). It did **not** clearly beat the linear baseline in
this quick test. That's the expected, honest outcome when a synthetic
signal doesn't contain a strong nonlinear residual, or when the network is
under-trained (15 epochs, small batch, for a quick smoke test). Whether it
beats linear CTR on **your real Scenario 39** depends on whether there is a
genuine, learnable nonlinear pattern in the DeepSense turns that a
constant-turn-rate model misses — I can't know that without you running it.

So: this is a legitimate, well-motivated thing to try, not a guaranteed
win. Treat it as one more row in your ablation table, not a promised fix.

## How to wire it in

In `scripts/train_gps_predictor.py`, alongside the existing
`train_multitask_gru` calls, add an equivalent hybrid training call:

```python
from src.hybrid_predictor import train_hybrid_residual_gru, evaluate_hybrid_predictions

model_hybrid, meta_hybrid = train_hybrid_residual_gru(
    x_train, y_train,
    horizons_s=h_train,
    val_features=x39, val_targets=y39, val_horizons_s=h39,
    epochs=25, batch_size=256, seed=cfg.rng_seed,
    horizon_ref_s=1.0 / rate,
)
metrics_hybrid = evaluate_hybrid_predictions(model_hybrid, x39, y39, meta_hybrid, horizons_s=h39)
print("Hybrid held-out Scenario 39:", json.dumps(metrics_hybrid, indent=2))
save_checkpoint(ROOT / "models" / "gps_gru_hybrid.pth", model_hybrid, meta_hybrid)
```

In `scripts/run_phase4_campaign.py`, wherever it currently branches on
`"gru"` vs `"linear"` to build the online predictor, add a third branch:

```python
from src.hybrid_predictor import HybridKinematicPredictor

elif predictor_kind == "hybrid":
    predictor = HybridKinematicPredictor.from_path(
        carrier_hz, ROOT / "models" / "gps_gru_hybrid.pth", history_len=window,
    )
```

Then rerun the campaign with `predictor_kind="hybrid"` added to whatever
loop currently iterates over `["gru", "linear"]`, and add the resulting
C1–C5 rows to Table `tab:phase4` alongside the existing GRU and linear
rows.

## What to report either way

- **If hybrid beats or ties lag-1 on Scenario 39** — that's your positive
  result, and it's a defensible one: "a residual correction on top of a
  strong kinematic baseline recovers the array gain that a from-scratch
  GRU loses." That's citable and specific.
- **If hybrid still trails lag-1 but beats the raw GRU** — still useful:
  narrows the explanation further (confirms it's a data-scarcity/inductive-
  bias problem, not just the angle encoding).
- **If hybrid doesn't help at all** — also report it. At that point you've
  ruled out angle encoding *and* the data-scarcity/inductive-bias
  explanation, which is a stronger, more specific negative result than
  what you have now.

None of these outcomes should be forced into a "we beat lag-1" headline
unless the number actually says so.
