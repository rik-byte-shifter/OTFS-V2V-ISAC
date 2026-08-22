This file is a merged representation of a subset of the codebase, containing specifically included files, combined into a single document by Repomix.
The content has been processed where empty lines have been removed.

# File Summary

## Purpose
This file contains a packed representation of a subset of the repository's contents that is considered the most important context.
It is designed to be easily consumable by AI systems for analysis, code review,
or other automated processes.

## File Format
The content is organized as follows:
1. This summary section
2. Repository information
3. Directory structure
4. Repository files (if enabled)
5. Multiple file entries, each consisting of:
  a. A header with the file path (## File: path/to/file)
  b. The full contents of the file in a code block

## Usage Guidelines
- This file should be treated as read-only. Any changes should be made to the
  original repository files, not this packed version.
- When processing this file, use the file path to distinguish
  between different files in the repository.
- Be aware that this file may contain sensitive information. Handle it with
  the same level of security as you would the original repository.
- Pay special attention to the Repository Description. These contain important context and guidelines specific to this project.

## Notes
- Some files may have been excluded based on .gitignore rules and Repomix's configuration
- Binary files are not included in this packed representation. Please refer to the Repository Structure section for a complete list of file paths, including binary files
- Only files matching these patterns are included: main.py, README.md, requirements.txt, .gitignore, src/**/*.py, scripts/**/*.py, verification/**/*.py, docs/*.tex, results/full_campaign_summary.md, results/full_campaign_summary.json, results/phase4_campaign.json, models/gps_gru.json, models/gps_gru_36to38.json, models/gps_gru_h1.json, models/gps_gru_38to39.json, models/gps_gru_hybrid.json
- Files matching patterns in .gitignore are excluded
- Files matching default ignore patterns are excluded
- Empty lines have been removed from all files
- Long base64 data strings (e.g., data:image/png;base64,...) have been truncated to reduce token count
- Files are sorted by Git change count (files with more changes are at the bottom)

# User Provided Header
Compact source pack of OTFS-V2V-ISAC (Python PHY + sin/cos-azimuth GRU + linear CTR + hybrid residual CTR+GRU + LaTeX report, 22 Aug 2026). Phase 4 C1--C5 (train 36+38 / test 39): hybrid recovers AF vs lag-1; single-horizon / urban 38->39 / hybrid ablations; synthetic severity; SI/FEC/bias companions; figs 1--25. Excludes .venv, raw GPS dumps, MAT/H5/ZIP/PNG/PDF/NPZ. Trajectories: data/*.h5 (not packed). DeepSense GPS: scenarios 36--39 (not packed).

# Directory Structure
````
docs/
  OTFS_V2V_ISAC_Technical_Report.tex
models/
  gps_gru_36to38.json
  gps_gru_38to39.json
  gps_gru_h1.json
  gps_gru_hybrid.json
  gps_gru.json
results/
  full_campaign_summary.json
  full_campaign_summary.md
  phase4_campaign.json
scripts/
  __init__.py
  build_gps_windows.py
  plot_azimuth_rates.py
  run_full_campaign.py
  run_phase4_campaign.py
  run_si_fec_sweep.py
  run_synthetic_severity.py
  train_adaptive_ridge.py
  train_gps_predictor.py
  train_radar_bias.py
src/
  __init__.py
  adaptive.py
  array_factor.py
  bias_calibration.py
  channel.py
  config.py
  data_generator.py
  dataset_loader.py
  fec.py
  gps_aggregator.py
  gps_predictor.py
  hybrid_predictor.py
  isac_estimator.py
  ml_predictor.py
  ofdm_baseline.py
  otfs_modem.py
  predictive_simulation.py
  regime_predictor.py
  simulation.py
  synthetic_trajectory.py
  tracker.py
verification/
  verify_fix2.py
  verify_horizon_linear.py
  verify_imm.py
  verify_replay.py
  verify_review_fixes.py
  verify_unified_precomp.py
.gitignore
main.py
README.md
requirements.txt
````

# Files

## File: docs/OTFS_V2V_ISAC_Technical_Report.tex
````latex
%==============================================================================
%  GPS-Enabled Predictive Spatial-Temporal Control -- Technical Report
%
%  Compile from this folder (two passes):
%      pdflatex -interaction=nonstopmode OTFS_V2V_ISAC_Technical_Report.tex
%      pdflatex -jobname=OTFS_V2V_ISAC_Technical_Report_rebuild ^
%               -interaction=nonstopmode OTFS_V2V_ISAC_Technical_Report.tex
%
%  Figures: ../results/figures/  (PNG, 300 dpi, full campaign 22 Aug 2026)
%==============================================================================
\documentclass[11pt,a4paper]{article}

\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\usepackage[margin=1.0in]{geometry}
\usepackage{amsmath,amssymb,amsfonts,bm}
\usepackage{booktabs}
\usepackage{graphicx}
\usepackage{xcolor}
\usepackage{hyperref}
\usepackage{caption}
\usepackage{subcaption}
\usepackage{siunitx}
\DeclareSIUnit{\dBi}{dBi}
\DeclareSIUnit{\dBm}{dBm}
\usepackage{listings}
\usepackage{setspace}
\usepackage{enumitem}
\usepackage{tabularx}
\usepackage{array}
\usepackage{float}
\usepackage{microtype}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,positioning,fit,calc,shapes.geometric}

\hypersetup{
  colorlinks=true,
  linkcolor=black,
  citecolor=black,
  urlcolor=blue,
  pdftitle={GPS-Enabled Predictive Spatial-Temporal Control for mmWave V2V Dual-Functional Radar-Communication},
  pdfauthor={OTFS-V2V-ISAC Project}
}

\graphicspath{{../results/figures/}}

\definecolor{codebg}{RGB}{248,248,246}
\definecolor{codekw}{RGB}{31,78,121}
\definecolor{codestr}{RGB}{155,45,48}
\lstset{
  basicstyle=\ttfamily\small,
  backgroundcolor=\color{codebg},
  keywordstyle=\color{codekw}\bfseries,
  stringstyle=\color{codestr},
  commentstyle=\color{gray},
  breaklines=true,
  frame=single,
  rulecolor=\color{black!20},
  xleftmargin=1.2em,
  xrightmargin=0.6em,
  language=Python,
  showstringspaces=false,
  columns=fullflexible,
  keepspaces=true
}

\newcommand{\dd}{\mathrm{d}}
\newcommand{\E}{\mathbb{E}}
\newcommand{\Rhat}{\hat{R}}
\newcommand{\vhat}{\hat{v}}
\newcommand{\fD}{f_{\mathrm{D}}}
\newcommand{\fDhat}{\hat{f}_{\mathrm{D}}}

\title{\textbf{GPS-Enabled Predictive Spatial-Temporal Control\\
for mmWave Vehicle-to-Vehicle Dual-Functional Radar-Communication}\\[0.6em]
\large Technical Report of the OTFS--V2V--ISAC Simulator}
\author{OTFS--V2V--ISAC Project}
\date{22 August 2026}

\begin{document}
\maketitle
\begin{abstract}
mmWave V2V links need a narrow beam.  A conventional DFRC radio
estimates kinematics from the last frame and retunes the next one---a
reactive loop of order one GPS sample (\SI{100}{\milli\second} at
\SI{10}{\hertz}).  This report documents a physically consistent
OTFS-ISAC PHY and a GPS-enhanced \emph{proactive} controller that
forecasts $(R,v,\theta)$ over an explicit horizon and actuates three
transmitter levers \emph{without rewriting the fade}: ULA steering,
$P_{\mathrm{tx}}$ from UMi path loss at $\hat R$, and split-ramp
Doppler pre-compensation.  Channel delays, true Doppler and path loss
always use the current GPS truth.  Honest reactive power uses lag-1
range, not a genie $R[i]$.

A full campaign on 22~August~2026
(\texttt{scripts/run\_full\_campaign.py}, seed~2026, 300 Monte Carlo
trials) produced Figures~1--25.  Phase~1: uncoded OTFS 16-QAM BER
$0.0551$ at \SI{30}{\decibel} versus OFDM $0.253$; range RMSE
\SI{2.68}{\metre}.  Phase~2--3: DeepSense 36/38 replay; CV Kalman
velocity RMSE $\approx\SI{0.75}{\metre\per\second}$ (IMM $0.43$/$0.52$).
Phase~4 uses a \emph{horizon-conditioned} GRU with unit-circle
azimuth encoding $(\sin\theta,\cos\theta)$ (train 36+38, test unseen
39), a linear constant-turn-rate baseline, and a \emph{hybrid}
residual CTR+GRU (\texttt{models/gps\_gru\_hybrid.pth}), $N{=}32$ ULA.
On Scenario~39 (3 seeds), lag-1 beam (C2) stays near AF $0$\,dB
(BER $3.61{\times}10^{-2}$); the from-scratch GRU pointer (C4) still
trails (BER $0.113$, AF $-3.44$\,dB); linear CTR matches lag-1
(BER $3.94{\times}10^{-2}$, AF $-0.04$\,dB); the hybrid recovers array
gain (C4 BER $3.61{\times}10^{-2}$, AF $-0.02$\,dB, online az RMSE
\SI{0.13}{\degree}) and C5 unified hybrid BER $3.05{\times}10^{-2}$
undercuts C2.  A synthetic turning-severity sweep remains a controlled
characterization.  Companion SI, Hamming FEC, and radar-bias figures
are included.
\end{abstract}

\tableofcontents
\newpage

%==============================================================================
\section{What This Research Project Is About}
\label{sec:about}

\subsection{The scientific question}

Modern intelligent-transportation systems want two radios that currently
compete for spectrum, hardware and energy:

\begin{enumerate}[leftmargin=1.6em]
  \item a \textbf{communication} link that exchanges packets between two
        vehicles at high relative speed;
  \item a \textbf{radar} that estimates the same neighbour's range $R$
        and radial velocity $v$.
\end{enumerate}

Integrated sensing and communication (ISAC / DFRC) asks whether one
digitally generated waveform, one power amplifier and a pair of
Delay--Doppler (DD) receivers can jointly decode bits \emph{and} track
the neighbouring vehicle.

The additional question this project answers is: \emph{must that
waveform wait for a delayed channel estimate, or can vehicles use GPS
history they already have to point the beam, set $P_{\mathrm{tx}}$, and
pre-compensate Doppler before the frame is sent?}  Doppler is the
complementary lever.  At mmWave the costly error is a mis-pointed
array.

\subsection{The reactive trap}

In a conventional mmWave V2V DFRC loop the transmitter sends a waveform,
the receiver estimates Doppler / angle, feeds the estimate back, and the
transmitter retunes.  At \SI{28}{\giga\hertz} and
$v\approx\SI{120}{\kilo\metre\per\hour}$ the one-way Doppler is already
$\nu_{\mathrm{c}}=vf_c/c\approx\SI{3.1}{\kilo\hertz}$.  An OTFS frame
here lasts \SI{1.192}{\milli\second}; a feedback packet plus processing
is typically tens of milliseconds.  The channel the transmitter finally
compensates is not the channel that will exist at the next slot.
The system is always chasing a moving target.

\subsection{The proactive claim}

Vehicles already have GPS.  This simulator uses DeepSense~6G
unit-1 / unit-2 traces to form a relative-state history
$(R[n],v_{\mathrm{rel}}[n])$, runs a constant-velocity Kalman
\emph{predictor} (not only a smoother) over a horizon of
\SI{100}{\milli\second}, and multiplies the time-domain OTFS waveform by
\begin{equation}
  s_{\mathrm{pre}}[q]
  =
  s[q]\,\exp\!\bigl(-j 2\pi \fDhat\, t_q\bigr),
  \qquad
  \fDhat = f_c\,\hat{v}_{\mathrm{rel}}/c.
  \label{eq:precomp}
\end{equation}
The physical channel then imposes the true one-way Doppler $\fD$.
With a \emph{shared} one-way ramp the communication residual is
$\fD-\fDhat$ while the radar residual is $2\fD-\fDhat$
(Eq.~\eqref{eq:resr}).  The live default is instead a \emph{split}
architecture: the comm branch is ramped by $-\fDhat$ and the radar
branch by $-2\fDhat$, and the estimator adds the known ramp back
before converting bins to velocity.  That distinction is essential
and is not hidden below.

\subsection{Why OTFS, why mmWave, why V2V}

\begin{description}[style=nextline,leftmargin=1.4em]
  \item[OTFS]
    High-mobility OFDM suffers Doppler-induced inter-carrier interference
    (ICI).  OTFS places information in the Delay--Doppler domain, where a
    doubly-selective channel collapses to a sparse two-dimensional
    spreading function $h[\ell,k]$.  A single impulse pilot then
    \emph{images} that spreading function, which is exactly the radar
    range--Doppler map.
  \item[mmWave (\SI{28}{\giga\hertz})]
    Wavelength $\lambda \approx \SI{10.7}{\milli\metre}$ gives useful radar
    Doppler even at modest V2V speeds, and 3GPP NR frequency range~2 is
    the realistic automotive band.
  \item[V2V geometry is two links, not one]
    The partner vehicle at range $R$ and relative speed $v$ defines
    \emph{two} distinct propagation events that share the same
    transmitted OTFS frame.  The ego radar sees a round-trip echo
    $\tau_{\mathrm{r}}=2R/c$, $\nu_{\mathrm{r}}=2vf_c/c$.  The partner
    decoder sees a one-way path $\tau_{\mathrm{c}}=R/c$,
    $\nu_{\mathrm{c}}=vf_c/c$.  Superimposing those taps in a single
    received waveform is physically wrong.  The simulator therefore
    realises \textbf{two receivers}.
\end{description}

\subsection{What ``success'' means here}

A successful run of \texttt{python main.py} must:

\begin{itemize}[leftmargin=1.4em]
  \item prove the OTFS modulator/demodulator is unitary
        (round-trip mean-square error $\sim 10^{-31}$);
  \item emit IEEE-formatted figures of the radar DD grid, BER versus SNR
        (OTFS linear / OTFS iterative / OFDM), radar RMSE versus SNR
        with a CRLB overlay, blockage off vs.\ on, and adaptive vs.\
        fixed ridge (Phase~1);
  \item if DeepSense MAT files are present, replay real Arizona GPS
        kinematics through the same PHY, overlay a Kalman track, and
        emit SNR time series under a frozen $P_{\mathrm{tx}}$
        (Phase~2, Scenarios~36 and~38);
  \item         aggregate raw GPS text logs (or load the cached HDF5
        trajectories), run GPS-predictive split-ramp pre-compensation
        with radar Doppler add-back, emit Figures~10--14 (CV) and
        Figures~15--16 (IMM) (Phase~3);
  \item if GPS logs and (optionally) a trained GRU checkpoint are
        present, run the five-way proactive-control ablation with a
        32-element ULA and emit Figures~17--20 (Phase~4), with
        companion Figures~21--25 from the full campaign scripts;
  \item save numerical arrays to \texttt{results/monte\_carlo\_results.npz}.
\end{itemize}

The code does \emph{not} implement a MAC, 5G LDPC, or a hardware radio.
Hamming $(7,4)$ FEC and finite SI leakage exist as flags and were
\textbf{off} in this campaign.  The PHY Monte Carlo engine is
NumPy/SciPy.  Phase~4 adds a small PyTorch GRU
(\texttt{src/ml\_predictor.py}); scikit-learn ridge/bias pickles were
absent and unused.

\subsection{Intellectual targets}

\begin{enumerate}[leftmargin=1.6em]
  \item \textbf{Dual-function waveform, two receivers.}
        One 16-QAM OTFS frame with a boosted centre-grid impulse pilot.
        Radar and communication are estimated from separate received
        grids that share $P_{\mathrm{tx}}$.
  \item \textbf{Physical link budget.}
        No unit-energy channel normalisation.  Communication uses
        3GPP UMi LOS path loss plus $\sigma_{\mathrm{SF}}=\SI{4}{\decibel}$
        shadow fading; radar uses the monostatic radar equation with
        RCS $\sigma{=}\SI{50}{\metre\squared}$; noise is
        $N_0 f_s = k_B T F f_s$.
  \item \textbf{GPS-predictive pre-compensation with two-way-aware
        radar conversion.}
        A causal Kalman / IMM predictor on $(R,v_{\mathrm{rel}})$
        produces $\fDhat$ from history only.  The default Phase~3 path
        applies branch-matched ramps and adds the known Doppler offset
        back in \texttt{estimate\_radar\_parameters}.
  \item \textbf{Proactive spatial-temporal control (Phase~4).}
        Horizon-conditioned predictors (from-scratch GRU, linear CTR,
        and hybrid residual CTR+GRU) map a causal 30-sample GPS window
        onto $(\hat R,\hat v,\hat\theta)$.  Forecasts actuate beam,
        power and Doppler.  The channel is always realised from truth.
        Ablation C1--C5 is the paper table.
  \item \textbf{OFDM baseline.}
        Same $M$, $N$, CP, 16-QAM, TDL-D, $P_{\mathrm{tx}}$ and thermal
        noise; comb pilots with matched overhead; one-tap MMSE and
        \emph{no} ICI cancellation.
  \item \textbf{Sensing rigor.}
        Sub-bin peak interpolation, MAE/IQR besides RMSE, Wilson BER
        intervals, and a single-tone CRLB converted through
        $R=c\tau/2$, $v=c\nu/(2f_c)$.
  \item \textbf{Empirical grounding.}
        DeepSense Scenario~36 and Scenario~38 GPS traces become
        time-varying $(R,v)$.  Phase~2 uses MAT files; Phase~3
        additionally aggregates the raw per-sample \texttt{gps\_*.txt}
        logs into compact HDF5 trajectories.
\end{enumerate}

%==============================================================================
\section{System Model and Mathematical Formulation}
\label{sec:math}

\subsection{OTFS grid and radio numerology}

Let $M$ be the number of delay bins (equivalently, subcarriers) and $N$
the number of Doppler bins (equivalently, time slots).
An OTFS symbol lives on a Delay--Doppler matrix
$X[\ell,k]\in\mathbb{C}^{M\times N}$.
The default configuration in \texttt{src/config.py} is listed in
Table~\ref{tab:numerology}.

\begin{table}[H]
\centering
\caption{Default PHY numerology (\texttt{SimConfig} / \texttt{CONFIG}).}
\label{tab:numerology}
\begin{tabular}{@{}ll@{}}
\toprule
Parameter & Default value \\
\midrule
Carrier $f_c$ & \SI{28}{\giga\hertz} \\
Subcarrier spacing $\Delta f$ & \SI{60}{\kilo\hertz} \\
Delay bins $M$ & 256 \\
Doppler bins $N$ & 64 \\
Occupied bandwidth $B = M\Delta f$ & \SI{15.36}{\mega\hertz} \\
Sampling rate $f_s = B$ & \SI{15.36}{\mega\hertz} \\
Useful symbol duration $T=1/\Delta f$ & \SI{16.67}{\micro\second} \\
Cyclic prefix $N_{\mathrm{cp}}$ (at $R{=}\SI{45}{\metre}$) & 30 samples (\SI{1.95}{\micro\second}) \\
OTFS frame duration $T_f = N(M+N_{\mathrm{cp}})/f_s$ & \SI{1.192}{\milli\second} \\
Constellation & Gray 16-QAM, unit average energy \\
Pilot location $(\ell_p,k_p)$ & $(M/2,N/2)=(128,32)$ \\
Pilot boost & \SI{25}{\decibel} relative to unit-power data \\
Delay / Doppler guard half-width & $\pm 40$ / $\pm 24$ bins \\
Comm CSI delay / Doppler span & $0{\ldots}28$ / $\pm 11$ bins \\
Radar search delay / Doppler span & $0{\ldots}11$ / $\pm 16$ bins \\
GPS update rate & \SI{10}{\hertz} \\
Prediction horizon & \SI{100}{\milli\second} (one GPS sample at \SI{10}{\hertz}) \\
Monte Carlo default & 300 frames $\times$ SNR $\{-10,-5,\ldots,30\}$~dB \\
  & (override: \texttt{OTFS\_MC\_TRIALS}) \\
Equalizer & damped iterative IC, 5 rounds, $\lambda=0.10$ \\
Adaptive ridge (Phase~1e) & polynomial (learned GBR pickle absent) \\
Phase~2/3 array & 8-element ULA, $d=\lambda/2$, GPS azimuth steer \\
Phase~2 measured pwr & \texttt{unit1\_pwr1\_max-pwr} relative to median \\
Phase~2 Kalman $R$ & Phase-1 MAE @ 20\,dB ($2.72$\,m, $1.20$\,m/s) \\
Phase~3 pre-comp & \texttt{precomp\_mode="split"} + IMM ablation \\
Hamming FEC / SI residual & off / ideal (infinite cancellation) \\
Shadow fading & $\sigma_{\mathrm{SF}}=\SI{4}{\decibel}$ (TR~38.901 UMi LOS) \\
Blockage (main sweep) & off; $p{=}0.15$, extra \SI{20}{\decibel} when on \\
RNG seed & 2026 \\
\bottomrule
\end{tabular}
\end{table}

Delay and Doppler resolutions of the discrete grid follow from the
sampling theorem and the CP-aware slot stride:
\begin{align}
  \Delta\tau &= \frac{1}{f_s} = \SI{65.10}{\nano\second},
  \label{eq:dtau} \\
  \Delta\nu &= \frac{f_s}{N(M+N_{\mathrm{cp}})} \approx \SI{839}{\hertz}.
  \label{eq:dnu}
\end{align}
Radar conversions used in the estimator remain two-way,
\begin{align}
  R &= \frac{c\tau}{2},
  \qquad
  v = \frac{c\nu}{2 f_c},
  \label{eq:rv}
\end{align}
which at the default numerology give
\begin{align}
  \Delta R &= \frac{c}{2B} \approx \SI{9.76}{\metre}/\text{bin},
  \qquad
  \Delta v \approx \SI{4.49}{\metre\per\second}/\text{bin}.
\end{align}
Sub-bin parabolic / quadratic interpolation is therefore mandatory.

The design-point partner at $R=\SI{45}{\metre}$,
$v=\SI{120}{\kilo\metre\per\hour}$ produces
\begin{center}
\begin{tabular}{@{}lll@{}}
\toprule
Link & Delay & Doppler \\
\midrule
Communication (one-way) & \SI{150.10}{\nano\second} ($2.306$ bins) &
  \SI{3113}{\hertz} ($3.710$ bins) \\
Radar (two-way) & \SI{300.21}{\nano\second} ($4.611$ bins) &
  \SI{6227}{\hertz} ($7.420$ bins) \\
\bottomrule
\end{tabular}
\end{center}
One-way $f_d T = \nu_{\mathrm{c}} T \approx 0.052$; two-way
$f_d T \approx 0.104$.  The OFDM baseline is impaired by the
\emph{one-way} Doppler, which is the physically correct comparison.

\subsection{The OTFS transform chain}

The rectangular-pulse, reduced-CP OTFS realisation used by
\texttt{src/otfs\_modem.py} is the classical Hadani / Raviteja chain
\begin{equation}
  X[\ell,k]
  \;\xrightarrow{\;\mathrm{ISFFT}\;}
  X_{\mathrm{tf}}[m,n]
  \;\xrightarrow{\;\mathrm{Heisenberg}\;}
  s[q]
  \;\xrightarrow{\;\text{optional GPS pre-comp}\;}
  s_{\mathrm{pre}}[q]
  \;\xrightarrow{\;\mathrm{two receivers}\;}
  r_{\mathrm{c}}[q],\; r_{\mathrm{r}}[q]
  \;\xrightarrow{\;\mathrm{Wigner}\;}
  Y_{\mathrm{tf}}
  \;\xrightarrow{\;\mathrm{SFFT}\;}
  Y[\ell,k].
  \label{eq:chain}
\end{equation}
Array convention: every DD or TF matrix is shaped
\texttt{(M, N)} $=$ \texttt{(delay or subcarrier, Doppler or time slot)}.
All FFTs are unitary (\texttt{norm='ortho'}).

\paragraph{ISFFT (DD $\to$ TF).}
\begin{equation}
  X_{\mathrm{tf}}[m,n]
  =
  \frac{1}{\sqrt{MN}}
  \sum_{k,\ell}
  X[\ell,k]
  \exp\!\Bigl(j 2\pi \bigl(nk/N - m\ell/M\bigr)\Bigr),
\end{equation}
implemented as an FFT along delay (axis~0) and an IFFT along Doppler
(axis~1).  SFFT is the inverse.  Heisenberg is one OFDM IFFT per time
slot plus a cyclic prefix of $N_{\mathrm{cp}}$ samples; Wigner strips
the CP and FFTs each useful OFDM symbol.

An identity test (\texttt{otfs\_roundtrip\_mse}) modulates a random
frame, skips the channel, and demodulates.  Round-trip MSE is on the
order of $2\times 10^{-31}$.

\subsection{Embedded ISAC resource map}

The modulator paints three disjoint regions on $X[\ell,k]$:

\begin{itemize}[leftmargin=1.4em]
  \item \textbf{Pilot} --- a single complex impulse of amplitude
        $P = 10^{\mathrm{boost}/20}$ at $(\ell_p,k_p)$.
        Default boost \SI{25}{\decibel} so $P\approx 17.8$.
  \item \textbf{Guard} --- every bin whose circular distance to the
        pilot is at most 40 delay bins and 24 Doppler bins, set to zero.
  \item \textbf{Data} --- remaining bins, independent Gray 16-QAM
        symbols of unit average energy.
\end{itemize}

With the default guards the occupancy of the $256\times 64 = 16384$
bins is
\begin{center}
\textbf{12\,415 data} \;/\; \textbf{3\,968 guard} \;/\; \textbf{1 pilot}
\end{center}
($49\,660$ uncoded bits per OTFS frame).

\subsection{Two-receiver V2V channel}
\label{sec:twolink}

The discrete-time model at \emph{one} receiver is
\begin{equation}
  r[q]
  =
  \sum_{i=0}^{P-1}
  \alpha_i\,
  s(t_q - \tau_i)\,
  e^{j 2\pi \nu_i t_q}
  +
  w[q],
  \label{eq:ltv}
\end{equation}
with independent thermal $w[q]$ at the two radios.

\paragraph{Radar receiver (ego, full-duplex, SI cancelled --- an idealisation).}
A single LOS self-echo:
$\tau=\texttt{target\_delay\_s}=2R/c$,
$\nu=\texttt{target\_doppler\_hz}=2vf_c/c$,
voltage gain $\sqrt{G_{\mathrm{radar}}}$ from the radar equation
\eqref{eq:radar}.  There is no TDL-D clutter on this receiver.

\paragraph{Communication receiver (partner vehicle).}
Fourteen TDL-D taps from 3GPP TR~38.901 Table~7.7.2-4, delays
referenced to the \emph{one-way} delay $R/c$:
\begin{equation}
  \tau_i^{\mathrm{c}}
  =
  R/c + \delta_i\cdot\mathrm{DS},
  \qquad
  \mathrm{DS}=\SI{100}{\nano\second}.
\end{equation}
Tap~0 is the deterministic LOS at $\nu_{\mathrm{c}}=vf_c/c$; tap~1 is
the co-located Rayleigh companion; taps~2--13 are Jakes clutter with
$\nu_{\max}=\nu_{\mathrm{c}}$.

\paragraph{Shared large-scale fade.}
Each frame draws one Gaussian shadow sample
$\xi\sim\mathcal{N}(0,\sigma_{\mathrm{SF}}^2)$ with
$\sigma_{\mathrm{SF}}=\SI{4}{\decibel}$
and, if blockage is enabled, a Bernoulli event of probability $0.15$
that adds \SI{20}{\decibel} extra loss to \emph{both} links.
$P_{\mathrm{tx}}$ is not recomputed from the faded gain.

\subsection{Physical link budget}
\label{sec:linkbudget}

\paragraph{Communication (one-way UMi LOS).}
3GPP TR~38.901 UMi LOS path loss (distance in metres, $f_c$ in GHz)
\begin{equation}
  \mathrm{PL}_{\mathrm{dB}}
  =
  32.4 + 21\log_{10} d + 20\log_{10}(f_{c,\mathrm{GHz}}).
\end{equation}
At $d{=}\SI{45}{\metre}$, $f_c{=}\SI{28}{\giga\hertz}$ this is
\SI{96.1}{\decibel}.
One-way power gain includes the two \SI{15}{\dBi} antennas:
\begin{equation}
  G_{\mathrm{comm}}
  =
  G_t G_r \, 10^{-(\mathrm{PL}_{\mathrm{dB}}+\xi+\ell_{\mathrm{blk}})/10}.
\end{equation}

\paragraph{Radar (two-way monostatic).}
\begin{equation}
  G_{\mathrm{radar}}
  =
  \frac{G_t G_r \lambda^2 \sigma}{(4\pi)^3 R^4}\,
  10^{-(\xi+\ell_{\mathrm{blk}})/10},
  \qquad
  \sigma = \SI{50}{\metre\squared}.
  \label{eq:radar}
\end{equation}

\paragraph{Thermal noise.}
Noise figure $F{=}\SI{7}{\decibel}$, $T{=}\SI{290}{\kelvin}$,
\begin{equation}
  \sigma_w^2
  =
  k_B T F f_s
  \approx
  \SI{3.08e-13}{\watt}
\end{equation}
per complex baseband sample, independent of received-signal power.

\paragraph{How ``SNR'' is defined.}
The Monte Carlo axis labelled ``Received SNR (dB)'' is the
\textbf{mean communication SNR} used to choose
\begin{equation}
  P_{\mathrm{tx}}(SNR)
  =
  \frac{\mathrm{SNR}_{\mathrm{lin}}\cdot \sigma_w^2}{G_{\mathrm{comm,mean}}}.
\end{equation}
At \SI{20}{\decibel} mean communication SNR one obtains
$P_{\mathrm{tx}}\approx\SI{0.124}{\milli\watt}$ and an implied
\textbf{mean radar SNR of \SI{-5.46}{\decibel}}.

\subsection{GPS kinematics and the prediction model}
\label{sec:gpspred}

\paragraph{Relative state from GPS.}
Let $(\phi_1,\lambda_1)$ and $(\phi_2,\lambda_2)$ be the WGS-84
coordinates of unit~1 and unit~2.  Range is the haversine distance
on a sphere of radius \SI{6371000}{\metre}.  Relative radial velocity
is the finite difference
\begin{equation}
  v_{\mathrm{rel}}[n]
  =
  \frac{R[n]-R[n-1]}{\Delta t[n]},
\end{equation}
after unwrapping midnight in the \texttt{HH-MM-SS.ffffff} clock.
Azimuth is $\mathrm{atan2}(\Delta y,\Delta x)$ in a local
east--north frame.  The aggregated table stored in
\texttt{data/scenario\{36,38\}\_trajectory.h5} has columns
\begin{center}
\texttt{timestamp\_s}, \texttt{lat\_u1}, \texttt{lon\_u1},
\texttt{lat\_u2}, \texttt{lon\_u2}, \texttt{distance\_m},
\texttt{v\_rel\_mps}, \texttt{azimuth\_rad}.
\end{center}

Raw \texttt{gps\_*.txt} files are recorded independently on the two
units.  An exact inner join on \texttt{(sample\_idx, timestamp\_s)}
is empty.  \texttt{GPSAggregator} therefore pairs by
\texttt{pandas.merge\_asof} (nearest timestamp, default tolerance
\SI{50}{\milli\second}) and falls back to sample-order alignment if
the asof join is empty.  Scenario~36 yields \textbf{21\,661} paired
rows after this procedure.

\paragraph{Kalman predictor.}
State is $\mathbf{x}=[R,\,v_{\mathrm{rel}}]^{\mathsf{T}}$.
Between GPS samples the filter predicts with
\begin{equation}
  F
  =
  \begin{bmatrix} 1 & \Delta t \\ 0 & 1 \end{bmatrix},
  \qquad
  Q
  =
  \sigma_a^2
  \begin{bmatrix}
    \Delta t^4/4 & \Delta t^3/2 \\
    \Delta t^3/2 & \Delta t^2
  \end{bmatrix},
\end{equation}
$\sigma_a=\SI{2.5}{\metre\per\second\squared}$, then updates with the
observed $(R,v_{\mathrm{rel}})$.  For the \emph{next} OTFS frame the
code calls \texttt{predict\_state}$(\Delta t_{\mathrm{h}})$
\emph{without} an update, with horizon
$\Delta t_{\mathrm{h}}=\max(\Delta t_{\mathrm{GPS}},\,\SI{100}{\milli\second})$.
One-way and two-way Doppler forecasts are
\begin{equation}
  \fDhat = \frac{f_c\,\hat{v}_{\mathrm{rel}}}{c},
  \qquad
  \hat{\nu}_{\mathrm{r}} = 2\fDhat.
\end{equation}

\paragraph{Pre-compensation and residuals.}
\texttt{HighMobilityChannel.apply\_with\_precomp} applies
\eqref{eq:precomp} using the \emph{one-way} $\fDhat$, then the ordinary
two-receiver fade (the original shared-ramp architecture).  After the
channel,
\begin{align}
  \nu_{\mathrm{c}}^{\mathrm{res}}
  &=
  \fD - \fDhat,
  \label{eq:resc} \\
  \nu_{\mathrm{r}}^{\mathrm{res}}
  &=
  2\fD - \fDhat
  =
  \fD + (\fD - \fDhat).
  \label{eq:resr}
\end{align}
If the predictor is perfect, communication Doppler is cancelled and a
shared one-way ramp only \emph{halves} the radar Doppler, it does not
null it.  Converting $\nu_{\mathrm{r}}^{\mathrm{res}}$ through
\eqref{eq:rv} without adding $\fDhat$ back therefore biases velocity
low by $c\fDhat/(2f_c)\approx\SI{16.7}{\metre\per\second}$ at the
design point --- the mechanism behind the old Scenario~38
$4.10\to 6.11$\,\si{\metre} degradation.

The live PHY now does two things.

\paragraph{Shared ramp, corrected estimator.}
Keep the single transmitter-side ramp and pass
\texttt{doppler\_offset\_hz}${}=\fDhat$ into
\texttt{estimate\_radar\_parameters}:
\begin{equation}
  \nu_{\mathrm{meas}}+\fDhat
  =
  (2\fD-\fDhat)+\fDhat
  =
  2\fD.
\end{equation}

\paragraph{Split ramps (Phase~3 default).}
\texttt{apply\_with\_split\_precomp} ramps the communication waveform
by $-\fDhat$ and the radar waveform by $-2\fDhat$.  Residuals become
\begin{align}
  \nu_{\mathrm{c}}^{\mathrm{res}} &= \fD-\fDhat, \\
  \nu_{\mathrm{r}}^{\mathrm{res}} &= 2\fD-2\fDhat.
\end{align}
Because the radar peak then sits at the residual $2(\fD-\fDhat)$ rather
than at $2\fD$, the estimator \emph{must} add $2\fDhat$ back.  Skipping
that add-back (an intermediate draft of the fix) silently reads
$\approx\SI{0}{\metre\per\second}$ whenever the GPS forecast is
accurate.  \texttt{run\_predictive\_trial(..., precomp\_mode="split")}
sets the offset automatically.

A 60-trial unit test (\texttt{verification/verify\_fix2.py}) with a
perfect GPS forecast at \SI{20}{\decibel} confirms the algebra: the
uncorrected shared path had velocity bias $\approx\SI{-15.5}{\metre\per\second}$;
shared-corrected bias is $\SI{+1.72}{\metre\per\second}$ and
split-corrected bias is $\SI{-0.89}{\metre\per\second}$.

\subsection{Radar estimator}

On the DD grid a time-invariant (over one frame) doubly selective
channel is a 2-D circular convolution $Y = h \circledast X + W$.
An impulse pilot of amplitude $P$ at $(\ell_p,k_p)$ reproduces a scaled
copy of $h$ around $(\ell_p+\ell_\tau,\, k_p+k_\nu)$.
\texttt{estimate\_radar\_parameters} matched-filters the
\emph{radar} $Y_{\mathrm{r}}$, searches the two-way support
$\ell\in\{0,\ldots,L_{\mathrm{r}}\}$, $k\in\{-K_{\mathrm{r}},\ldots,K_{\mathrm{r}}\}$,
fits a $3\times 3$ quadratic surface, adds any known
\texttt{doppler\_offset\_hz} to the residual peak, and converts via
\eqref{eq:rv}.

The design-point two-way echo sits at $4.61$ delay bins and $7.42$
Doppler bins --- the orange marker on Figure~\ref{fig:dd}.

\subsection{Communication receiver}

\texttt{estimate\_dd\_channel} reads the \emph{communication} grid
$Y_{\mathrm{c}}$ in a neighbourhood of the transmit pilot and copies
that patch onto the origin of $\hat{h}$.
Taps weaker than 2\,\% of the peak are zeroed.
\texttt{cancel\_pilot\_echo} reconstructs
$h_{\mathrm{est}}\circledast x_{\mathrm{pilot}}$ and subtracts it from
$Y_{\mathrm{c}}$ before equalization.

The 2-D MMSE / Wiener deconvolution in the DFT domain is
\begin{equation}
  \hat{X}
  =
  \mathrm{IFFT2}
  \left\{
    \frac{H^* Y_{\mathrm{data}}}
         {|H|^2 + \sigma_w^2/\sigma_x^2 + \lambda \,\overline{|H|^2}}
  \right\},
  \label{eq:mmse}
\end{equation}
with ridge $\lambda{=}0.10$ scaled by $\overline{|H|^2}$.

\paragraph{Damped iterative IC.}
\texttt{iterative\_dd\_equalize} starts from \eqref{eq:mmse}, hard-slices
data bins to 16-QAM, reconstructs $Y_{\mathrm{recon}}=\hat{h}\circledast
\hat{X}$, cancels a fraction $\mu{=}0.15$ of that reconstruction,
re-equalizes, and keeps the iterate with the lowest reconstruction
residual.  The ridge is multiplied by $0.7$ each round, floored at
$0.05$.

\paragraph{Adaptive ridge.}
When \texttt{adaptive\_ridge} is true, the RMS Doppler spread of
$|\hat{h}|^2$ is mapped to a Wiener $\lambda$, clipped to
$[0.01,0.50]$.  The default \texttt{adaptive\_ridge\_mode} is
\texttt{"polynomial"} (degree-2 in Doppler spread only) --- that is
what Phase~1e and Figure~\ref{fig:adp} measure.  A learned
gradient-boosted regressor over $(\sigma_\nu,\mathrm{SNR},v)$ is
available as \texttt{adaptive\_ridge\_mode="learned"} after
\texttt{python -m scripts.train\_adaptive\_ridge}; this campaign did
not flip that flag, so Figure~\ref{fig:adp} remains the polynomial
ablation.

\subsection{OFDM baseline}

\texttt{src/ofdm\_baseline.py} maps the same Gray 16-QAM alphabet
directly onto the time--frequency grid (no ISFFT/SFFT), reuses
\texttt{heisenberg}/\texttt{wigner}, and occupies every 4th subcarrier
as a unit-amplitude comb pilot.  The receiver is a per-subcarrier
one-tap MMSE equalizer with \textbf{no ICI cancellation}.

\subsection{Cram\'er--Rao bound}

For a known single-tone / impulse in AWGN (Kay, Vol.~I, Ch.~3),
\begin{align}
  \mathrm{CRLB}(\tau)
  &=
  \frac{6}{(2\pi)^2\,\mathrm{SNR}\,B^2 N}
  \quad [\mathrm{s}^2],
  \label{eq:crlb-tau} \\
  \mathrm{CRLB}(\nu)
  &=
  \frac{6}{(2\pi)^2\,\mathrm{SNR}\,T_f^2 N}
  \quad [\mathrm{Hz}^2].
  \label{eq:crlb-nu}
\end{align}
Range and velocity bounds follow from \eqref{eq:rv}.
\texttt{snr\_linear} is the \emph{radar} SNR.

\subsection{Kalman tracker (Phase~2, smoothing)}

After Phase~2 produces a sequence of raw radar peaks,
a constant-velocity Kalman filter (\texttt{src/tracker.py}) fuses
them with state $[R,v]$.  This filter \emph{smooths measurements}.
The Phase~3 predictor in \texttt{src/gps\_predictor.py} uses the same
motion model but \emph{forecasts} the next GPS sample before the
waveform is sent.  An optional two-model IMM (constant-velocity plus
constant-acceleration) with uncertainty-gated blending lives in
\texttt{src/regime\_predictor.py} and is exercised by
\texttt{run\_predictive\_replay\_regime\_aware}; \texttt{main.py}
Phase~3 now runs both the CV Kalman (Figures~10--14) and the IMM
path (Figures~15--16).

%==============================================================================
\section{Software Architecture: What the Code Says}
\label{sec:code}

The repository is a small Python package.
There is no neural network in the Phase~1--3 \texttt{main.py} campaign.
Optional GBR ridge and radar-bias pickles were \textbf{not} present, so
Phases~2--3 used the polynomial ridge and uncorrected radar peaks.
The IMM in Phase~3 is classical (CV+CA filters + GMM gating), not a
neural net.  Dependencies are \texttt{numpy}, \texttt{scipy},
\texttt{matplotlib}, \texttt{pandas}, \texttt{h5py}, \texttt{pyproj},
\texttt{tables}, and \texttt{scikit-learn} (lazy-imported).

\subsection{Directory map}

\begin{lstlisting}[language={},morekeywords={}]
OTFS-V2V-ISAC/
  main.py                     entry point, IEEE figures, Phases 1--3
  requirements.txt
  README.md
  src/
    __init__.py
    config.py                 frozen SimConfig, including GPS horizon
    otfs_modem.py             16-QAM, ISFFT/SFFT, Heisenberg/Wigner
    ofdm_baseline.py          CP-OFDM comb-pilot baseline
    channel.py                two-receiver fade + shared/split precomp
    isac_estimator.py         radar MF (+ doppler_offset_hz), CSI, MMSE, IC, CRLB
    adaptive.py               polynomial + optional LearnedRidgeSelector
    bias_calibration.py       optional radar bias ridge (pickle absent)
    tracker.py                Kalman smoother (Phase 2)
    gps_predictor.py          CV Kalman predictor + phase ramp (Phase 3)
    array_factor.py           ULA |AF|^2 from GPS azimuth
    fec.py                    optional Hamming (7,4)
    regime_predictor.py       IMM + uncertainty gating
    gps_aggregator.py         raw gps_*.txt -> HDF5 trajectory
    predictive_simulation.py  baseline vs proposed replay / BER sweep
    simulation.py             Monte Carlo, OFDM sweep, DeepSense loop
    dataset_loader.py         DeepSense MAT -> range/speed/pwr/azimuth
  scripts/
    train_adaptive_ridge.py   offline GBR fit -> models/adaptive_ridge_gbr.pkl
    train_radar_bias.py       offline bias ridge -> models/radar_bias_ridge.pkl
  verification/
    verify_fix2.py            Eq. (19) bias check (shared / split)
    verify_imm.py             CV vs IMM on a synthetic brake event
    verify_replay.py          end-to-end PHY smoke test
    verify_review_fixes.py    Hamming, ULA, SI, MAT-loader smoke test
  models/                     trained pickles (empty until training is run)
  data/
    scenario36_trajectory.h5  aggregated GPS (built on first Phase-3 run)
    scenario38_trajectory.h5
  results/
    monte_carlo_results.npz
    figures/                  fig1 ... fig16  (PNG + PDF, 300 dpi)
  docs/
    OTFS_V2V_ISAC_Technical_Report.tex   this document
\end{lstlisting}

\subsection{\texttt{src/config.py} --- the single source of truth}

\texttt{SimConfig} is a \textbf{frozen} dataclass.
Per-frame DeepSense kinematics go through
\texttt{dataclasses.replace(config, ...)}.
GPS parameters are \texttt{gps\_update\_rate\_hz=10} and
\texttt{prediction\_horizon\_ms=100}.
\texttt{adaptive\_ridge\_mode} defaults to \texttt{"polynomial"};
\texttt{radar\_bias\_model\_path} defaults to \texttt{None}
(Phase~1--3 leave the bias pickle off; Figure~\ref{fig:bias} is a
companion).
\texttt{use\_array\_factor} is True in Phases~2--3;
\texttt{use\_measured\_beam\_power} is True in Phase~2;
\texttt{use\_hamming\_fec} is False;
\texttt{si\_cancellation\_db} is \texttt{None}.

\subsection{\texttt{src/channel.py} --- two receivers plus pre-compensation}

\texttt{apply(s, snr\_db, rng, p\_tx\_w=None)} scales $s$ once, fades
each tap set, and adds independent AWGN.
\texttt{apply\_with\_precomp} first multiplies $s$ by the one-way
Doppler ramp \eqref{eq:precomp}, then calls \texttt{apply}
(shared architecture).
\texttt{apply\_with\_split\_precomp} ramps the comm copy by $-\fDhat$
and the radar copy by $-2\fDhat$ on the same realisation.

\subsection{\texttt{src/gps\_aggregator.py} / \texttt{gps\_predictor.py}}

\texttt{GPSAggregator} parses \texttt{gps\_\{idx\}\_\{HH-MM-SS.ffffff\}.txt}
files (two lines: latitude, longitude), pairs unit~1 with unit~2 by
nearest timestamp, computes haversine range, $\Delta R/\Delta t$
velocity and azimuth, and writes HDF5.
\texttt{GPSVelocityPredictor} maintains a causal $[R,v]$ Kalman state
and returns a \texttt{PredictionResult}
$(\hat{R},\hat{v},\fDhat,\hat{\nu}_{\mathrm{r}},\Delta t_{\mathrm{h}})$.

\subsection{\texttt{src/simulation.py} --- campaigns}

\paragraph{\texttt{run\_single\_trial}}
modulate $\to$ dual-link \texttt{apply} $\to$ demodulate both waveforms
$\to$ radar on $Y_{\mathrm{r}}$ $\to$ CSI on $Y_{\mathrm{c}}$ $\to$
equalize $\to$ BER.  No GPS pre-compensation (reactive baseline).

\paragraph{\texttt{run\_predictive\_trial}}
same PHY, with \texttt{precomp\_mode="split"} (default) or
\texttt{"shared"}.  The estimator offset is $2\fDhat$ or $\fDhat$
respectively.  Records residual Doppler and prediction error.

\paragraph{\texttt{run\_monte\_carlo} / \texttt{run\_ofdm\_monte\_carlo}}
Phase~1 SNR sweeps.

\paragraph{\texttt{run\_empirical\_validation}}
Phase~2 MAT-file replay plus Kalman smoothing.

\subsection{\texttt{src/predictive\_simulation.py} --- Phases~3 and~4}

\texttt{load\_or\_build\_trajectory} loads HDF5 or aggregates raw GPS.
Replay is \emph{causal}: warmup ingest only, then predict-then-ingest
(matching \texttt{verification/verify\_imm.py}).
\texttt{run\_predictive\_replay} compares reactive versus Doppler-only
pre-compensation with the CV Kalman.
\texttt{run\_predictive\_ber\_sweep} repeats that comparison across SNR.
\texttt{run\_predictive\_replay\_regime\_aware} is the IMM+gating
drop-in.  \texttt{run\_control\_replay} / \texttt{run\_control\_ber\_sweep}
implement the five Phase~4 TX policies
(\texttt{CONTROL\_MODES}: C1 boresight, C2 lag-1 beam+power, C3
predictive Doppler, C4 predictive beam+power, C5 unified).

\subsection{\texttt{src/ml\_predictor.py}, \texttt{src/hybrid\_predictor.py}, and \texttt{src/data\_generator.py}}

Causal multi-horizon windows
$[R,v,\sin\theta,\cos\theta,\Delta v]\to(R,v,\sin\theta,\cos\theta)$ at
$1\times$, $2\times$, and $3\times$ the GPS period are dumped to
\texttt{data/ml/s3X\_train.npz}.  Azimuth enters and leaves the network
as a unit-circle pair; the wrapped angle is reconstructed via
\texttt{atan2} only at prediction / evaluation
(\texttt{azimuth\_encoding="sincos"} in the checkpoint meta).  A 2-layer
GRU (hidden 64) concatenates a normalized \texttt{horizon\_s} scalar to
the final hidden state before the range / velocity / $\sin$-az /
$\cos$-az heads (\texttt{horizon\_conditioned=True}).
Default \texttt{models/gps\_gru.pth} is trained on Scenarios~36+38 and
validated on unseen Scenario~39; sanity checkpoint
\texttt{models/gps\_gru\_36to38.pth} trains 36$\to$38.
\texttt{MLKinematicPredictor.predict\_horizon} passes the requested
horizon into the forward pass (not metadata only).
\texttt{LinearExtrapolationPredictor} in \texttt{gps\_predictor.py}
is the non-neural CTR/CA baseline under \texttt{PredictorType="linear"}.
\texttt{HybridKinematicPredictor} (\texttt{src/hybrid\_predictor.py},
checkpoint \texttt{models/gps\_gru\_hybrid.pth}) predicts
$\hat y=\mathrm{CTR}(h)+\mathrm{GRU}_{\mathrm{res}}(h,H)$ so the network
only learns the residual of the linear baseline
(\texttt{predictor\_kind="hybrid\_residual\_ctr"}).

\subsection{\texttt{main.py} --- publication figures}

\begin{enumerate}[leftmargin=1.6em]
  \item identity check;
  \item Phase~1a OTFS iterative IC;
  \item Phase~1b OTFS linear MMSE ablation;
  \item Phase~1c OFDM baseline;
  \item Phase~1d blockage ON vs.\ OFF;
  \item Phase~1e adaptive vs.\ fixed ridge at 60 and 120\,km/h;
  \item Phase~2 Scenarios~36 and~38, each in \texttt{fixed\_snr} then
        \texttt{fixed\_ptx};
  \item Phase~3 GPS-predictive DFRC, \texttt{precomp\_mode="split"}
        (Figures~10--14 CV, Figures~15--16 IMM);
  \item Phase~4 GRU / linear / hybrid control ablation C1--C5,
        $N{=}32$ ULA, train 36+38 / test 39 when available
        (Figures~17--20), plus companion Figures~21--25 from the full
        campaign;
  \item save \texttt{monte\_carlo\_results.npz}.
\end{enumerate}
Companion scripts (not folded into the default Phase~1 Monte Carlo):
\texttt{scripts/run\_phase4\_campaign.py} (5 seeds on S39, bootstrap CIs,
highway S37), \texttt{scripts/run\_synthetic\_severity.py} (Fig.~22),
\texttt{scripts/run\_si\_fec\_sweep.py} (Figs.~23--24),
\texttt{scripts/train\_radar\_bias.py} (Fig.~25).

%==============================================================================
\section{End-to-End Workflow}
\label{sec:workflow}

\begin{figure}[H]
\centering
\begin{tikzpicture}[
  font=\small,
  box/.style={draw, rounded corners=2pt, align=center,
              inner sep=5pt, text width=5.4cm, fill=black!4},
  arr/.style={-{Latex}, thick}
]
\node[box] (id) {Identity check\\ISFFT$\circ$Heisenberg$\circ$Wigner$\circ$SFFT};
\node[box, below=4.5mm of id] (mc) {Phase 1a--c: OTFS iterative, linear MMSE, OFDM};
\node[box, below=4.5mm of mc] (f13) {fig1--3: radar DD, BER overlay, RMSE+CRLB};
\node[box, below=4.5mm of f13] (blk) {Phase 1d--e: blockage, adaptive ridge};
\node[box, below=4.5mm of blk] (f67) {fig6 blockage, fig7 adaptive ridge};
\node[box, below=4.5mm of f67] (s36) {Phase 2 S36/S38: fixed\_snr + Kalman};
\node[box, below=4.5mm of s36] (ptx) {Phase 2 S36/S38: fixed\_ptx + SNR$(t)$};
\node[box, below=4.5mm of ptx] (p3) {Phase 3: GPS aggregate $\to$ predict $\to$ pre-comp};
\node[box, below=4.5mm of p3] (f10) {fig10--16: CV DFRC, IMM ranging, gating};
\node[box, below=4.5mm of f10] (p4) {Phase 4: GRU / CTR / hybrid $\to$ beam, power, Doppler};
\node[box, below=4.5mm of p4] (f17) {fig17--20: AF, BER ablation, azimuth error};
\node[box, below=4.5mm of f17] (npz) {Save monte\_carlo\_results.npz};

\draw[arr] (id) -- (mc);
\draw[arr] (mc) -- (f13);
\draw[arr] (f13) -- (blk);
\draw[arr] (blk) -- (f67);
\draw[arr] (f67) -- (s36);
\draw[arr] (s36) -- (ptx);
\draw[arr] (ptx) -- (p3);
\draw[arr] (p3) -- (f10);
\draw[arr] (f10) -- (p4);
\draw[arr] (p4) -- (f17);
\draw[arr] (f17) -- (npz);
\end{tikzpicture}
\caption{Control flow of \texttt{main.py}.  Missing MAT files skip only
Phase~2.  Missing GPS logs skip Phases~3--4.  Phase~1 always runs.}
\label{fig:flow}
\end{figure}

\subsection{One GPS-predictive OTFS-DFRC frame, in order}

\begin{enumerate}[leftmargin=1.6em]
  \item Ingest the latest GPS pair $(R[n],v_{\mathrm{rel}}[n])$ into the
        Kalman predictor (history only).
  \item Forecast $\hat{v}_{\mathrm{rel}}(t+\Delta t_{\mathrm{h}})$ and
        $\fDhat=f_c\hat{v}/c$.
  \item Draw $49\,660$ random bits, Gray-map to 16-QAM, embed the
        impulse pilot, zero the guard.
  \item ISFFT $\to$ Heisenberg: length $N(M+N_{\mathrm{cp}})=18\,304$
        samples ($\approx\SI{1.192}{\milli\second}$ at the 45\,m point).
  \item Multiply by $\exp(-j2\pi\fDhat t)$ (proposed path only).
  \item Choose $P_{\mathrm{tx}}$ from the mean communication SNR.
  \item Fade the radar self-echo and the TDL-D comm taps; add independent
        thermal AWGN.
  \item Wigner $\to$ SFFT on each received waveform.
  \item Matched-filter radar on $Y_{\mathrm{r}}$ $\to (\Rhat,\vhat)$.
  \item Sparse CSI from $Y_{\mathrm{c}}$; SIC + MMSE; count bit errors.
\end{enumerate}

\subsection{Reproducing a full run}

\begin{lstlisting}[language=bash]
cd /path/to/OTFS-V2V-ISAC
python main.py
\end{lstlisting}

Development sweep (fast):
\begin{lstlisting}[language=bash]
set OTFS_MC_TRIALS=30
python main.py
\end{lstlisting}

Headless / CI:
\begin{lstlisting}[language=bash]
set OTFS_HEADLESS=1
python main.py
\end{lstlisting}

The paper run quoted here used the default 300 trials on 22~August~2026
(\texttt{scripts/run\_full\_campaign.py}) and wrote the figures
in Table~\ref{tab:figs}.  Kalman $R$ for Phase~2 is Phase-1 MAE at
\SI{20}{\decibel}.  Phase~4 used the horizon-conditioned checkpoint
\texttt{models/gps\_gru.pth} (trained 36+38 $\to$ 39).

\begin{table}[H]
\centering
\caption{Figures emitted by \texttt{main.py} (PNG and PDF, 300\,dpi).}
\label{tab:figs}
\begin{tabular}{@{}ll@{}}
\toprule
Stem & Content \\
\midrule
\texttt{fig1\_delay\_doppler\_heatmap} & radar self-echo $|Y_{\mathrm{r}}|$ at 20\,dB \\
\texttt{fig2\_ber\_vs\_snr} & OTFS iterative / linear MMSE / OFDM \\
\texttt{fig3\_radar\_rmse\_vs\_snr} & range/velocity RMSE, IQR, CRLB \\
\texttt{fig4\_empirical\_tracking\_scenario36} & GPS, raw OTFS, Kalman (S36) \\
\texttt{fig5\_empirical\_tracking\_scenario38} & GPS, raw OTFS, Kalman (S38) \\
\texttt{fig6\_blockage\_off\_vs\_on} & BER and ranging, blockage ablation \\
\texttt{fig7\_adaptive\_ridge} & fixed vs.\ adaptive ridge, 60/120\,km/h \\
\texttt{fig8\_snr\_timeseries\_scenario36} & comm/radar SNR$(t)$, frozen $P_{\mathrm{tx}}$ \\
\texttt{fig9\_snr\_timeseries\_scenario38} & same for Scenario~38 \\
\texttt{fig10\_predictive\_dfrc\_architecture} & GPS $\to$ predictor $\to$ pre-comp $\to$ PHY \\
\texttt{fig11\_gps\_trajectory\_heatmap} & aggregated unit-1 / unit-2 paths \\
\texttt{fig12\_predictive\_ber\_vs\_snr} & baseline vs GPS-predictive BER \\
\texttt{fig13\_radar\_rmse\_vs\_relative\_velocity} & ranging error vs $|v_{\mathrm{rel}}|$ \\
\texttt{fig14\_prediction\_accuracy} & CV + IMM velocity residual vs frame \\
\texttt{fig15\_imm\_radar\_rmse\_vs\_relative\_velocity} & IMM ranging vs $|v_{\mathrm{rel}}|$ \\
\texttt{fig16\_imm\_gating\_weight} & IMM pre-comp blend weight \\
\texttt{fig17\_predictive\_beam\_gain} & lag-1 vs GRU vs genie array factor \\
\texttt{fig18\_unified\_ber\_gain} & C1--C5 BER vs SNR (held-out GPS) \\
\texttt{fig19\_ablation\_table} & BER, range RMSE, azimuth RMSE, mean AF \\
\texttt{fig20\_azimuth\_prediction\_error} & GRU / linear vs lag-1 azimuth error \\
\texttt{fig21\_azimuth\_rate\_by\_scenario} & $|d\theta/dt|$ histograms, S36--S39 \\
\texttt{fig22\_ber\_af\_vs\_turn\_rate} & synthetic turning-severity complement \\
\texttt{fig23\_si\_sensitivity} & SI cancellation $\{{\infty},80,60,40\}$\,dB \\
\texttt{fig24\_coded\_ber} & Hamming $(7,4)$ companion BER \\
\texttt{fig25\_bias\_calibration} & corrected vs uncorrected RMSE vs CRLB \\
\bottomrule
\end{tabular}
\end{table}

%==============================================================================
\section{Phase 1: Theoretical Monte Carlo Campaign}
\label{sec:phase1}

\subsection{A note on the tabulated numbers}

The figures in \texttt{results/figures/} and the arrays in
\texttt{monte\_carlo\_results.npz} were produced by
\texttt{python -m scripts.run\_full\_campaign} on 22~August~2026
(seed $2026$), \texttt{n\_monte\_carlo=300}, MAE Kalman $R$, ULA
steering, measured beam power, IMM ablation, horizon-conditioned Phase~4
GRU / hybrid control (train 36+38 / test 39), linear CTR baseline, SI/FEC
companions, and dual radar-bias calibrators.  Headline Phase~1 tables
remain uncoded with ideal SI and uncorrected radar.  Each SNR point
accumulates $14\,898\,000$ uncoded bits
($300$ frames $\times$ $12\,415$ data symbols $\times$ $4$ bits).
Phase~2 uses $500$ GPS frames per scenario and power mode.
Phase~3 uses a causal warmup of 3 frames then $217$ evaluated frames
per 220-frame replay, plus a 100-frame BER sweep on Scenario~36.
Phase~4 uses $N{=}32$ elements; \texttt{main.py} evaluates 120 frames at
\SI{20}{\decibel} on held-out Scenario~39; the multi-seed campaign uses
3 seeds $\times$ 60 frames with bootstrap CIs.

\subsection{Design-point radar geometry}

Unless DeepSense overrides it, the partner is at
\begin{equation}
  R_0 = \SI{45}{\metre},
  \qquad
  v_0 = \SI{120}{\kilo\metre\per\hour} = \SI{33.33}{\metre\per\second}.
\end{equation}

\subsection{Delay--Doppler snapshot}

\begin{figure}[H]
\centering
\includegraphics[width=0.92\linewidth]{fig1_delay_doppler_heatmap.png}
\caption{Received Delay--Doppler magnitude of the \emph{radar self-echo}
(normalised to 0\,dB at the peak) at \SI{20}{\decibel} mean communication
SNR.  White cross: transmit impulse at $(M/2,N/2)$.  Orange circle:
expected two-way echo of the \SI{45}{\metre} / \SI{120}{\kilo\metre\per\hour}
design target.  Communication TDL-D does not appear on this grid.}
\label{fig:dd}
\end{figure}

\subsection{Communication BER}

\begin{figure}[H]
\centering
\includegraphics[width=0.88\linewidth]{fig2_ber_vs_snr.png}
\caption{Uncoded 16-QAM bit-error rate versus mean communication SNR.
Solid squares: OTFS with damped iterative IC.  Circles: OTFS linear
2-D MMSE.  Dashed triangles: CP-OFDM, comb pilots, one-tap MMSE, no
ICI cancellation.  Shaded band: Wilson 95\,\% interval on the OTFS
iterative curve ($300$ frames/SNR, $14.9$ million bits).}
\label{fig:ber}
\end{figure}

\begin{table}[H]
\centering
\caption{Phase~1 Monte Carlo ($300$ independent frames per SNR,
$14.9$ million bits).  Radar SNR is implied by the same $P_{\mathrm{tx}}$
at $R=\SI{45}{\metre}$.  OTFS BER is the damped iterative-IC curve.
Linear MMSE at \SI{30}{\decibel} is $0.0544$ (marginally better).}
\label{tab:mc}
\begin{tabular}{@{}rrrrrr@{}}
\toprule
Comm & Radar & OTFS BER & OFDM BER & Range RMSE & Vel.\ RMSE \\
SNR (dB) & SNR (dB) & & & (m) & (m/s) \\
\midrule
$-10$ & $-35.46$ & $0.482$ & $0.473$ & $32.91$ & $56.17$ \\
$-5$  & $-30.46$ & $0.455$ & $0.442$ & $32.44$ & $57.19$ \\
$0$   & $-25.46$ & $0.388$ & $0.387$ & $34.32$ & $54.07$ \\
$5$   & $-20.46$ & $0.287$ & $0.329$ & $34.75$ & $49.02$ \\
$10$  & $-15.46$ & $0.191$ & $0.289$ & $25.22$ & $40.24$ \\
$15$  & $-10.46$ & $0.119$ & $0.267$ & $15.93$ & $23.57$ \\
$20$  & $-5.46$  & $0.0723$& $0.257$ & $4.77$  & $5.99$ \\
$25$  & $-0.46$  & $0.0593$& $0.254$ & $3.65$  & $6.68$ \\
$30$  & $+4.54$  & $0.0551$& $0.253$ & $2.68$  & $1.14$ \\
\bottomrule
\end{tabular}
\end{table}

\paragraph{How to read Table~\ref{tab:mc} and Figure~\ref{fig:ber}.}
\begin{itemize}[leftmargin=1.4em]
  \item \textbf{OTFS beats OFDM at high SNR / high mobility.}
        At \SI{30}{\decibel} the OTFS iterative BER is $0.0551$
        while OFDM, with no ICI cancellation, has already floored at
        $0.253$.  One-way $f_d T \approx 0.052$ is enough to wreck a
        one-tap OFDM equalizer and not enough to wreck OTFS.
  \item \textbf{Damped iterative IC does not beat linear MMSE} at this
        Doppler.  Linear MMSE is marginally better at every SNR above
        \SI{10}{\decibel} ($0.0544$ versus $0.0551$ at
        \SI{30}{\decibel}).
  \item Uncoded 16-QAM plus residual circular-DD model mismatch still
        floors near $5.5{\times}10^{-2}$.  LDPC is out of scope.
\end{itemize}

\subsection{Radar RMSE and CRLB}

\begin{figure}[H]
\centering
\includegraphics[width=0.88\linewidth]{fig3_radar_rmse_vs_snr.png}
\caption{Radar range RMSE (top) and velocity RMSE (bottom) versus mean
communication SNR, with IQR error bars and dashed CRLB references
evaluated at the implied radar SNR.  $300$ frames/SNR.}
\label{fig:rmse}
\end{figure}

\begin{table}[H]
\centering
\caption{Phase~1 radar error statistics ($300$ frames).  RMSE is
outlier-sensitive; MAE/IQR describe the typical frame.}
\label{tab:radar-spread}
\begin{tabular}{@{}rrrrrrr@{}}
\toprule
Comm SNR & Range RMSE & Range MAE & Range IQR &
Vel.\ RMSE & Vel.\ MAE & Vel.\ IQR \\
(dB) & (m) & (m) & (m) & (m/s) & (m/s) & (m/s) \\
\midrule
$15$ & $15.93$ & $3.04$ & $1.73$ & $23.57$ & $1.42$ & $0.97$ \\
$20$ & $4.77$  & $2.72$ & $0.82$ & $5.99$  & $1.20$ & $0.52$ \\
$25$ & $3.65$  & $2.67$ & $0.45$ & $6.68$  & $1.17$ & $0.30$ \\
$30$ & $2.68$  & $2.69$ & $0.27$ & $1.14$  & $1.14$ & $0.17$ \\
\bottomrule
\end{tabular}
\end{table}

RMSE at \SI{15}{\decibel} (radar SNR \SI{-10.5}{\decibel}) is still a
missed-detection statistic.  From \SI{20}{\decibel} upward the typical
frame is well behaved.  At \SI{30}{\decibel}, range RMSE is
\SI{2.68}{\metre} and MAE is \SI{2.69}{\metre} while IQR is
\SI{0.27}{\metre}: a quarter-bin \emph{bias}, not thermal scatter.
The CRLB at that point is $\SI{0.28}{\metre}$ /
$\SI{0.13}{\metre\per\second}$.  The estimator remains a factor of
$\approx 9.5$ / $8.8$ above it.

\subsection{Blockage}

\begin{figure}[H]
\centering
\includegraphics[width=0.92\linewidth]{fig6_blockage_off_vs_on.png}
\caption{Communication BER (left) and range RMSE (right) with blockage
off versus on ($p=0.15$, extra \SI{20}{\decibel} on both links).}
\label{fig:blk}
\end{figure}

Enabling blockage raises the \SI{30}{\decibel} BER from $0.0551$ to
$0.0795$ ($\times 1.44$) and lifts range RMSE from
\SI{2.68}{\metre} to \SI{10.93}{\metre}.  Range MAE stays
$\approx\SI{2.71}{\metre}$: the extra RMSE is almost entirely
blocked-frame outliers.

\subsection{Adaptive ridge}

\begin{figure}[H]
\centering
\includegraphics[width=0.88\linewidth]{fig7_adaptive_ridge.png}
\caption{BER versus SNR for a fixed ridge $\lambda=0.10$ (solid) versus
the Doppler-spread polynomial (dashed), at \SI{60}{\kilo\metre\per\hour}
and \SI{120}{\kilo\metre\per\hour}.  $300$ frames/SNR.}
\label{fig:adp}
\end{figure}

At \SI{30}{\decibel} the $300$-trial BERs are
\begin{center}
\begin{tabular}{@{}lrr@{}}
\toprule
 & Fixed $\lambda{=}0.10$ & Adaptive polynomial \\
\midrule
\SI{60}{\kilo\metre\per\hour}  & $0.0324$ & $0.0508$ \\
\SI{120}{\kilo\metre\per\hour} & $0.0551$ & $0.0616$ \\
\bottomrule
\end{tabular}
\end{center}
The polynomial over-regularizes.  Fixed $\lambda=0.10$ is the better
default for this campaign.  A learned selector over
$(\sigma_\nu,\mathrm{SNR},v)$ is implemented but was not trained or
enabled here, so Figure~\ref{fig:adp} is still the polynomial negative
result.  Lowering relative speed from $120$ to
\SI{60}{\kilo\metre\per\hour} cuts the uncoded floor from $0.055$ to
$0.032$.

%==============================================================================
\section{Phase 2: Empirical DeepSense Validation}
\label{sec:phase2}

\subsection{Why two highway scenarios}

DeepSense~6G is a real mmWave V2X measurement campaign collected around
Tempe, Arizona.  This project does not replay the raw I/Q.  It takes
the kinematic part a radar would see --- two GPS receivers --- and asks
whether the OTFS-ISAC PHY tracks those ranges and relative speeds.

\begin{center}
\begin{tabular}{@{}llll@{}}
\toprule
ID & MAT file (on this machine) & Figure stems & Character \\
\midrule
36 & \texttt{scenario 36/part 1/scenario36.mat} (in-repo) &
     fig4, fig8 & close-following then separating \\
38 & \texttt{scenario 38/scenario38.mat} (in-repo) &
     fig5, fig9 & \SI{70}{\metre}$\to$\SI{10}{\metre} close \\
\bottomrule
\end{tabular}
\end{center}

\subsection{Kinematics extracted from the MAT files}

Range is haversine.  Relative velocity is $v[n]=\Delta R[n]/\Delta t[n]$
after parsing \texttt{HH-MM-SS.ffffff} clock strings and unwrapping
midnight.  Frames with $R\le\SI{5}{\metre}$ or
$|v|\ge\SI{41}{\metre\per\second}$ are dropped.

\paragraph{Scenario 36.}
24\,799 frames loaded, 24\,699 kept.  The first 500 valid frames used
in Phase~2 are a close-following segment starting near \SI{8}{\metre}.
Measured \texttt{unit1\_pwr1\_max-pwr} (linear) has median $2.42{\times}10^{-4}$;
the relative extra-loss span on those 500 frames is
$-15.5$ to $+1.7$\,dB.

\paragraph{Scenario 38.}
35\,999 frames loaded, 35\,390 kept.  The first 500 valid frames start
near \SI{67}{\metre} and close.
Measured beam power median $5.40{\times}10^{-4}$; extra-loss span
$-6.7$ to $+1.0$\,dB.

\subsection{Two power modes}

\begin{description}[style=nextline,leftmargin=1.4em]
  \item[\texttt{fixed\_snr} (default)]
        $P_{\mathrm{tx}}$ is re-solved every frame so that mean
        communication SNR stays \SI{20}{\decibel}.
  \item[\texttt{fixed\_ptx}]
        $P_{\mathrm{tx}}$ is frozen at the value that yields
        \SI{20}{\decibel} at the scenario's \emph{median} GPS range.
        Both SNRs then follow $R(t)$.
\end{description}

\subsection{Scenario 36 tracking}

\begin{figure}[H]
\centering
\includegraphics[width=0.92\linewidth]{fig4_empirical_tracking_scenario36.png}
\caption{Phase~2 tracking on DeepSense Scenario~36 (first 500 valid GPS
frames), \texttt{fixed\_snr} at \SI{20}{\decibel}.  Black dashed: GPS.
Open circles: raw OTFS.  Solid blue: constant-velocity Kalman filter
with $R$ taken from Phase-1 \emph{MAE} at \SI{20}{\decibel}
(\SI{2.72}{\metre}, \SI{1.20}{\metre\per\second}), not RMSE.
ULA steering and measured beam power are on.}
\label{fig:s36}
\end{figure}

\begin{center}
\begin{tabular}{@{}lrrrr@{}}
\toprule
S36 & Range RMSE (m) & & Velocity RMSE (m/s) & \\
 & raw & Kalman & raw & Kalman \\
\midrule
\texttt{fixed\_snr} & $1.814$ & $1.394$ & $0.737$ & $1.015$ \\
\texttt{fixed\_ptx} & $11.919$ & $2.950$ & $7.268$ & $2.290$ \\
\bottomrule
\end{tabular}
\end{center}

Under \texttt{fixed\_snr} the raw OTFS peaks already hug the GPS range.
Switching Kalman $R$ from RMSE to MAE now \emph{helps} range
($1.814\to 1.394$\,\si{\metre}) and no longer inflates velocity as
badly ($0.737\to 1.015$\,m/s, previously $0.74\to 1.56$).
Under \texttt{fixed\_ptx}, measured beam-power fading plus range-dependent
SNR make raw ranging worse ($11.92$\,\si{\metre}); Kalman still cuts it
to $2.95$\,\si{\metre} and velocity RMSE from $7.27$ to
$2.29$\,\si{\metre\per\second}.

\subsection{Scenario 38 tracking}

\begin{figure}[H]
\centering
\includegraphics[width=0.92\linewidth]{fig5_empirical_tracking_scenario38.png}
\caption{Phase~2 tracking on DeepSense Scenario~38 (first 500 valid GPS
frames), \texttt{fixed\_snr}.  Same marker convention as
Figure~\ref{fig:s36}.}
\label{fig:s38}
\end{figure}

\begin{center}
\begin{tabular}{@{}lrrrr@{}}
\toprule
S38 & Range RMSE (m) & & Velocity RMSE (m/s) & \\
 & raw & Kalman & raw & Kalman \\
\midrule
\texttt{fixed\_snr} & $3.933$ & $2.704$ & $3.122$ & $2.051$ \\
\texttt{fixed\_ptx} & $7.992$ & $3.068$ & $4.575$ & $2.265$ \\
\bottomrule
\end{tabular}
\end{center}

Range starts near \SI{67}{\metre} and closes toward \SI{20}{\metre}.
Kalman reduces both range and velocity RMSE in both power modes
(MAE $R$, ULA, measured pwr).  Frozen $P_{\mathrm{tx}}$ on this longer
geometry is $1.45{\times}10^{-4}$\,W.

\subsection{SNR along the trajectory}

\begin{figure}[H]
\centering
\includegraphics[width=0.92\linewidth]{fig8_snr_timeseries_scenario36.png}
\caption{Realised communication and radar SNR versus frame index on
Scenario~36 with $P_{\mathrm{tx}}$ frozen at the median-range 20\,dB
point (\SI{11.0}{\metre} $\to$ $P_{\mathrm{tx}}\approx\SI{6.4}{\micro\watt}$).}
\label{fig:snr36}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[width=0.92\linewidth]{fig9_snr_timeseries_scenario38.png}
\caption{Same as Figure~\ref{fig:snr36} for Scenario~38.  Frozen
$P_{\mathrm{tx}}$ corresponds to 20\,dB at the median range
\SI{48.3}{\metre}.}
\label{fig:snr38}
\end{figure}

Phase~2 is a kinematics-in-the-loop PHY.  It is \textbf{not} a replay
of DeepSense I/Q.  The multipath shape is still TDL-D; the target
state, the relative beam power, and (in \texttt{fixed\_ptx} mode) the
resulting SNRs come from the MAT file.

%==============================================================================
\section{Phase 3: GPS-Predictive DFRC}
\label{sec:phase3}

This is the new contribution relative to the original OTFS-ISAC PHY.
The transmitter no longer waits for a delayed Doppler estimate.  It
predicts $v_{\mathrm{rel}}$ from GPS history and pre-rotates the
waveform with branch-matched ramps.  The radar estimator adds the
known ramp back (Eq.~\eqref{eq:resr} correction).

\subsection{Architecture}

\begin{figure}[H]
\centering
\includegraphics[width=0.98\linewidth]{fig10_predictive_dfrc_architecture.png}
\caption{GPS-enhanced predictive DFRC pipeline implemented in
\texttt{src/gps\_predictor.py}, \texttt{src/channel.py}
(\texttt{apply\_with\_split\_precomp}) and
\texttt{src/predictive\_simulation.py}.  History never uses the current
frame's true Doppler.  The radar estimator adds the known ramp back.}
\label{fig:arch}
\end{figure}

The six blocks in Figure~\ref{fig:arch} match the code path:

\begin{enumerate}[leftmargin=1.6em]
  \item GPS trajectory history --- HDF5 table from
        \texttt{gps\_aggregator.py};
  \item Kalman predictor --- \texttt{GPSVelocityPredictor.predict\_horizon};
  \item Doppler pre-compensation ---
        \texttt{apply\_with\_split\_precomp} (default) or
        \texttt{apply\_with\_precomp};
  \item OTFS-DFRC transmitter --- existing \texttt{OTFSModulator};
  \item mmWave V2V channel --- existing two-receiver
        \texttt{HighMobilityChannel};
  \item residual radar / comm receiver ---
        \texttt{estimate\_radar\_parameters} with
        \texttt{doppler\_offset\_hz} equal to $2\fDhat$ (split) or
        $\fDhat$ (shared).
\end{enumerate}

\subsection{Aggregated GPS trajectories}

\begin{figure}[H]
\centering
\includegraphics[width=0.98\linewidth]{fig11_gps_trajectory_heatmap.png}
\caption{Paired unit-1 / unit-2 GPS paths used as the Phase~3 mobility
ground truth.  Left: Scenario~36 (urban Tempe, 21\,661 paired samples
after nearest-timestamp matching).  Right: Scenario~38 (tighter
highway loop).  Colour encodes $|v_{\mathrm{rel}}|$.}
\label{fig:gpsheat}
\end{figure}

These are not synthetic random walks.  They are the same DeepSense
campaign used in Phase~2, now consumed from the raw per-sample text
logs rather than only the MAT kinematics table.

\subsection{BER: reactive baseline versus GPS-predictive}

\begin{figure}[H]
\centering
\includegraphics[width=0.88\linewidth]{fig12_predictive_ber_vs_snr.png}
\caption{Uncoded 16-QAM BER versus mean communication SNR on the first
100 frames of Scenario~36.  Dashed circles: reactive OTFS-DFRC (no
pre-compensation).  Solid squares: GPS-predictive pre-compensation.
Both paths share the same modulator, TDL-D channel, and equalizer.}
\label{fig:predber}
\end{figure}

Figure~\ref{fig:predber} is not a 5\,dB waterfall.  On this 100-frame
urban snippet the two curves stay in the same decade: they interleave
between \SI{10}{\decibel} and \SI{20}{\decibel}, and the proposed path
is slightly lower at \SI{25}{\decibel}--\SI{30}{\decibel}.  That is the
honest result of one-way residual Doppler
$\nu_{\mathrm{c}}^{\mathrm{res}}=\fD-\fDhat$ on top of an OTFS equalizer
that already copes with $f_d T\approx 0.05$.  GPS pre-compensation is a
small additional lever, not a replacement for OTFS.

\subsection{Radar RMSE versus relative velocity}

\begin{figure}[H]
\centering
\includegraphics[width=0.88\linewidth]{fig13_radar_rmse_vs_relative_velocity.png}
\caption{Absolute range error versus $|v_{\mathrm{rel}}|$ on the combined
220-frame replays of Scenarios~36 and~38 at \SI{20}{\decibel}, after
the Eq.~\eqref{eq:resr} split-ramp correction.
Dashed: reactive baseline.  Solid: GPS-predictive path.  Most frames
of both methods sit below \SI{5}{\metre}; outliers dominate RMSE.}
\label{fig:predrmse}
\end{figure}

\begin{table}[H]
\centering
\caption{Phase~3 trajectory replay at \SI{20}{\decibel} mean comm SNR
(220 requested frames/scenario, 3-frame causal warmup, split ramps
with radar Doppler add-back).  Prediction RMSE is
$\|\hat{v}-v_{\mathrm{GPS}}\|_2$ on evaluated frames.
IMM is \texttt{run\_predictive\_replay\_regime\_aware}.}
\label{tab:phase3}
\begin{tabular}{@{}lrrrr@{}}
\toprule
Scenario / predictor & Baseline range (m) & Proposed range (m) &
Pred.\ RMSE (m/s) \\
\midrule
36 / CV Kalman & $1.662$ & $1.666$ & $0.757$ \\
38 / CV Kalman & $4.192$ & $4.589$ & $0.749$ \\
36 / IMM+gating & --- & $1.674$ & $0.435$ \\
38 / IMM+gating & --- & $4.262$ & $0.521$ \\
\bottomrule
\end{tabular}
\end{table}

Table~\ref{tab:phase3} is the central experimental fact of Phase~3
after the Eq.~\eqref{eq:resr} fix and the causal-warmup correction.
The Kalman forecast is still good
($\approx\SI{0.75}{\metre\per\second}$ on both traces).  On the easy
close-following Scenario~36, ranging is essentially tied
($1.662$ vs $1.666$\,\si{\metre}).  On Scenario~38 the proposed path is
slightly worse ($4.192\to 4.589$\,\si{\metre}) --- not a sensing
miracle and not the old $4.10\to 6.11$\,\si{\metre} estimator bug.
The correct claim is:
\textbf{GPS prediction of $v_{\mathrm{rel}}$ is accurate; Doppler
pre-compensation alone does not unlock large OTFS BER/RMSE gains on
these traces.}

A two-model IMM with uncertainty gating
(\texttt{run\_predictive\_replay\_regime\_aware}) \emph{is} in this
\texttt{main.py} campaign (Figures~15--16).  On these highway traces it
improves the \emph{forecast} ($0.757\to 0.435$\,m/s on Scenario~36,
$0.749\to 0.521$\,m/s on Scenario~38) without a large ranging change
($1.674$ and $4.262$\,\si{\metre}).  The synthetic cruise--brake unit
test in \texttt{verification/verify\_imm.py} remains the more dramatic
demo ($15.85\to 3.50$\,m/s) because Arizona Scenarios~36/38 are mostly
near-constant speed.

\subsection{Prediction accuracy}

\begin{figure}[H]
\centering
\includegraphics[width=0.92\linewidth]{fig14_prediction_accuracy.png}
\caption{Causal velocity residual
$\hat{v}_{\mathrm{rel}}-v_{\mathrm{GPS}}$ along the 220-frame
replays.  The current \texttt{main.py} overlays CV Kalman (Scenarios~36
and~38) and the IMM traces on the same axes.  Dashed line: zero error.
CV RMSE stays $\approx\SI{0.75}{\metre\per\second}$; IMM is lower
($0.43$ / $0.52$\,\si{\metre\per\second}).  Remaining CV excursions
coincide with acceleration the constant-velocity model cannot see.}
\label{fig:predacc}
\end{figure}

Figure~\ref{fig:predacc} is the figure that supports the architecture.
The predictor is causal, uses only past GPS, and keeps RMSE below
\SI{0.76}{\metre\per\second}.  At $f_c=\SI{28}{\giga\hertz}$ that is a
one-way Doppler forecast error of
\begin{equation}
  \Delta\fD
  =
  \frac{f_c}{c}\,
  \Delta v
  \approx
  \SI{70}{\hertz},
\end{equation}
well under one OTFS Doppler bin ($\Delta\nu\approx\SI{839}{\hertz}$).
The GPS block does what the title promises.  After matching the radar
conversion to the ramp, Scenario~38 ranging is no longer broken by a
known bias.  Remaining centimetre-level RMSE is still a peak-interpolator
/ CRLB-gap problem (Phase~1), not a GPS problem.

\subsection{IMM ranging and gating}

\begin{figure}[H]
\centering
\includegraphics[width=0.88\linewidth]{fig15_imm_radar_rmse_vs_relative_velocity.png}
\caption{Same ranging-versus-speed plot as Figure~\ref{fig:predrmse},
but for the IMM+gating proposed path on Scenarios~36 and~38.
Ranging stays in the same metre-class as the CV split-ramp campaign.}
\label{fig:immrmse}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[width=0.88\linewidth]{fig16_imm_gating_weight.png}
\caption{Per-frame IMM uncertainty-gating blend weight
(1 = full GPS pre-compensation, 0 = reactive fallback) on the two
scenarios.  On these mostly-cruise traces the weight stays high:
the filter is confident, so gating rarely backs off.}
\label{fig:immgate}
\end{figure}

%==============================================================================
\section{Results in One Place}
\label{sec:results}

\subsection{Identity / software correctness}

OTFS round-trip MSE without a channel is $2.04{\times}10^{-31}$.
Transforms are unitary.  Phase~3 GPS aggregation produced 21\,661
paired Scenario~36 rows via nearest-timestamp matching.

\subsection{Communication (Phase 1)}

\begin{itemize}[leftmargin=1.4em]
  \item Uncoded 16-QAM over one-way TDL-D, UMi $R^{-2}$,
        $\sigma_{\mathrm{SF}}=\SI{4}{\decibel}$.
        $300$ frames, $14.9$ million bits per SNR point.
  \item OTFS iterative BER $0.0551$ at \SI{30}{\decibel};
        linear MMSE $0.0544$.
        OFDM without ICI cancellation floors at $0.253$.
  \item Blockage $p=0.15$ raises the 30\,dB BER from $0.0551$ to
        $0.0795$.  Adaptive ridge is worse than fixed $\lambda=0.10$.
\end{itemize}

\subsection{Radar (Phase 1)}

\begin{itemize}[leftmargin=1.4em]
  \item Mean radar SNR is \SI{25.5}{\decibel} below mean communication
        SNR at \SI{45}{\metre}.
  \item At \SI{30}{\decibel}, range RMSE is \SI{2.68}{\metre} with IQR
        \SI{0.27}{\metre}: a quarter-bin bias.
  \item CRLB at 30\,dB is $\SI{0.28}{\metre}$ /
        \SI{0.13}{\metre\per\second}; the estimator remains a factor
        of $\approx 9.5$ / $8.8$ above it.
\end{itemize}

\subsection{Empirical tracking (Phase 2)}

\begin{itemize}[leftmargin=1.4em]
  \item Scenario~36 \texttt{fixed\_snr}: raw range RMSE \SI{1.814}{\metre},
        Kalman \SI{1.394}{\metre} (velocity $0.737\to 1.015$\,m/s).
  \item Scenario~36 \texttt{fixed\_ptx}: Kalman cuts range RMSE
        \SI{11.92}{\metre}$\to$\SI{2.95}{\metre}.
  \item Scenario~38 \texttt{fixed\_snr}: raw \SI{3.933}{\metre},
        Kalman \SI{2.704}{\metre}; \texttt{fixed\_ptx}
        $7.99\to 3.07$\,m.
  \item Kalman $R$ is Phase-1 MAE ($2.72$\,m, $1.20$\,m/s).  ULA and
        measured \texttt{unit1\_pwr1\_max-pwr} are on.
\end{itemize}

\subsection{GPS-predictive DFRC (Phase 3)}

\begin{itemize}[leftmargin=1.4em]
  \item Prediction RMSE $\approx\SI{0.75}{\metre\per\second}$ on both
        scenarios ($\Delta\fD\approx\SI{70}{\hertz}$).
  \item Split ramps + estimator add-back; causal warmup.
  \item Scenario~36 ranging is tied ($1.662$ vs $1.666$\,\si{\metre}).
  \item Scenario~38 ranging is $4.192\to 4.589$\,\si{\metre}.
  \item IMM+gating forecast RMSE $0.435$ / $0.521$\,m/s; ranging
        $1.674$ / $4.262$\,m (Figures~15--16).
\end{itemize}

\subsection{Proactive control (Phase 4)}

\begin{itemize}[leftmargin=1.4em]
  \item Train 36 / test 38, $N{=}32$, honest lag-1 power.
  \item C1 boresight: BER $0.50$, AF $-31.6$\,dB --- beams matter.
  \item C2 lag-1: BER $3.95{\times}10^{-3}$, AF $0.0$\,dB --- already aligned.
  \item C3 Doppler-only $\approx$ C2.
  \item C4/C5 GRU beam: BER $0.431$, AF $-12.7$\,dB --- worse pointer than lag-1.
\end{itemize}

\subsection{What the figures are for, scientifically}

\begin{description}[style=nextline,leftmargin=1.4em]
  \item[Figure~\ref{fig:dd}]
        Existence proof that a DD impulse images the two-way self-echo.
  \item[Figure~\ref{fig:ber}]
        Communication capability of the dual-functional waveform, with
        an OFDM control that isolates Doppler ICI.
  \item[Figure~\ref{fig:rmse}]
        Sensing capability of the same waveform, with a CRLB so the
        gap is visible.
  \item[Figure~\ref{fig:blk}]
        Honesty under mmWave blockage.
  \item[Figure~\ref{fig:adp}]
        A causal adaptive receiver parameter --- and the negative
        result that it over-regularizes.
  \item[Figures~\ref{fig:s36}--\ref{fig:s38}]
        Transfer of the sensing chain onto Arizona GPS.
  \item[Figures~\ref{fig:snr36}--\ref{fig:snr38}]
        What a fixed-EIRP radio actually experiences over a real
        trajectory.
  \item[Figure~\ref{fig:arch}]
        The proactive architecture.
  \item[Figure~\ref{fig:gpsheat}]
        Proof that Phase~3 uses real paired GPS, not a cartoon path.
  \item[Figure~\ref{fig:predber}]
        Communication effect of one-way pre-compensation: modest, not
        miraculous.
  \item[Figure~\ref{fig:predrmse}]
        Sensing effect of split-ramp pre-compensation after the
        Eq.~\eqref{eq:resr} add-back: Scenario~38 no longer collapses.
  \item[Figure~\ref{fig:predacc}]
        The GPS predictor works; IMM residuals are overlaid.
  \item[Figure~\ref{fig:immrmse}]
        IMM ranging is not a sensing miracle either --- same metre class.
  \item[Figure~\ref{fig:immgate}]
        On cruise-like Arizona traces the gate stays open.
  \item[Figure~\ref{fig:beamgain}]
        Lag-1 already matches a genie pointer; hybrid recovers the AF
        the from-scratch GRU loses.
  \item[Figure~\ref{fig:unifiedber}]
        C2/C3 vs C4/C5: beam error dominates Doppler for raw GRU;
        hybrid C5 undercuts C2.
  \item[Figure~\ref{fig:ablation}]
        The five-way table at 20\,dB (GRU / linear / hybrid).
  \item[Figure~\ref{fig:azerr}]
        Azimuth residual: lag-1 near zero; hybrid $\approx$ lag-1;
        raw GRU $\approx 1.6^\circ$.
\end{description}

%==============================================================================
\section{Limitations, Caveats, and What the Code Does Not Claim}
\label{sec:limits}

\begin{enumerate}[leftmargin=1.6em]
  \item \textbf{Uncoded PHY.}
        BER floors are not IEEE~802.11bd / NR-V2X packet-error rates.
  \item \textbf{Ideal full-duplex sensing by default.}
        Set \texttt{si\_cancellation\_db} for a finite residual.
  \item \textbf{Split ramps still do not beat the reactive ranger
        by a large margin.}
        After the add-back, Scenario~38 proposed RMSE is
        $4.589$ versus $4.192$\,\si{\metre} baseline.  Remaining error is
        interpolator bias / outliers (Phase~1 IQR versus RMSE).
  \item \textbf{Learned ridge and radar bias calibration are opt-in.}
        This campaign used the polynomial ridge (Figure~\ref{fig:adp})
        and no \texttt{radar\_bias\_model\_path}.  Both modules exist
        but were not trained against a full Monte Carlo here.
  \item \textbf{IMM is now a Phase~3 ablation, not a replacement.}
        Figures~13--14 remain the CV split-ramp campaign;
        Figures~15--16 are the IMM + gating replay on the same traces.
  \item \textbf{Damped PIC is not MPA.}
        It does not improve on linear MMSE at $f_d T \approx 0.05$.
  \item \textbf{TDL-D is not Arizona multipath.}
        Phases~2 and~3 swap kinematics, not the power-delay profile.
  \item \textbf{Beams are an 8-element ULA in Phases~2--3}
        (\texttt{use\_array\_factor=True}), steered to the previous-frame
        GPS azimuth.  Phase~1 SNR sweeps keep scalar $G_t=G_r=\SI{15}{\dBi}$.
        Phase~4 uses $N{=}32$.
  \item \textbf{The from-scratch paper GRU (36+38$\to$39) still trails
        lag-1 beam; the hybrid residual CTR+GRU does not.}
        After unit-circle azimuth encoding, raw-GRU C4 AF is
        $-3.44$\,dB (online az \SI{1.64}{\degree}).  Hybrid C4 AF is
        $-0.02$\,dB (az \SI{0.13}{\degree}), tying lag-1 BER; hybrid C5
        BER $3.05{\times}10^{-2}$ undercuts C2.  Urban-only 38$\to$39
        nearly ties lag-1 for the raw GRU --- a domain-mix effect that
        the residual formulation largely removes.
  \item \textbf{Kalman $R$ (Phase~2) uses Phase-1 MAE}, not RMSE,
        so a few interpolator outliers no longer over-smooth the track.
  \item \textbf{GPS velocity is a derivative of haversine range},
        not a Doppler radar nor an INS.
  \item \textbf{CRLB} is a single-tone AWGN bound; it is a reference.
  \item \textbf{This report does not claim a 5\,dB BER gain or a
        60\,\% radar RMSE reduction.}
        Those numbers were a design target.  The measured Phase~3
        outcome is a working predictor and ranging that matches the
        reactive baseline.  The measured Phase~4 outcome is that lag-1
        beam (C2) already aligns the array, a from-scratch GRU does not
        improve on it, and a residual CTR+GRU hybrid recovers that AF
        (C4 ties C2; C5 undercuts C2 on BER).
\end{enumerate}

%==============================================================================
\section{Phase 4: Predictive Spatial-Temporal Control}
\label{sec:phase4}

Phase~3 showed that Doppler pre-compensation alone is a small increment
on an OTFS waveform that already handles high mobility.  The remaining
hypothesis at \SI{28}{\giga\hertz} is \emph{beam misalignment}: steer
to $\theta[i-1]$ while the partner is at $\theta[i]$.  Phase~4 tests
that hypothesis with a horizon-conditioned causal GRU
(\texttt{src/ml\_predictor.py}) that maps a 30-sample GPS window
$[R,v,\sin\theta,\cos\theta,\Delta v]$ plus an explicit horizon scalar
onto $(\hat R,\hat v,\widehat{\sin\theta},\widehat{\cos\theta})$
(wrapped $\hat\theta=\mathrm{atan2}$ only at the TX actuator), a linear
constant-turn-rate baseline, and a hybrid residual CTR+GRU
(\texttt{src/hybrid\_predictor.py}).
\texttt{HighMobilityChannel.realize} still uses true kinematics.
\texttt{apply\_with\_unified\_precomp} only sets steer, $P_{\mathrm{tx}}$
and the Doppler ramps.

\paragraph{Protocol.}
Default paper split: train on Scenarios~36+38, evaluate on unseen urban
Scenario~39.  Sanity: train 36 / test 38 after the horizon fix.
Highway check: train 36 / test 37.  Companion ablations: single-horizon
$H{=}1$ train (36+38$\to$39), urban-only train (38$\to$39), and hybrid
residual CTR+GRU (36+38$\to$39).
Prediction horizon is
\SI{100}{\milli\second} (one GPS sample).  Reactive $P_{\mathrm{tx}}$
is sized from lag-1 range.  Predictive $P_{\mathrm{tx}}$ uses $\hat R$.
The ULA has $N{=}32$ elements (Phases~2--3 keep $N{=}8$).
Replay is causal (history window of 30 GPS samples before the first
scored frame).  Scenario~39 multi-seed results (3 seeds, bootstrap CIs)
are written by \texttt{scripts/run\_phase4\_campaign.py}; the single-seed
\texttt{main.py} Phase~4 path evaluates the same held-out Scenario~39.

\paragraph{Why Scenario~39.}
Scenarios~36/37 are long highway drives (mostly straight, high speed);
38/39 are urban.  Figure~\ref{fig:azrate} compares $|d\theta/dt|$.
In this dump Scenario~38 has the highest p90 turn rate; Scenario~39 is
not automatically harder, which is itself useful evidence against
cherry-picking a single drive.

\paragraph{Headline result (Table~\ref{tab:phase4}).}
Table~\ref{tab:phase4} is the 22~August~2026 multi-seed campaign on
held-out Scenario~39 after the unit-circle azimuth encoding fix and
the hybrid residual CTR+GRU controller.  Offline windows
(train 36+38 $\to$ test 39): raw GRU range RMSE \SI{1.22}{\metre},
velocity \SI{2.14}{\metre\per\second}, azimuth \SI{4.23}{\degree};
hybrid residual offline range \SI{1.13}{\metre}, azimuth
\SI{3.68}{\degree} (linear-only offline az \SI{3.68}{\degree}).

\begin{table}[H]
\centering
\caption{Phase~4 control ablation at \SI{20}{\decibel} on held-out
Scenario~39 ($N{=}32$ ULA; mean $\pm$ std over seeds
2026--2028, 60 frames/seed after warmup).  Predictors: from-scratch
sin/cos GRU, linear CTR, and hybrid residual CTR+GRU.
Azimuth RMSE is the online predictor forecast error when the
controller steers; reactive rows omit it.  Mean AF is
one-way $10\log_{10}|AF|^2$.}
\label{tab:phase4}
\begin{tabular}{@{}llrrrr@{}}
\toprule
Mode & Pred. & BER & Range RMSE (m) & Az RMSE (deg) & Mean AF (dB) \\
\midrule
C1 reactive, boresight & --- & $0.081\pm0.003$ & $8.85$ & --- & $-2.03$ \\
C2 reactive beam+power & lag-1 & $0.0361\pm0.0014$ & $2.15$ & --- & $-0.03$ \\
C3 predictive Doppler & GRU & $0.0293\pm0.0017$ & $3.40$ & --- & $-0.03$ \\
C4 predictive beam+power & GRU & $0.113\pm0.001$ & $13.2$ & $1.64$ & $-3.44$ \\
C5 unified & GRU & $0.108\pm0.002$ & $15.0$ & $1.64$ & $-3.44$ \\
C3 predictive Doppler & linear & $0.0424\pm0.0032$ & $2.11$ & $0.18$ & $-0.28$ \\
C4 predictive beam+power & linear & $0.0394\pm0.0026$ & $2.07$ & $0.18$ & $-0.04$ \\
C5 unified & linear & $0.0404\pm0.0027$ & $2.10$ & $0.18$ & $-0.04$ \\
C3 predictive Doppler & hybrid & $0.0304\pm0.0018$ & $3.41$ & $0.13$ & $-0.03$ \\
C4 predictive beam+power & hybrid & $0.0361\pm0.0014$ & $2.15$ & $0.13$ & $-0.02$ \\
C5 unified & hybrid & $0.0305\pm0.0018$ & $3.40$ & $0.13$ & $-0.02$ \\
\bottomrule
\end{tabular}
\end{table}

\paragraph{How to read Table~\ref{tab:phase4}.}
C2 shows that lag-1 GPS azimuth already points a 32-element ULA on this
urban snippet (AF $\approx 0$\,dB).  C3 with GRU Doppler is a small
polish on C2.  C4/C5 that \emph{steer} with the from-scratch GRU still
lose about \SI{3.4}{\decibel} of one-way AF relative to lag-1 (online
az RMSE \SI{1.64}{\degree}).  The linear CTR baseline matches lag-1.
The \textbf{hybrid} residual CTR+GRU
(\texttt{src/hybrid\_predictor.py}:
$\hat y=\mathrm{CTR}(h)+\mathrm{GRU}_{\mathrm{res}}(h)$)
recovers the array gain: C4 AF $-0.02$\,dB with online az RMSE
\SI{0.13}{\degree}, tying lag-1 BER, and C5 unified hybrid BER
$3.05{\times}10^{-2}$ undercuts C2.  That is the positive Phase~4
result: a residual correction on a strong kinematic baseline recovers
the AF that a from-scratch GRU loses on two-trajectory DeepSense data.
After the encoding fix, the 36$\to$38 sanity split shows C2 BER
$1.79{\times}10^{-3}$ and C4/C5 GRU AF $-0.37$\,dB --- the previous
$-19.8$\,dB sanity collapse was an angle-wrap artifact.

\paragraph{Single-horizon, urban-transfer, and hybrid ablations.}
Companion trains isolate the ``why'' of the from-scratch GRU gap.
Retraining on \emph{one} horizon only
(\texttt{horizon\_steps}=(1,), checkpoint \texttt{models/gps\_gru\_h1.pth})
\emph{worsens} held-out Scenario~39 offline azimuth RMSE from
\SI{4.23}{\degree} (multi-horizon) to \SI{23.3}{\degree}, and online
C4 AF from $-3.44$\,dB to $-4.56$\,dB (BER $0.117$).  Multi-horizon
capacity splitting is therefore not the failure mode.
Training urban-only (38$\to$39, \texttt{models/gps\_gru\_38to39.pth})
yields online C4 AF $-0.33$\,dB (BER $4.34{\times}10^{-2}$, az RMSE
\SI{0.54}{\degree}) --- nearly tied with lag-1.  The hybrid checkpoint
\texttt{models/gps\_gru\_hybrid.pth} on the same C2/C4 seed-0 slice
gives C4 AF $-0.02$\,dB and az RMSE \SI{0.13}{\degree}.  Mixing highway
Scenario~36 into a from-scratch paper GRU hurts urban Scenario~39;
anchoring the network to a CTR residual removes that inductive-bias
burden.

\paragraph{Historical pre-fix baseline (Table~\ref{tab:phase4old}).}
For completeness, Table~\ref{tab:phase4old} is the 19~August~2026
Scenario~38 run with the old one-step GRU that ignored
\texttt{horizon\_s} and a \SI{50}{\milli\second} config horizon.

\begin{table}[H]
\centering
\caption{Pre-horizon-fix Phase~4 ablation on Scenario~38
($N{=}32$, 120 frames, single seed) --- historical baseline only.}
\label{tab:phase4old}
\begin{tabular}{@{}lrrrr@{}}
\toprule
Mode & BER & Range RMSE (m) & Az RMSE (deg) & Mean AF (dB) \\
\midrule
C1 reactive, boresight & $0.500$ & $40.21$ & $14.37$ & $-31.57$ \\
C2 reactive beam+power (lag-1) & $3.95{\times}10^{-3}$ & $1.08$ & $14.37$ & $0.00$ \\
C3 predictive Doppler only & $4.06{\times}10^{-3}$ & $1.36$ & $14.37$ & $0.00$ \\
C4 predictive beam+power & $0.431$ & $40.11$ & $14.37$ & $-12.70$ \\
C5 unified (beam+power+Doppler) & $0.431$ & $40.11$ & $14.37$ & $-12.70$ \\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[H]
\centering
\includegraphics[width=0.88\linewidth]{fig17_predictive_beam_gain.png}
\caption{One-way array factor along held-out Scenario~39: lag-1
reactive steer, GRU / hybrid steer (C5), and a genie that points at the
true azimuth.}
\label{fig:beamgain}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[width=0.88\linewidth]{fig18_unified_ber_gain.png}
\caption{BER versus target SNR for C1--C5 on held-out Scenario~39
(GRU / hybrid controllers).}
\label{fig:unifiedber}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[width=0.92\linewidth]{fig19_ablation_table.png}
\caption{Ablation table emitted by the Phase~4 campaign (GRU, linear,
and hybrid rows).}
\label{fig:ablation}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[width=0.88\linewidth]{fig20_azimuth_prediction_error.png}
\caption{Wrapped azimuth error: lag-1, GRU (sin/cos encoding), linear
CTR, and hybrid residual CTR+GRU on Scenario~39.  Hybrid tracks lag-1;
raw GRU is closer than the pre-encoding $38^\circ$ RMSE but still trails
on AF.}
\label{fig:azerr}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[width=0.95\linewidth]{fig21_azimuth_rate_by_scenario.png}
\caption{Absolute azimuth rate $|d\theta/dt|$ histograms for DeepSense
Scenarios~36--39 (median and p90 marked).}
\label{fig:azrate}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[width=0.92\linewidth]{fig22_ber_af_vs_turn_rate.png}
\caption{Synthetic complement (not the headline claim): BER and mean AF
versus constant turn rate.  At $30^\circ$/s lag-1 AF drops to
$-1.8$\,dB while linear CTR stays near $-0.2$\,dB and undercuts lag-1 BER
($4.3{\times}10^{-2}$ vs $1.18{\times}10^{-1}$ for unified).
Range kinematics in the synthetic generator use a heuristic $0.05$ radial
scale (not true two-vehicle geometry); claim AF/BER vs turn rate only.}
\label{fig:synth}
\end{figure}

\subsection{Companion idealization sweeps}

\begin{figure}[H]
\centering
\includegraphics[width=0.92\linewidth]{fig23_si_sensitivity.png}
\caption{Self-interference residual sweep
$\mathrm{SI}\in\{\infty,80,60,40\}$\,dB (companion; headline Phase~1
remains ideal SI).}
\label{fig:si}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[width=0.72\linewidth]{fig24_coded_ber.png}
\caption{Uncoded versus Hamming $(7,4)$ coded BER (companion).}
\label{fig:fec}
\end{figure}

\begin{figure}[H]
\centering
\includegraphics[width=0.72\linewidth]{fig25_bias_calibration.png}
\caption{Radar range RMSE: uncorrected, bias-corrected
(\texttt{radar\_bias\_ridge.pkl}), and CRLB reference (companion;
headline Phase~1 stays uncorrected).}
\label{fig:bias}
\end{figure}

This is an \emph{informative} ISAC result on DeepSense: GPS-to-beam
prediction is the right problem (C1 vs C2), lag-1 already solves it on
these Arizona traces, a linear CTR baseline is honest and competitive,
and a from-scratch windowed GRU trained on 36+38 still does not beat
lag-1 on Scenario~39 even after unit-circle azimuth encoding removes
the circular-regression confound.  A residual CTR+GRU hybrid recovers
the AF (C4 ties lag-1 BER; C5 unified hybrid BER undercuts C2).
Urban-only 38$\to$39 nearly ties lag-1 for the raw GRU; single-horizon
retraining does not help.  That characterization---not a forced neural
win from scratch---is the contribution.

\section{How to Extend the Project}
\label{sec:extend}

Natural next steps a reviewer would still ask for:

\begin{enumerate}[leftmargin=1.6em]
  \item Train the learned ridge and rebuild Figure~\ref{fig:adp} as
        fixed vs polynomial vs GBR
        (\texttt{python -m scripts.train\_adaptive\_ridge}).
  \item A genuine sum-product / AMP OTFS equalizer.
  \item Discrete beam codebooks / longer feedback lag so lag-1 is
        no longer near-genie on Arizona highway GPS.
  \item Larger urban datasets with sustained turn rates above the
        synthetic crossover ($\approx 15$--$30^\circ$/s).
\end{enumerate}

OFDM, Kalman smoothing (now MAE $R$), CRLB, blockage, adaptive ridge,
ULA array factor, measured beam power, the split-link model, GPS
aggregation (Scenarios~36--39), causal Doppler prediction, the
Eq.~\eqref{eq:resr} add-back, split ramps, IMM ablation,
horizon-conditioned GRU + linear CTR + hybrid residual Phase~4,
synthetic turning severity, SI residual, Hamming FEC, dual radar-bias
calibrators, and the single-horizon / urban 38$\to$39 / hybrid GRU
diagnosis ablations are no longer on that list: they are in the tree and
in the 22~August~2026 full campaign
(\texttt{scripts/run\_full\_campaign.py}).

%==============================================================================
\section{Conclusions}
\label{sec:concl}

This project is a dual-functional mmWave V2V PHY study with a
GPS-predictive front end.  A single OTFS 16-QAM frame with a
centre-grid impulse pilot is shown, in physically dimensioned units, to

\begin{itemize}[leftmargin=1.4em]
  \item invert to itself (unitary OTFS);
  \item carry uncoded bits over a one-way 3GPP TDL-D channel whose SNR
        is a real UMi link budget, and to beat an OFDM control that
        sees the same channel without ICI cancellation
        ($0.055$ versus $0.253$ at \SI{30}{\decibel}, $300$ trials);
  \item image a two-way radar self-echo whose $R^{-4}$ budget sits
        $\approx\SI{25}{\decibel}$ below the communication link, with
        a quarter-bin high-SNR bias (\SI{2.68}{\metre} RMSE,
        \SI{0.27}{\metre} IQR) and an explicit CRLB gap
        (factor $\approx 9.5$);
  \item track two real DeepSense Arizona highway trajectories, with a
        Kalman smoother that uses Phase-1 MAE as measurement noise,
        plus a GPS-steered 8-element ULA and measured beam-sweep power;
  \item \textbf{predict} relative velocity from GPS history with CV RMSE
        $\approx\SI{0.75}{\metre\per\second}$ (IMM $0.43$ / $0.52$) and
        pre-compensate the OTFS waveform before the channel with
        branch-matched ramps, adding the known Doppler back at the radar
        estimator.  That is the architectural novelty.  Communication BER
        moves only modestly.  Two-way radar RMSE on Scenario~38 is no
        longer broken by a one-way/two-way conversion bug
        ($4.589$ versus $4.192$\,\si{\metre} baseline);
  \item \textbf{Phase~4 (measured, 22~Aug~2026, sin/cos + hybrid):} on
        held-out Scenario~39 a 32-element array still needs pointing, but
        lag-1 GPS azimuth already does it (C2 BER $3.61{\times}10^{-2}$,
        AF $-0.03$\,dB).  The from-scratch GRU pointer trails lag-1
        (C4 BER $0.113$, AF $-3.44$\,dB, online az RMSE
        \SI{1.64}{\degree}) after the unit-circle encoding fix removed
        the previous $38^\circ$ / $-13.6$\,dB collapse.  Linear CTR
        matches lag-1.  The hybrid residual CTR+GRU recovers AF
        (C4 BER $3.61{\times}10^{-2}$, AF $-0.02$\,dB, az
        \SI{0.13}{\degree}) and C5 unified hybrid BER
        $3.05{\times}10^{-2}$ undercuts C2 --- the positive DeepSense
        Phase~4 result.  Urban-only 38$\to$39 nearly ties lag-1 for the
        raw GRU; single-horizon retrain does not.
\end{itemize}

The remaining BER floor, the CRLB gap, the blockage RMSE tail, the
adaptive-ridge over-regularization, the fact that damped IC does not
beat linear MMSE here, and the fact that an accurate GPS forecast does
not by itself produce centimetre radar RMSE are the results.  They are
what a 28\,GHz, 15.36\,MHz, uncoded, two-receiver, GPS-predictive
ISAC PHY actually does.

%==============================================================================
\appendix
\section{Complete Parameter Dump}
\label{app:params}

Values below are produced by \texttt{SimConfig.summary()} at the
default design point $R=\SI{45}{\metre}$, $v=\SI{120}{\kilo\metre\per\hour}$.

\begin{center}
\begin{tabular}{@{}ll@{}}
\toprule
Quantity & Value \\
\midrule
Name & mmWave-V2V-OTFS-ISAC \\
Carrier & \SI{28.00}{\giga\hertz} \\
Bandwidth & \SI{15.360}{\mega\hertz} ($M{=}256$, $\Delta f{=}\SI{60}{\kilo\hertz}$) \\
OTFS grid & $256$ delay $\times$ $64$ Doppler \\
CP & 30 samples (\SI{1.95}{\micro\second}) \\
Frame duration & \SI{1.192}{\milli\second} \\
Target & \SI{45.0}{\metre} @ \SI{120}{\kilo\metre\per\hour}
         (\SI{33.33}{\metre\per\second}) \\
Comm one-way delay / Doppler & \SI{150.10}{\nano\second} ($2.306$ bins),
         \SI{3113}{\hertz} ($3.710$ bins) \\
Radar two-way delay / Doppler & \SI{300.21}{\nano\second} ($4.611$ bins),
         \SI{6227}{\hertz} ($7.420$ bins) \\
Range resolution & \SI{9.76}{\metre}/bin (sub-bin interpolation used) \\
Velocity resolution & \SI{4.49}{\metre\per\second}/bin \\
Delay spread DS & \SI{100}{\nano\second} (14 TDL-D taps on COMM) \\
UMi LOS PL & \SI{96.1}{\decibel} @ \SI{45}{\metre} \\
Shadow / blockage & $\sigma_{\mathrm{SF}}=\SI{4}{\decibel}$,
         blockage off ($p{=}0.15$, extra \SI{20}{\decibel}) \\
RCS, $G_t/G_r$ & \SI{50}{\metre\squared}, \SI{15}{\dBi}/\SI{15}{\dBi} \\
Noise & NF~\SI{7}{\decibel}, $T{=}\SI{290}{\kelvin}$,
        $N_0 f_s \approx \SI{3.08e-13}{\watt}$ \\
$P_{\mathrm{tx}}$ @ 20\,dB SNR & \SI{1.24e-4}{\watt},
  radar SNR \SI{-5.5}{\decibel} \\
Pilot & loc $(128,32)$, boost \SI{25}{\decibel},
        guard $\pm 40/\pm 24$ \\
CSI comm / radar & delay $0{\ldots}28$ / $\pm 11$;
        delay $0{\ldots}11$ / $\pm 16$ \\
GPS predictor & \SI{10}{\hertz} update, \SI{100}{\milli\second} horizon \\
Phase~3 pre-comp & split ramps; radar offset $2\fDhat$ \\
Equalizer & iterative on ($N{=}5$), $\lambda{=}0.10$,
            adaptive ridge on (polynomial mode) \\
Monte Carlo default & 300 frames $\times$ SNR $-10$ to $+30$\,dB \\
Empirical SNR / frames & \SI{20}{\decibel} / 500 per scenario (Phase~2) \\
Phase~3 replay / BER sweep & 220 frames (3 warmup); 100 frames S36 SNR sweep \\
Phase~4 GRU & horizon-conditioned 2-layer, hidden 64, window 30 \\
Phase~4 hybrid & residual CTR+GRU (\texttt{gps\_gru\_hybrid.pth}) \\
Phase~4 ULA / eval & $N{=}32$; train S36+S38 / test S39; GRU / CTR / hybrid \\
\bottomrule
\end{tabular}
\end{center}

\section{TDL-D Tap Table}
\label{app:tdl}

3GPP TR~38.901 Table~7.7.2-4 as hard-coded in \texttt{src/config.py}.
Communication delays in the simulator are
$\tau_i^{\mathrm{c}} = R/c + \delta_i\cdot\mathrm{DS}$ with
$\mathrm{DS}=\SI{100}{\nano\second}$.  The radar self-echo is a
separate single tap at $2R/c$ and is not in this table.

\begin{center}
\begin{tabular}{@{}rrrl@{}}
\toprule
Tap $i$ & $\delta_i$ (norm.) & Power (dB) & Role on the \emph{comm} link \\
\midrule
0  & 0.000  & $-0.2$  & LOS, one-way Doppler, K-factor \SI{13.3}{\decibel} \\
1  & 0.000  & $-13.5$ & co-located Rayleigh, same Doppler as tap 0 \\
2  & 0.035  & $-18.8$ & Jakes clutter, $\nu_{\max}=v f_c/c$ \\
3  & 0.612  & $-21.0$ & Jakes clutter \\
4  & 1.363  & $-22.8$ & Jakes clutter \\
5  & 1.405  & $-17.9$ & Jakes clutter \\
6  & 1.804  & $-20.1$ & Jakes clutter \\
7  & 2.596  & $-21.9$ & Jakes clutter \\
8  & 1.775  & $-22.9$ & Jakes clutter \\
9  & 4.042  & $-27.8$ & Jakes clutter \\
10 & 7.937  & $-23.6$ & Jakes clutter \\
11 & 9.424  & $-24.8$ & Jakes clutter \\
12 & 9.708  & $-30.0$ & Jakes clutter \\
13 & 12.525 & $-27.7$ & Jakes clutter \\
\bottomrule
\end{tabular}
\end{center}

\section{Key Source Locations}
\label{app:src}

\begin{center}
\begin{tabular}{@{}p{0.42\linewidth}p{0.50\linewidth}@{}}
\toprule
File / symbol & Responsibility \\
\midrule
\texttt{SimConfig} & every number in Appendix~\ref{app:params} \\
\texttt{isfft} / \texttt{sfft} & symplectic pair \\
\texttt{heisenberg} / \texttt{wigner} & OFDM+CP pair (shared with baseline) \\
\texttt{OTFSModulator.modulate} & DD resource map + waveform \\
\texttt{OFDMModulator} / \texttt{equalize\_ofdm} & Figure~\ref{fig:ber} dashed curve \\
\texttt{HighMobilityChannel.apply} & two-receiver fade, $k_BTF f_s$ \\
\texttt{apply\_with\_precomp} & shared one-way ramp then \texttt{apply} \\
\texttt{apply\_with\_split\_precomp} & branch-matched $-\fDhat$, $-2\fDhat$ \\
\texttt{estimate\_radar\_parameters} & $(\Rhat,\vhat)$ from $Y_{\mathrm{r}}$ + offset \\
\texttt{iterative\_dd\_equalize} & damped PIC \\
\texttt{crlb\_range\_velocity} & dashed lines on Figure~\ref{fig:rmse} \\
\texttt{ConstantVelocityKalmanFilter} & blue curves on Figures~\ref{fig:s36},~\ref{fig:s38} \\
\texttt{GPSAggregator} & Figure~\ref{fig:gpsheat}, HDF5 trajectories \\
\texttt{GPSVelocityPredictor} & Figure~\ref{fig:predacc}, $\fDhat$ \\
\texttt{IMMVelocityPredictor} & Figures~\ref{fig:predacc}--\ref{fig:immgate} \\
\texttt{run\_monte\_carlo} & Table~\ref{tab:mc}, Figures~\ref{fig:dd}--\ref{fig:rmse} \\
\texttt{run\_empirical\_validation} & Figures~\ref{fig:s36}--\ref{fig:snr38} \\
\texttt{run\_predictive\_replay} & Table~\ref{tab:phase3} CV rows, Figures~\ref{fig:predrmse},~\ref{fig:predacc} \\
\texttt{run\_predictive\_replay\_regime\_aware} & Table~\ref{tab:phase3} IMM rows, Figures~\ref{fig:immrmse},~\ref{fig:immgate} \\
\texttt{apply\_with\_unified\_precomp} & beam + $P_{\mathrm{tx}}$ + Doppler from forecast \\
\texttt{data\_generator} / \texttt{ml\_predictor} & GPS windows, GRU, \texttt{MLKinematicPredictor} \\
\texttt{hybrid\_predictor} & residual CTR+GRU, \texttt{HybridKinematicPredictor} \\
\texttt{run\_control\_replay} & Table~\ref{tab:phase4}, Figures~\ref{fig:beamgain}--\ref{fig:azerr} \\
\bottomrule
\end{tabular}
\end{center}

\section*{How to compile this report}

From the \texttt{docs/} directory, with a standard TeX Live / MiKTeX
installation.  Two passes resolve the table of contents.  The
\texttt{\_rebuild} jobname is the PDF this campaign ships:

\begin{lstlisting}[language=bash]
pdflatex -interaction=nonstopmode OTFS_V2V_ISAC_Technical_Report.tex
pdflatex -interaction=nonstopmode OTFS_V2V_ISAC_Technical_Report.tex
pdflatex -jobname=OTFS_V2V_ISAC_Technical_Report_rebuild -interaction=nonstopmode OTFS_V2V_ISAC_Technical_Report.tex
pdflatex -jobname=OTFS_V2V_ISAC_Technical_Report_rebuild -interaction=nonstopmode OTFS_V2V_ISAC_Technical_Report.tex
\end{lstlisting}
Figures are loaded from \texttt{../results/figures/} (fig1--fig25 from
the 22~August~2026 full campaign).

\end{document}
````

## File: models/gps_gru_36to38.json
````json
{
  "feature_mean": [
    64.1218939352151,
    0.16753041419837034,
    -0.08583310603555008,
    -0.07024702299290102,
    1.1649951245188677e-05
  ],
  "feature_std": [
    64.26017738969927,
    6.6384702078461295,
    0.8075247175471278,
    0.5793115433165299,
    9.901188116309974
  ],
  "hidden_size": 64,
  "n_layers": 2,
  "input_dim": 5,
  "target_dim": 4,
  "epochs": 25,
  "n_train": 64887,
  "horizon_conditioned": true,
  "horizon_ref_s": 0.1,
  "azimuth_encoding": "sincos",
  "cross_scenario": {
    "train36_test38": {
      "range_rmse_m": 4.455281565326789,
      "velocity_rmse_mps": 1.9903980321766785,
      "azimuth_rmse_deg": 8.69898720946457,
      "n": 86040.0
    }
  },
  "final_history": [
    {
      "epoch": 25.0,
      "loss": 226.49360266257457,
      "val_loss": 20.95064926147461,
      "val_mse_range": 18.844646453857422,
      "val_mse_vel": 1.9202154874801636,
      "val_mse_az_sincos": 0.020112281665205956,
      "val_unit_norm_penalty": 0.037838198244571686
    }
  ]
}
````

## File: models/gps_gru_38to39.json
````json
{
  "feature_mean": [
    28.801682192164144,
    0.022040598808781408,
    0.057525734091190564,
    0.006832431715000189,
    0.0002584325465289655
  ],
  "feature_std": [
    23.166763350787356,
    3.192106456426448,
    0.7367424024071656,
    0.6736874203141284,
    2.7780325586118266
  ],
  "hidden_size": 64,
  "n_layers": 2,
  "input_dim": 5,
  "target_dim": 4,
  "epochs": 25,
  "n_train": 86040,
  "horizon_conditioned": true,
  "horizon_ref_s": 0.1,
  "azimuth_encoding": "sincos",
  "cross_scenario": {
    "train38_test39": {
      "range_rmse_m": 2.552757559605118,
      "velocity_rmse_mps": 2.5118883827817324,
      "azimuth_rmse_deg": 12.66779021056923,
      "n": 50673.0
    },
    "train36plus38_test39": {
      "range_rmse_m": 1.2204085444220651,
      "velocity_rmse_mps": 2.1378626882448915,
      "azimuth_rmse_deg": 4.234522616012627,
      "n": 50673.0
    }
  },
  "final_history": [
    {
      "epoch": 25.0,
      "loss": 17.254367121603085,
      "val_loss": 8.749626159667969,
      "val_mse_range": 7.262842655181885,
      "val_mse_vel": 1.3015007972717285,
      "val_mse_az_sincos": 0.0024104940239340067,
      "val_unit_norm_penalty": 0.0038727489300072193
    }
  ]
}
````

## File: models/gps_gru_h1.json
````json
{
  "feature_mean": [
    43.98613550709813,
    0.08479634165880691,
    -0.004169270698612377,
    -0.026337268794150895,
    0.00014364166186597955
  ],
  "feature_std": [
    48.85570625792559,
    4.9759315066952805,
    0.771248658379049,
    0.6359752136702471,
    6.8222754295465835
  ],
  "hidden_size": 64,
  "n_layers": 2,
  "input_dim": 5,
  "target_dim": 4,
  "epochs": 25,
  "n_train": 50313,
  "horizon_conditioned": true,
  "horizon_ref_s": 0.1,
  "azimuth_encoding": "sincos",
  "cross_scenario": {
    "train36plus38_test39_h1": {
      "range_rmse_m": 4.248207459276598,
      "velocity_rmse_mps": 2.091567488026835,
      "azimuth_rmse_deg": 23.337642813243725,
      "n": 16893.0
    },
    "train36plus38_test39_multih": {
      "range_rmse_m": 1.2204085444220651,
      "velocity_rmse_mps": 2.1378626882448915,
      "azimuth_rmse_deg": 4.234522616012627,
      "n": 50673.0
    }
  },
  "horizon_steps": [
    1
  ],
  "final_history": [
    {
      "epoch": 25.0,
      "loss": 259.3641575266262,
      "val_loss": 12.205286979675293,
      "val_mse_range": 4.013415336608887,
      "val_mse_vel": 8.043838500976562,
      "val_mse_az_sincos": 0.014811709523200989,
      "val_unit_norm_penalty": 0.03103748708963394
    }
  ]
}
````

## File: models/gps_gru_hybrid.json
````json
{
  "feature_mean": [
    43.98665624826874,
    0.08459002767961242,
    -0.0041075393410256985,
    -0.026305804502762316,
    0.00015233501421085176
  ],
  "feature_std": [
    48.85718324898259,
    4.975983806017654,
    0.7712456795061023,
    0.6359805300585897,
    6.822493950757134
  ],
  "hidden_size": 64,
  "n_layers": 2,
  "input_dim": 5,
  "target_dim": 4,
  "epochs": 25,
  "n_train": 150927,
  "horizon_conditioned": true,
  "horizon_ref_s": 0.1,
  "azimuth_encoding": "sincos",
  "predictor_kind": "hybrid_residual_ctr",
  "rate_window": 5,
  "gps_dt_s": 0.1,
  "cross_scenario": {
    "train36plus38_test39_hybrid": {
      "hybrid_range_rmse_m": 1.1321186794178175,
      "hybrid_velocity_rmse_mps": 2.246354248421476,
      "hybrid_azimuth_rmse_deg": 3.6801453277372973,
      "linear_only_range_rmse_m": 1.3220828723353708,
      "linear_only_velocity_rmse_mps": 3.8630907444539346,
      "linear_only_azimuth_rmse_deg": 3.675287231179472,
      "n": 50673.0
    },
    "train36plus38_test39_multih": {
      "range_rmse_m": 1.2204085444220651,
      "velocity_rmse_mps": 2.1378626882448915,
      "azimuth_rmse_deg": 4.234522616012627,
      "n": 50673.0
    }
  },
  "final_history": [
    {
      "epoch": 25.0,
      "loss": 21.086096047546903,
      "val_loss": 10.682793617248535
    }
  ]
}
````

## File: models/gps_gru.json
````json
{
  "feature_mean": [
    43.98665624826874,
    0.08459002767961242,
    -0.0041075393410256985,
    -0.026305804502762316,
    0.00015233501421085176
  ],
  "feature_std": [
    48.85718324898259,
    4.975983806017654,
    0.7712456795061023,
    0.6359805300585897,
    6.822493950757134
  ],
  "hidden_size": 64,
  "n_layers": 2,
  "input_dim": 5,
  "target_dim": 4,
  "epochs": 25,
  "n_train": 150927,
  "horizon_conditioned": true,
  "horizon_ref_s": 0.1,
  "azimuth_encoding": "sincos",
  "cross_scenario": {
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
  },
  "final_history": [
    {
      "epoch": 25.0,
      "loss": 22.764051642660366,
      "val_loss": 8.594964981079102,
      "val_mse_range": 6.959308624267578,
      "val_mse_vel": 1.3550662994384766,
      "val_mse_az_sincos": 0.0024956197012215853,
      "val_unit_norm_penalty": 0.003303046338260174
    }
  ]
}
````

## File: results/full_campaign_summary.json
````json
{
  "generated_at_utc": "2026-08-22T19:57:10.644966+00:00",
  "otfs_mc_trials": "300",
  "figures_png": [
    "fig10_predictive_dfrc_architecture.png",
    "fig11_gps_trajectory_heatmap.png",
    "fig12_predictive_ber_vs_snr.png",
    "fig13_radar_rmse_vs_relative_velocity.png",
    "fig14_prediction_accuracy.png",
    "fig15_imm_radar_rmse_vs_relative_velocity.png",
    "fig16_imm_gating_weight.png",
    "fig17_predictive_beam_gain.png",
    "fig18_unified_ber_gain.png",
    "fig19_ablation_table.png",
    "fig19_ablation_table_s38_sanity.png",
    "fig1_delay_doppler_heatmap.png",
    "fig20_azimuth_prediction_error.png",
    "fig21_azimuth_rate_by_scenario.png",
    "fig22_ber_af_vs_turn_rate.png",
    "fig23_si_sensitivity.png",
    "fig24_coded_ber.png",
    "fig25_bias_calibration.png",
    "fig2_ber_vs_snr.png",
    "fig3_radar_rmse_vs_snr.png",
    "fig4_empirical_tracking_scenario36.png",
    "fig5_empirical_tracking_scenario38.png",
    "fig6_blockage_off_vs_on.png",
    "fig7_adaptive_ridge.png",
    "fig8_snr_timeseries_scenario36.png",
    "fig9_snr_timeseries_scenario38.png"
  ],
  "models": [
    "gps_gru.json",
    "gps_gru.pth",
    "gps_gru_36to38.json",
    "gps_gru_36to38.pth",
    "gps_gru_38to39.json",
    "gps_gru_38to39.pth",
    "gps_gru_h1.json",
    "gps_gru_h1.pth",
    "gps_gru_hybrid.json",
    "gps_gru_hybrid.pth",
    "radar_bias_ridge.pkl",
    "radar_bias_split.pkl"
  ],
  "gru_cross_scenario": {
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
  },
  "phase4_headline_39": {
    "gru": [
      {
        "mode": "reactive_nobeam",
        "ber_mean": 0.08122343043809012,
        "ber_std": 0.0028661361128662325,
        "af_mean": -2.032410978234204,
        "af_std": 0.0,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 8.846626418966183,
        "range_rmse_std": 2.3499363500250747,
        "bootstrap_seed0": {
          "range_rmse_m": [
            8.107784859618542,
            2.451879152512791,
            12.818898322609668
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -2.032410978234204,
            -3.510726023427383,
            -0.8896097875945704
          ],
          "ber": [
            0.0794153577661431,
            0.04941631427037185,
            0.11791025641025636
          ]
        }
      },
      {
        "mode": "reactive_beam_power",
        "ber_mean": 0.036066362375262895,
        "ber_std": 0.001372371139339021,
        "af_mean": -0.0344002468066521,
        "af_std": 0.0,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 2.154986181329722,
        "range_rmse_std": 0.004406519073333213,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.148828222472497,
            1.8792788729898098,
            2.410449594793476
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -0.0344002468066521,
            -0.06874270498507497,
            -0.012508454597989868
          ],
          "ber": [
            0.037075446368640096,
            0.026773358840112765,
            0.04732034501275339
          ]
        }
      },
      {
        "mode": "pred_doppler",
        "ber_mean": 0.029344878507182173,
        "ber_std": 0.001656665739854135,
        "af_mean": -0.0344002468066521,
        "af_std": 0.0,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 3.403407841781474,
        "range_rmse_std": 1.9523754227865535,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.014211388380358,
            1.7625988862057662,
            2.2408207593625757
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -0.0344002468066521,
            -0.06874270498507497,
            -0.012508454597989868
          ],
          "ber": [
            0.029925493354812722,
            0.022435343670291322,
            0.03749275070479259
          ]
        }
      },
      {
        "mode": "pred_beam_power",
        "ber_mean": 0.11345348368908577,
        "ber_std": 0.0011135123417680666,
        "af_mean": -3.4393736852139463,
        "af_std": 4.440892098500626e-16,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 13.154458967712594,
        "range_rmse_std": 5.182112481199287,
        "bootstrap_seed0": {
          "range_rmse_m": [
            7.3686856473385305,
            2.672347464522272,
            12.085453317452771
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -3.4393736852139467,
            -4.465919412032836,
            -2.407573731716894
          ],
          "ber": [
            0.11418311182709086,
            0.08110682641965364,
            0.15107256007517786
          ]
        }
      },
      {
        "mode": "unified",
        "ber_mean": 0.10785541683447442,
        "ber_std": 0.001798367377306277,
        "af_mean": -3.4393736852139463,
        "af_std": 4.440892098500626e-16,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 15.011318732326666,
        "range_rmse_std": 3.1824619030826833,
        "bootstrap_seed0": {
          "range_rmse_m": [
            11.286897409112347,
            3.393073754506917,
            17.353471482802153
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -3.4393736852139467,
            -4.465919412032836,
            -2.407573731716894
          ],
          "ber": [
            0.10876157873540075,
            0.0758117868170224,
            0.14646309907370114
          ]
        }
      }
    ],
    "linear": [
      {
        "mode": "reactive_nobeam",
        "ber_mean": 0.08122343043809012,
        "ber_std": 0.0028661361128662325,
        "af_mean": -2.032410978234204,
        "af_std": 0.0,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 8.846626418966183,
        "range_rmse_std": 2.3499363500250747,
        "bootstrap_seed0": {
          "range_rmse_m": [
            8.107784859618542,
            2.451879152512791,
            12.818898322609668
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -2.032410978234204,
            -3.510726023427383,
            -0.8896097875945704
          ],
          "ber": [
            0.0794153577661431,
            0.04941631427037185,
            0.11791025641025636
          ]
        }
      },
      {
        "mode": "reactive_beam_power",
        "ber_mean": 0.036066362375262895,
        "ber_std": 0.001372371139339021,
        "af_mean": -0.0344002468066521,
        "af_std": 0.0,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 2.154986181329722,
        "range_rmse_std": 0.004406519073333213,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.148828222472497,
            1.8792788729898098,
            2.410449594793476
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -0.0344002468066521,
            -0.06874270498507497,
            -0.012508454597989868
          ],
          "ber": [
            0.037075446368640096,
            0.026773358840112765,
            0.04732034501275339
          ]
        }
      },
      {
        "mode": "pred_doppler",
        "ber_mean": 0.04244971066409479,
        "ber_std": 0.003163830870601759,
        "af_mean": -0.28315841218285653,
        "af_std": 0.0,
        "az_rmse_mean": 0.1844605472523059,
        "az_rmse_std": 2.7755575615628914e-17,
        "range_rmse_mean": 2.1082769426110093,
        "range_rmse_std": 0.049154843470066545,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.1776252452928584,
            1.9611643961233665,
            2.3825168902044975
          ],
          "azimuth_rmse_deg": [
            0.18446054725230593,
            0.12877872877142632,
            0.23830156840976463
          ],
          "mean_af_db": [
            -0.28315841218285653,
            -0.4080649358095378,
            -0.17548828316709303
          ],
          "ber": [
            0.040877616917848386,
            0.03514407620945235,
            0.04658024567055981
          ]
        }
      },
      {
        "mode": "pred_beam_power",
        "ber_mean": 0.03939066352954477,
        "ber_std": 0.0025706809691478593,
        "af_mean": -0.036486446685799964,
        "af_std": 0.0,
        "az_rmse_mean": 0.1844605472523059,
        "az_rmse_std": 2.7755575615628914e-17,
        "range_rmse_mean": 2.074465401146084,
        "range_rmse_std": 0.01915715593772058,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.0975354817325824,
            1.9107793629226506,
            2.27636883275677
          ],
          "azimuth_rmse_deg": [
            0.18446054725230593,
            0.12877872877142632,
            0.23830156840976463
          ],
          "mean_af_db": [
            -0.036486446685799964,
            -0.06017834421514796,
            -0.01727750109487288
          ],
          "ber": [
            0.03855869032226156,
            0.03237676728066642,
            0.04462154051055952
          ]
        }
      },
      {
        "mode": "unified",
        "ber_mean": 0.04038078819010205,
        "ber_std": 0.0027414769793102306,
        "af_mean": -0.036486446685799964,
        "af_std": 0.0,
        "az_rmse_mean": 0.1844605472523059,
        "az_rmse_std": 2.7755575615628914e-17,
        "range_rmse_mean": 2.100780509208938,
        "range_rmse_std": 0.04411833192680492,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.162911463994209,
            1.948586304329473,
            2.3694217249722933
          ],
          "azimuth_rmse_deg": [
            0.18446054725230593,
            0.12877872877142632,
            0.23830156840976463
          ],
          "mean_af_db": [
            -0.036486446685799964,
            -0.06017834421514796,
            -0.01727750109487288
          ],
          "ber": [
            0.03931506171792753,
            0.033744797959457645,
            0.04507084137044181
          ]
        }
      }
    ],
    "hybrid": [
      {
        "mode": "reactive_nobeam",
        "ber_mean": 0.08122343043809012,
        "ber_std": 0.0028661361128662325,
        "af_mean": -2.032410978234204,
        "af_std": 0.0,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 8.846626418966183,
        "range_rmse_std": 2.3499363500250747,
        "bootstrap_seed0": {
          "range_rmse_m": [
            8.107784859618542,
            2.451879152512791,
            12.818898322609668
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -2.032410978234204,
            -3.510726023427383,
            -0.8896097875945704
          ],
          "ber": [
            0.0794153577661431,
            0.04941631427037185,
            0.11791025641025636
          ]
        }
      },
      {
        "mode": "reactive_beam_power",
        "ber_mean": 0.036066362375262895,
        "ber_std": 0.001372371139339021,
        "af_mean": -0.0344002468066521,
        "af_std": 0.0,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 2.154986181329722,
        "range_rmse_std": 0.004406519073333213,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.148828222472497,
            1.8792788729898098,
            2.410449594793476
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -0.0344002468066521,
            -0.06874270498507497,
            -0.012508454597989868
          ],
          "ber": [
            0.037075446368640096,
            0.026773358840112765,
            0.04732034501275339
          ]
        }
      },
      {
        "mode": "pred_doppler",
        "ber_mean": 0.03041884816753927,
        "ber_std": 0.0017510965395379381,
        "af_mean": -0.0344002468066521,
        "af_std": 0.0,
        "az_rmse_mean": 0.13285996307540288,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 3.4058602145393544,
        "range_rmse_std": 1.9464754149924015,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.0269853616572666,
            1.7272478070796724,
            2.2835470380493534
          ],
          "azimuth_rmse_deg": [
            0.1328599630754029,
            0.10092437934929913,
            0.1616744857186063
          ],
          "mean_af_db": [
            -0.0344002468066521,
            -0.06874270498507497,
            -0.012508454597989868
          ],
          "ber": [
            0.0310914216673379,
            0.02303483689085784,
            0.03940206739159619
          ]
        }
      },
      {
        "mode": "pred_beam_power",
        "ber_mean": 0.03612475947554481,
        "ber_std": 0.0013732256602187955,
        "af_mean": -0.019666699384858103,
        "af_std": 0.0,
        "az_rmse_mean": 0.13285996307540288,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 2.146788783187722,
        "range_rmse_std": 0.0035366444475599034,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.146072291596892,
            1.873389208978968,
            2.407138930996444
          ],
          "azimuth_rmse_deg": [
            0.1328599630754029,
            0.10092437934929913,
            0.1616744857186063
          ],
          "mean_af_db": [
            -0.019666699384858103,
            -0.02923443405549974,
            -0.011341508221019215
          ],
          "ber": [
            0.03712914485165794,
            0.026601020271177337,
            0.04737370788025239
          ]
        }
      },
      {
        "mode": "unified",
        "ber_mean": 0.030530272519801314,
        "ber_std": 0.0017840384062991238,
        "af_mean": -0.019666699384858103,
        "af_std": 0.0,
        "az_rmse_mean": 0.13285996307540288,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 3.400539485068807,
        "range_rmse_std": 1.9456500155012455,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.022471976708509,
            1.7199270936283433,
            2.2808697629100063
          ],
          "azimuth_rmse_deg": [
            0.1328599630754029,
            0.10092437934929913,
            0.1616744857186063
          ],
          "mean_af_db": [
            -0.019666699384858103,
            -0.02923443405549974,
            -0.011341508221019215
          ],
          "ber": [
            0.031209558329977176,
            0.022981943885085246,
            0.0396362263391059
          ]
        }
      }
    ]
  },
  "phase4_sanity_38": [
    {
      "mode": "reactive_nobeam",
      "ber": 0.5000869915424889,
      "range_rmse_m": 40.91910590157144,
      "azimuth_rmse_deg": 1.4815022323552023,
      "mean_af_db": -31.167869524495767,
      "cis": {
        "range_rmse_m": [
          40.91910590157144,
          35.59877673962359,
          46.039139361215355
        ],
        "azimuth_rmse_deg": [
          1.4815022323552023,
          1.3074928342271346,
          1.646072794788448
        ],
        "mean_af_db": [
          -31.167869524495767,
          -31.271250737692267,
          -31.0734381248785
        ],
        "ber": [
          0.5000869915424889,
          0.499538844140153,
          0.5006258658880387
        ]
      }
    },
    {
      "mode": "reactive_beam_power",
      "ber": 0.001787756745871929,
      "range_rmse_m": 1.0372260195187981,
      "azimuth_rmse_deg": 1.4815022323552023,
      "mean_af_db": -0.00013809400514989978,
      "cis": {
        "range_rmse_m": [
          1.0372260195187981,
          0.9231233805106286,
          1.13840361833196
        ],
        "azimuth_rmse_deg": [
          1.4815022323552023,
          1.3074928342271346,
          1.646072794788448
        ],
        "mean_af_db": [
          -0.00013809400514989978,
          -0.00025041132630032684,
          -6.048070321275211e-05
        ],
        "ber": [
          0.001787756745871929,
          0.000803433346757954,
          0.003071073298429318
        ]
      }
    },
    {
      "mode": "pred_doppler",
      "ber": 0.00309061619009263,
      "range_rmse_m": 1.0374088090078986,
      "azimuth_rmse_deg": 1.4815022323552023,
      "mean_af_db": -0.00013809400514989978,
      "cis": {
        "range_rmse_m": [
          1.0374088090078986,
          0.9255456843882217,
          1.1380495494019642
        ],
        "azimuth_rmse_deg": [
          1.4815022323552023,
          1.3074928342271346,
          1.646072794788448
        ],
        "mean_af_db": [
          -0.00013809400514989978,
          -0.00025041132630032684,
          -6.048070321275211e-05
        ],
        "ber": [
          0.00309061619009263,
          0.001712756745871929,
          0.004785884011276681
        ]
      }
    },
    {
      "mode": "pred_beam_power",
      "ber": 0.0038530004027386225,
      "range_rmse_m": 1.0514040746409898,
      "azimuth_rmse_deg": 1.4815022323552023,
      "mean_af_db": -0.37437962963363985,
      "cis": {
        "range_rmse_m": [
          1.0514040746409898,
          0.9401699752138984,
          1.152650726278675
        ],
        "azimuth_rmse_deg": [
          1.4815022323552023,
          1.3074928342271346,
          1.646072794788448
        ],
        "mean_af_db": [
          -0.37437962963363985,
          -0.46409752188831144,
          -0.2913931009059662
        ],
        "ber": [
          0.003853000402738623,
          0.0019109444220700767,
          0.006198107128473616
        ]
      }
    },
    {
      "mode": "unified",
      "ber": 0.00574667740636327,
      "range_rmse_m": 1.0482020714985685,
      "azimuth_rmse_deg": 1.4815022323552023,
      "mean_af_db": -0.37437962963363985,
      "cis": {
        "range_rmse_m": [
          1.0482020714985685,
          0.9360425470411579,
          1.1509492174528422
        ],
        "azimuth_rmse_deg": [
          1.4815022323552023,
          1.3074928342271346,
          1.646072794788448
        ],
        "mean_af_db": [
          -0.37437962963363985,
          -0.46409752188831144,
          -0.2913931009059662
        ],
        "ber": [
          0.005746677406363271,
          0.003310058397100282,
          0.008600463149416026
        ]
      }
    }
  ],
  "phase4_highway_37": [
    {
      "mode": "reactive_nobeam",
      "ber": 0.500401530406766,
      "range_rmse_m": 288.7472158637694,
      "azimuth_rmse_deg": 40.30654973784432,
      "mean_af_db": -105.42231216936462
    },
    {
      "mode": "reactive_beam_power",
      "ber": 0.034373741441804266,
      "range_rmse_m": 290.9569302720632,
      "azimuth_rmse_deg": 40.30654973784432,
      "mean_af_db": -3.3846428299050953e-11
    },
    {
      "mode": "pred_doppler",
      "ber": 0.03534393878372936,
      "range_rmse_m": 286.95969428744877,
      "azimuth_rmse_deg": 40.30654973784432,
      "mean_af_db": -3.3846428299050953e-11
    },
    {
      "mode": "pred_beam_power",
      "ber": 0.5003789770438986,
      "range_rmse_m": 288.74722155874645,
      "azimuth_rmse_deg": 40.30654973784432,
      "mean_af_db": -27.459600496063704
    },
    {
      "mode": "unified",
      "ber": 0.5003813934756343,
      "range_rmse_m": 288.7472331100787,
      "azimuth_rmse_deg": 40.30654973784432,
      "mean_af_db": -27.459600496063704
    }
  ],
  "phase4_ablation_h1_39": [
    {
      "mode": "reactive_beam_power",
      "ber": 0.03707544636864009,
      "range_rmse_m": 2.148828222472497,
      "azimuth_rmse_deg": 1.6945226390880932,
      "mean_af_db": -0.0344002468066521,
      "cis": {
        "range_rmse_m": [
          2.148828222472497,
          1.8792788729898098,
          2.410449594793476
        ],
        "azimuth_rmse_deg": [
          1.6945226390880932,
          1.1652021348531785,
          2.13779179003996
        ],
        "mean_af_db": [
          -0.0344002468066521,
          -0.06874270498507497,
          -0.012508454597989868
        ],
        "ber": [
          0.037075446368640096,
          0.026773358840112765,
          0.04732034501275339
        ]
      }
    },
    {
      "mode": "pred_beam_power",
      "ber": 0.11667874882534568,
      "range_rmse_m": 12.606136399615611,
      "azimuth_rmse_deg": 1.6945226390880932,
      "mean_af_db": -4.558839845514117,
      "cis": {
        "range_rmse_m": [
          12.606136399615611,
          2.311583715140881,
          21.37392965545849
        ],
        "azimuth_rmse_deg": [
          1.6945226390880932,
          1.1652021348531785,
          2.13779179003996
        ],
        "mean_af_db": [
          -4.558839845514117,
          -7.935796072553872,
          -1.9422428765012787
        ],
        "ber": [
          0.11667874882534567,
          0.06208529668411866,
          0.18148414216673378
        ]
      }
    }
  ],
  "phase4_ablation_38to39": [
    {
      "mode": "reactive_beam_power",
      "ber": 0.03707544636864009,
      "range_rmse_m": 2.148828222472497,
      "azimuth_rmse_deg": 0.5378946769599446,
      "mean_af_db": -0.0344002468066521,
      "cis": {
        "range_rmse_m": [
          2.148828222472497,
          1.8792788729898098,
          2.410449594793476
        ],
        "azimuth_rmse_deg": [
          0.5378946769599446,
          0.4142528630750771,
          0.6609450863007322
        ],
        "mean_af_db": [
          -0.0344002468066521,
          -0.06874270498507497,
          -0.012508454597989868
        ],
        "ber": [
          0.037075446368640096,
          0.026773358840112765,
          0.04732034501275339
        ]
      }
    },
    {
      "mode": "pred_beam_power",
      "ber": 0.04338770304738891,
      "range_rmse_m": 2.1900992635152394,
      "azimuth_rmse_deg": 0.5378946769599446,
      "mean_af_db": -0.3290326461345943,
      "cis": {
        "range_rmse_m": [
          2.1900992635152394,
          1.910389465482935,
          2.4536756750806172
        ],
        "azimuth_rmse_deg": [
          0.5378946769599446,
          0.4142528630750771,
          0.6609450863007322
        ],
        "mean_af_db": [
          -0.3290326461345943,
          -0.5016155128154295,
          -0.1920948569138702
        ],
        "ber": [
          0.04338770304738892,
          0.029969089810712852,
          0.05728344408645454
        ]
      }
    }
  ],
  "phase4_ablation_hybrid_39": [
    {
      "mode": "reactive_beam_power",
      "ber": 0.03707544636864009,
      "range_rmse_m": 2.148828222472497,
      "azimuth_rmse_deg": 0.13285996307540288,
      "mean_af_db": -0.0344002468066521,
      "cis": {
        "range_rmse_m": [
          2.148828222472497,
          1.8792788729898098,
          2.410449594793476
        ],
        "azimuth_rmse_deg": [
          0.1328599630754029,
          0.10092437934929913,
          0.1616744857186063
        ],
        "mean_af_db": [
          -0.0344002468066521,
          -0.06874270498507497,
          -0.012508454597989868
        ],
        "ber": [
          0.037075446368640096,
          0.026773358840112765,
          0.04732034501275339
        ]
      }
    },
    {
      "mode": "pred_beam_power",
      "ber": 0.03712914485165794,
      "range_rmse_m": 2.146072291596892,
      "azimuth_rmse_deg": 0.13285996307540288,
      "mean_af_db": -0.019666699384858103,
      "cis": {
        "range_rmse_m": [
          2.146072291596892,
          1.873389208978968,
          2.407138930996444
        ],
        "azimuth_rmse_deg": [
          0.1328599630754029,
          0.10092437934929913,
          0.1616744857186063
        ],
        "mean_af_db": [
          -0.019666699384858103,
          -0.02923443405549974,
          -0.011341508221019215
        ],
        "ber": [
          0.03712914485165794,
          0.026601020271177337,
          0.04737370788025239
        ]
      }
    }
  ],
  "synthetic_turn_sweep": [
    {
      "turn_rate_deg_s": 5.0,
      "mode": "reactive_beam_power",
      "predictor": "lag1",
      "ber": 0.06968892744164593,
      "mean_af_db": -0.07081158861589641,
      "azimuth_rmse_deg": 0.08951435925492937,
      "range_rmse_m": 6.883796546175162
    },
    {
      "turn_rate_deg_s": 5.0,
      "mode": "pred_beam_power",
      "predictor": "ml",
      "ber": 0.49986463507405915,
      "mean_af_db": -29.69932561642869,
      "azimuth_rmse_deg": 20.86073928645609,
      "range_rmse_m": 31.70678484615373
    },
    {
      "turn_rate_deg_s": 5.0,
      "mode": "pred_beam_power",
      "predictor": "linear",
      "ber": 0.0678926099183852,
      "mean_af_db": -0.008732065012764514,
      "azimuth_rmse_deg": 0.08951435925492937,
      "range_rmse_m": 6.17316112925294
    },
    {
      "turn_rate_deg_s": 5.0,
      "mode": "unified",
      "predictor": "ml",
      "ber": 0.4998720186154741,
      "mean_af_db": -29.69932561642869,
      "azimuth_rmse_deg": 20.86073928645609,
      "range_rmse_m": 31.706785142435102
    },
    {
      "turn_rate_deg_s": 5.0,
      "mode": "unified",
      "predictor": "linear",
      "ber": 0.04030897280997966,
      "mean_af_db": -0.008732065012764514,
      "azimuth_rmse_deg": 0.08951435925492937,
      "range_rmse_m": 2.2156332921460553
    },
    {
      "turn_rate_deg_s": 15.0,
      "mode": "reactive_beam_power",
      "predictor": "lag1",
      "ber": 0.0782502211620214,
      "mean_af_db": -0.5711289234029742,
      "azimuth_rmse_deg": 0.26854307776478764,
      "range_rmse_m": 7.35792989695568
    },
    {
      "turn_rate_deg_s": 15.0,
      "mode": "pred_beam_power",
      "predictor": "ml",
      "ber": 0.483698706761534,
      "mean_af_db": -20.89735758119322,
      "azimuth_rmse_deg": 15.516147455491897,
      "range_rmse_m": 31.745890867249962
    },
    {
      "turn_rate_deg_s": 15.0,
      "mode": "pred_beam_power",
      "predictor": "linear",
      "ber": 0.068685867316556,
      "mean_af_db": -0.06372244359480829,
      "azimuth_rmse_deg": 0.26854307776478764,
      "range_rmse_m": 6.223365292629827
    },
    {
      "turn_rate_deg_s": 15.0,
      "mode": "unified",
      "predictor": "ml",
      "ber": 0.483467579540878,
      "mean_af_db": -20.89735758119322,
      "azimuth_rmse_deg": 15.516147455491897,
      "range_rmse_m": 31.748584906315905
    },
    {
      "turn_rate_deg_s": 15.0,
      "mode": "unified",
      "predictor": "linear",
      "ber": 0.04179359817700535,
      "mean_af_db": -0.06372244359480829,
      "azimuth_rmse_deg": 0.26854307776478764,
      "range_rmse_m": 2.306728144705286
    },
    {
      "turn_rate_deg_s": 30.0,
      "mode": "reactive_beam_power",
      "predictor": "lag1",
      "ber": 0.11822116890582457,
      "mean_af_db": -1.762092519347341,
      "azimuth_rmse_deg": 0.5370861555295758,
      "range_rmse_m": 12.214791299381407
    },
    {
      "turn_rate_deg_s": 30.0,
      "mode": "pred_beam_power",
      "predictor": "ml",
      "ber": 0.2771763547679778,
      "mean_af_db": -12.042185869962355,
      "azimuth_rmse_deg": 14.081826901902653,
      "range_rmse_m": 23.223449144780925
    },
    {
      "turn_rate_deg_s": 30.0,
      "mode": "pred_beam_power",
      "predictor": "linear",
      "ber": 0.06996447638815742,
      "mean_af_db": -0.20930973407124956,
      "azimuth_rmse_deg": 0.5370861555295758,
      "range_rmse_m": 6.830814963977538
    },
    {
      "turn_rate_deg_s": 30.0,
      "mode": "unified",
      "predictor": "ml",
      "ber": 0.27183335570770123,
      "mean_af_db": -12.042185869962355,
      "azimuth_rmse_deg": 14.081826901902653,
      "range_rmse_m": 23.397772761695357
    },
    {
      "turn_rate_deg_s": 30.0,
      "mode": "unified",
      "predictor": "linear",
      "ber": 0.043185628082929736,
      "mean_af_db": -0.20930973407124956,
      "azimuth_rmse_deg": 0.5370861555295758,
      "range_rmse_m": 3.539976611402632
    }
  ],
  "synthetic_brake": [
    {
      "mode": "reactive_beam_power",
      "predictor": "lag1",
      "ber": 0.0298090935889824,
      "mean_af_db": 0.0,
      "range_rmse_m": 48.24605462424169,
      "velocity_rmse_mps": 16.14767111215132
    },
    {
      "mode": "pred_beam_power",
      "predictor": "ml",
      "ber": 0.47095132616075025,
      "mean_af_db": -23.63681943698337,
      "range_rmse_m": 75.336665795886,
      "velocity_rmse_mps": 26.004356259309734
    },
    {
      "mode": "pred_beam_power",
      "predictor": "linear",
      "ber": 0.029451818759315927,
      "mean_af_db": 0.0,
      "range_rmse_m": 47.37953514696246,
      "velocity_rmse_mps": 15.888233971462064
    },
    {
      "mode": "unified",
      "predictor": "ml",
      "ber": 0.47203469305563545,
      "mean_af_db": -23.63681943698337,
      "range_rmse_m": 74.64533283582232,
      "velocity_rmse_mps": 24.240051929669143
    },
    {
      "mode": "unified",
      "predictor": "linear",
      "ber": 0.013953232496439708,
      "mean_af_db": 0.0,
      "range_rmse_m": 46.51667955619437,
      "velocity_rmse_mps": 14.07849744264881
    }
  ],
  "si_fec": {
    "n_monte_carlo": 300,
    "si_keys": [
      "ideal",
      "80dB",
      "60dB",
      "40dB"
    ],
    "has_coded": true
  },
  "artifacts": {
    "monte_carlo_results": "D:\\All Projects\\OTFS-V2V-ISAC\\results\\monte_carlo_results.npz",
    "phase4_campaign": "D:\\All Projects\\OTFS-V2V-ISAC\\results\\phase4_campaign.json",
    "synthetic_severity": "D:\\All Projects\\OTFS-V2V-ISAC\\results\\synthetic_severity.json",
    "si_fec_sweep": "D:\\All Projects\\OTFS-V2V-ISAC\\results\\si_fec_sweep.json"
  },
  "steps": [
    {
      "step": "verify_unified_precomp",
      "returncode": 0,
      "elapsed_s": 1.5,
      "ok": true
    },
    {
      "step": "verify_horizon_linear",
      "returncode": 0,
      "elapsed_s": 4.9,
      "ok": true
    },
    {
      "step": "build_gps_windows",
      "returncode": 0,
      "elapsed_s": 2.8,
      "ok": true
    },
    {
      "step": "train_gps_predictor",
      "returncode": 0,
      "elapsed_s": 764.9,
      "ok": true
    },
    {
      "step": "main_py",
      "returncode": 0,
      "elapsed_s": 1573.3,
      "ok": true
    },
    {
      "step": "plot_azimuth_rates",
      "returncode": 0,
      "elapsed_s": 2.9,
      "ok": true
    },
    {
      "step": "run_phase4_campaign",
      "returncode": 0,
      "elapsed_s": 269.7,
      "ok": true
    },
    {
      "step": "run_synthetic_severity",
      "returncode": 0,
      "elapsed_s": 159.6,
      "ok": true
    },
    {
      "step": "run_si_fec_sweep",
      "returncode": 0,
      "elapsed_s": 987.6,
      "ok": true
    },
    {
      "step": "train_radar_bias",
      "returncode": 0,
      "elapsed_s": 333.9,
      "ok": true
    }
  ],
  "failed": false
}
````

## File: results/full_campaign_summary.md
````markdown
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
````

## File: results/phase4_campaign.json
````json
{
  "seeds": [
    2026,
    2027,
    2028
  ],
  "sanity_38": [
    {
      "mode": "reactive_nobeam",
      "ber": 0.5000869915424889,
      "range_rmse_m": 40.91910590157144,
      "azimuth_rmse_deg": 1.4815022323552023,
      "mean_af_db": -31.167869524495767,
      "cis": {
        "range_rmse_m": [
          40.91910590157144,
          35.59877673962359,
          46.039139361215355
        ],
        "azimuth_rmse_deg": [
          1.4815022323552023,
          1.3074928342271346,
          1.646072794788448
        ],
        "mean_af_db": [
          -31.167869524495767,
          -31.271250737692267,
          -31.0734381248785
        ],
        "ber": [
          0.5000869915424889,
          0.499538844140153,
          0.5006258658880387
        ]
      }
    },
    {
      "mode": "reactive_beam_power",
      "ber": 0.001787756745871929,
      "range_rmse_m": 1.0372260195187981,
      "azimuth_rmse_deg": 1.4815022323552023,
      "mean_af_db": -0.00013809400514989978,
      "cis": {
        "range_rmse_m": [
          1.0372260195187981,
          0.9231233805106286,
          1.13840361833196
        ],
        "azimuth_rmse_deg": [
          1.4815022323552023,
          1.3074928342271346,
          1.646072794788448
        ],
        "mean_af_db": [
          -0.00013809400514989978,
          -0.00025041132630032684,
          -6.048070321275211e-05
        ],
        "ber": [
          0.001787756745871929,
          0.000803433346757954,
          0.003071073298429318
        ]
      }
    },
    {
      "mode": "pred_doppler",
      "ber": 0.00309061619009263,
      "range_rmse_m": 1.0374088090078986,
      "azimuth_rmse_deg": 1.4815022323552023,
      "mean_af_db": -0.00013809400514989978,
      "cis": {
        "range_rmse_m": [
          1.0374088090078986,
          0.9255456843882217,
          1.1380495494019642
        ],
        "azimuth_rmse_deg": [
          1.4815022323552023,
          1.3074928342271346,
          1.646072794788448
        ],
        "mean_af_db": [
          -0.00013809400514989978,
          -0.00025041132630032684,
          -6.048070321275211e-05
        ],
        "ber": [
          0.00309061619009263,
          0.001712756745871929,
          0.004785884011276681
        ]
      }
    },
    {
      "mode": "pred_beam_power",
      "ber": 0.0038530004027386225,
      "range_rmse_m": 1.0514040746409898,
      "azimuth_rmse_deg": 1.4815022323552023,
      "mean_af_db": -0.37437962963363985,
      "cis": {
        "range_rmse_m": [
          1.0514040746409898,
          0.9401699752138984,
          1.152650726278675
        ],
        "azimuth_rmse_deg": [
          1.4815022323552023,
          1.3074928342271346,
          1.646072794788448
        ],
        "mean_af_db": [
          -0.37437962963363985,
          -0.46409752188831144,
          -0.2913931009059662
        ],
        "ber": [
          0.003853000402738623,
          0.0019109444220700767,
          0.006198107128473616
        ]
      }
    },
    {
      "mode": "unified",
      "ber": 0.00574667740636327,
      "range_rmse_m": 1.0482020714985685,
      "azimuth_rmse_deg": 1.4815022323552023,
      "mean_af_db": -0.37437962963363985,
      "cis": {
        "range_rmse_m": [
          1.0482020714985685,
          0.9360425470411579,
          1.1509492174528422
        ],
        "azimuth_rmse_deg": [
          1.4815022323552023,
          1.3074928342271346,
          1.646072794788448
        ],
        "mean_af_db": [
          -0.37437962963363985,
          -0.46409752188831144,
          -0.2913931009059662
        ],
        "ber": [
          0.005746677406363271,
          0.003310058397100282,
          0.008600463149416026
        ]
      }
    }
  ],
  "highway_37": [
    {
      "mode": "reactive_nobeam",
      "ber": 0.500401530406766,
      "range_rmse_m": 288.7472158637694,
      "azimuth_rmse_deg": 40.30654973784432,
      "mean_af_db": -105.42231216936462
    },
    {
      "mode": "reactive_beam_power",
      "ber": 0.034373741441804266,
      "range_rmse_m": 290.9569302720632,
      "azimuth_rmse_deg": 40.30654973784432,
      "mean_af_db": -3.3846428299050953e-11
    },
    {
      "mode": "pred_doppler",
      "ber": 0.03534393878372936,
      "range_rmse_m": 286.95969428744877,
      "azimuth_rmse_deg": 40.30654973784432,
      "mean_af_db": -3.3846428299050953e-11
    },
    {
      "mode": "pred_beam_power",
      "ber": 0.5003789770438986,
      "range_rmse_m": 288.74722155874645,
      "azimuth_rmse_deg": 40.30654973784432,
      "mean_af_db": -27.459600496063704
    },
    {
      "mode": "unified",
      "ber": 0.5003813934756343,
      "range_rmse_m": 288.7472331100787,
      "azimuth_rmse_deg": 40.30654973784432,
      "mean_af_db": -27.459600496063704
    }
  ],
  "headline_39": {
    "gru": [
      {
        "mode": "reactive_nobeam",
        "ber_mean": 0.08122343043809012,
        "ber_std": 0.0028661361128662325,
        "af_mean": -2.032410978234204,
        "af_std": 0.0,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 8.846626418966183,
        "range_rmse_std": 2.3499363500250747,
        "bootstrap_seed0": {
          "range_rmse_m": [
            8.107784859618542,
            2.451879152512791,
            12.818898322609668
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -2.032410978234204,
            -3.510726023427383,
            -0.8896097875945704
          ],
          "ber": [
            0.0794153577661431,
            0.04941631427037185,
            0.11791025641025636
          ]
        }
      },
      {
        "mode": "reactive_beam_power",
        "ber_mean": 0.036066362375262895,
        "ber_std": 0.001372371139339021,
        "af_mean": -0.0344002468066521,
        "af_std": 0.0,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 2.154986181329722,
        "range_rmse_std": 0.004406519073333213,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.148828222472497,
            1.8792788729898098,
            2.410449594793476
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -0.0344002468066521,
            -0.06874270498507497,
            -0.012508454597989868
          ],
          "ber": [
            0.037075446368640096,
            0.026773358840112765,
            0.04732034501275339
          ]
        }
      },
      {
        "mode": "pred_doppler",
        "ber_mean": 0.029344878507182173,
        "ber_std": 0.001656665739854135,
        "af_mean": -0.0344002468066521,
        "af_std": 0.0,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 3.403407841781474,
        "range_rmse_std": 1.9523754227865535,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.014211388380358,
            1.7625988862057662,
            2.2408207593625757
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -0.0344002468066521,
            -0.06874270498507497,
            -0.012508454597989868
          ],
          "ber": [
            0.029925493354812722,
            0.022435343670291322,
            0.03749275070479259
          ]
        }
      },
      {
        "mode": "pred_beam_power",
        "ber_mean": 0.11345348368908577,
        "ber_std": 0.0011135123417680666,
        "af_mean": -3.4393736852139463,
        "af_std": 4.440892098500626e-16,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 13.154458967712594,
        "range_rmse_std": 5.182112481199287,
        "bootstrap_seed0": {
          "range_rmse_m": [
            7.3686856473385305,
            2.672347464522272,
            12.085453317452771
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -3.4393736852139467,
            -4.465919412032836,
            -2.407573731716894
          ],
          "ber": [
            0.11418311182709086,
            0.08110682641965364,
            0.15107256007517786
          ]
        }
      },
      {
        "mode": "unified",
        "ber_mean": 0.10785541683447442,
        "ber_std": 0.001798367377306277,
        "af_mean": -3.4393736852139463,
        "af_std": 4.440892098500626e-16,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 15.011318732326666,
        "range_rmse_std": 3.1824619030826833,
        "bootstrap_seed0": {
          "range_rmse_m": [
            11.286897409112347,
            3.393073754506917,
            17.353471482802153
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -3.4393736852139467,
            -4.465919412032836,
            -2.407573731716894
          ],
          "ber": [
            0.10876157873540075,
            0.0758117868170224,
            0.14646309907370114
          ]
        }
      }
    ],
    "linear": [
      {
        "mode": "reactive_nobeam",
        "ber_mean": 0.08122343043809012,
        "ber_std": 0.0028661361128662325,
        "af_mean": -2.032410978234204,
        "af_std": 0.0,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 8.846626418966183,
        "range_rmse_std": 2.3499363500250747,
        "bootstrap_seed0": {
          "range_rmse_m": [
            8.107784859618542,
            2.451879152512791,
            12.818898322609668
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -2.032410978234204,
            -3.510726023427383,
            -0.8896097875945704
          ],
          "ber": [
            0.0794153577661431,
            0.04941631427037185,
            0.11791025641025636
          ]
        }
      },
      {
        "mode": "reactive_beam_power",
        "ber_mean": 0.036066362375262895,
        "ber_std": 0.001372371139339021,
        "af_mean": -0.0344002468066521,
        "af_std": 0.0,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 2.154986181329722,
        "range_rmse_std": 0.004406519073333213,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.148828222472497,
            1.8792788729898098,
            2.410449594793476
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -0.0344002468066521,
            -0.06874270498507497,
            -0.012508454597989868
          ],
          "ber": [
            0.037075446368640096,
            0.026773358840112765,
            0.04732034501275339
          ]
        }
      },
      {
        "mode": "pred_doppler",
        "ber_mean": 0.04244971066409479,
        "ber_std": 0.003163830870601759,
        "af_mean": -0.28315841218285653,
        "af_std": 0.0,
        "az_rmse_mean": 0.1844605472523059,
        "az_rmse_std": 2.7755575615628914e-17,
        "range_rmse_mean": 2.1082769426110093,
        "range_rmse_std": 0.049154843470066545,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.1776252452928584,
            1.9611643961233665,
            2.3825168902044975
          ],
          "azimuth_rmse_deg": [
            0.18446054725230593,
            0.12877872877142632,
            0.23830156840976463
          ],
          "mean_af_db": [
            -0.28315841218285653,
            -0.4080649358095378,
            -0.17548828316709303
          ],
          "ber": [
            0.040877616917848386,
            0.03514407620945235,
            0.04658024567055981
          ]
        }
      },
      {
        "mode": "pred_beam_power",
        "ber_mean": 0.03939066352954477,
        "ber_std": 0.0025706809691478593,
        "af_mean": -0.036486446685799964,
        "af_std": 0.0,
        "az_rmse_mean": 0.1844605472523059,
        "az_rmse_std": 2.7755575615628914e-17,
        "range_rmse_mean": 2.074465401146084,
        "range_rmse_std": 0.01915715593772058,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.0975354817325824,
            1.9107793629226506,
            2.27636883275677
          ],
          "azimuth_rmse_deg": [
            0.18446054725230593,
            0.12877872877142632,
            0.23830156840976463
          ],
          "mean_af_db": [
            -0.036486446685799964,
            -0.06017834421514796,
            -0.01727750109487288
          ],
          "ber": [
            0.03855869032226156,
            0.03237676728066642,
            0.04462154051055952
          ]
        }
      },
      {
        "mode": "unified",
        "ber_mean": 0.04038078819010205,
        "ber_std": 0.0027414769793102306,
        "af_mean": -0.036486446685799964,
        "af_std": 0.0,
        "az_rmse_mean": 0.1844605472523059,
        "az_rmse_std": 2.7755575615628914e-17,
        "range_rmse_mean": 2.100780509208938,
        "range_rmse_std": 0.04411833192680492,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.162911463994209,
            1.948586304329473,
            2.3694217249722933
          ],
          "azimuth_rmse_deg": [
            0.18446054725230593,
            0.12877872877142632,
            0.23830156840976463
          ],
          "mean_af_db": [
            -0.036486446685799964,
            -0.06017834421514796,
            -0.01727750109487288
          ],
          "ber": [
            0.03931506171792753,
            0.033744797959457645,
            0.04507084137044181
          ]
        }
      }
    ],
    "hybrid": [
      {
        "mode": "reactive_nobeam",
        "ber_mean": 0.08122343043809012,
        "ber_std": 0.0028661361128662325,
        "af_mean": -2.032410978234204,
        "af_std": 0.0,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 8.846626418966183,
        "range_rmse_std": 2.3499363500250747,
        "bootstrap_seed0": {
          "range_rmse_m": [
            8.107784859618542,
            2.451879152512791,
            12.818898322609668
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -2.032410978234204,
            -3.510726023427383,
            -0.8896097875945704
          ],
          "ber": [
            0.0794153577661431,
            0.04941631427037185,
            0.11791025641025636
          ]
        }
      },
      {
        "mode": "reactive_beam_power",
        "ber_mean": 0.036066362375262895,
        "ber_std": 0.001372371139339021,
        "af_mean": -0.0344002468066521,
        "af_std": 0.0,
        "az_rmse_mean": 1.6371043041707882,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 2.154986181329722,
        "range_rmse_std": 0.004406519073333213,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.148828222472497,
            1.8792788729898098,
            2.410449594793476
          ],
          "azimuth_rmse_deg": [
            1.6371043041707884,
            1.3877188357010675,
            1.858905436443902
          ],
          "mean_af_db": [
            -0.0344002468066521,
            -0.06874270498507497,
            -0.012508454597989868
          ],
          "ber": [
            0.037075446368640096,
            0.026773358840112765,
            0.04732034501275339
          ]
        }
      },
      {
        "mode": "pred_doppler",
        "ber_mean": 0.03041884816753927,
        "ber_std": 0.0017510965395379381,
        "af_mean": -0.0344002468066521,
        "af_std": 0.0,
        "az_rmse_mean": 0.13285996307540288,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 3.4058602145393544,
        "range_rmse_std": 1.9464754149924015,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.0269853616572666,
            1.7272478070796724,
            2.2835470380493534
          ],
          "azimuth_rmse_deg": [
            0.1328599630754029,
            0.10092437934929913,
            0.1616744857186063
          ],
          "mean_af_db": [
            -0.0344002468066521,
            -0.06874270498507497,
            -0.012508454597989868
          ],
          "ber": [
            0.0310914216673379,
            0.02303483689085784,
            0.03940206739159619
          ]
        }
      },
      {
        "mode": "pred_beam_power",
        "ber_mean": 0.03612475947554481,
        "ber_std": 0.0013732256602187955,
        "af_mean": -0.019666699384858103,
        "af_std": 0.0,
        "az_rmse_mean": 0.13285996307540288,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 2.146788783187722,
        "range_rmse_std": 0.0035366444475599034,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.146072291596892,
            1.873389208978968,
            2.407138930996444
          ],
          "azimuth_rmse_deg": [
            0.1328599630754029,
            0.10092437934929913,
            0.1616744857186063
          ],
          "mean_af_db": [
            -0.019666699384858103,
            -0.02923443405549974,
            -0.011341508221019215
          ],
          "ber": [
            0.03712914485165794,
            0.026601020271177337,
            0.04737370788025239
          ]
        }
      },
      {
        "mode": "unified",
        "ber_mean": 0.030530272519801314,
        "ber_std": 0.0017840384062991238,
        "af_mean": -0.019666699384858103,
        "af_std": 0.0,
        "az_rmse_mean": 0.13285996307540288,
        "az_rmse_std": 0.0,
        "range_rmse_mean": 3.400539485068807,
        "range_rmse_std": 1.9456500155012455,
        "bootstrap_seed0": {
          "range_rmse_m": [
            2.022471976708509,
            1.7199270936283433,
            2.2808697629100063
          ],
          "azimuth_rmse_deg": [
            0.1328599630754029,
            0.10092437934929913,
            0.1616744857186063
          ],
          "mean_af_db": [
            -0.019666699384858103,
            -0.02923443405549974,
            -0.011341508221019215
          ],
          "ber": [
            0.031209558329977176,
            0.022981943885085246,
            0.0396362263391059
          ]
        }
      }
    ]
  },
  "ablation_h1_39": [
    {
      "mode": "reactive_beam_power",
      "ber": 0.03707544636864009,
      "range_rmse_m": 2.148828222472497,
      "azimuth_rmse_deg": 1.6945226390880932,
      "mean_af_db": -0.0344002468066521,
      "cis": {
        "range_rmse_m": [
          2.148828222472497,
          1.8792788729898098,
          2.410449594793476
        ],
        "azimuth_rmse_deg": [
          1.6945226390880932,
          1.1652021348531785,
          2.13779179003996
        ],
        "mean_af_db": [
          -0.0344002468066521,
          -0.06874270498507497,
          -0.012508454597989868
        ],
        "ber": [
          0.037075446368640096,
          0.026773358840112765,
          0.04732034501275339
        ]
      }
    },
    {
      "mode": "pred_beam_power",
      "ber": 0.11667874882534568,
      "range_rmse_m": 12.606136399615611,
      "azimuth_rmse_deg": 1.6945226390880932,
      "mean_af_db": -4.558839845514117,
      "cis": {
        "range_rmse_m": [
          12.606136399615611,
          2.311583715140881,
          21.37392965545849
        ],
        "azimuth_rmse_deg": [
          1.6945226390880932,
          1.1652021348531785,
          2.13779179003996
        ],
        "mean_af_db": [
          -4.558839845514117,
          -7.935796072553872,
          -1.9422428765012787
        ],
        "ber": [
          0.11667874882534567,
          0.06208529668411866,
          0.18148414216673378
        ]
      }
    }
  ],
  "ablation_38to39": [
    {
      "mode": "reactive_beam_power",
      "ber": 0.03707544636864009,
      "range_rmse_m": 2.148828222472497,
      "azimuth_rmse_deg": 0.5378946769599446,
      "mean_af_db": -0.0344002468066521,
      "cis": {
        "range_rmse_m": [
          2.148828222472497,
          1.8792788729898098,
          2.410449594793476
        ],
        "azimuth_rmse_deg": [
          0.5378946769599446,
          0.4142528630750771,
          0.6609450863007322
        ],
        "mean_af_db": [
          -0.0344002468066521,
          -0.06874270498507497,
          -0.012508454597989868
        ],
        "ber": [
          0.037075446368640096,
          0.026773358840112765,
          0.04732034501275339
        ]
      }
    },
    {
      "mode": "pred_beam_power",
      "ber": 0.04338770304738891,
      "range_rmse_m": 2.1900992635152394,
      "azimuth_rmse_deg": 0.5378946769599446,
      "mean_af_db": -0.3290326461345943,
      "cis": {
        "range_rmse_m": [
          2.1900992635152394,
          1.910389465482935,
          2.4536756750806172
        ],
        "azimuth_rmse_deg": [
          0.5378946769599446,
          0.4142528630750771,
          0.6609450863007322
        ],
        "mean_af_db": [
          -0.3290326461345943,
          -0.5016155128154295,
          -0.1920948569138702
        ],
        "ber": [
          0.04338770304738892,
          0.029969089810712852,
          0.05728344408645454
        ]
      }
    }
  ],
  "ablation_hybrid_39": [
    {
      "mode": "reactive_beam_power",
      "ber": 0.03707544636864009,
      "range_rmse_m": 2.148828222472497,
      "azimuth_rmse_deg": 0.13285996307540288,
      "mean_af_db": -0.0344002468066521,
      "cis": {
        "range_rmse_m": [
          2.148828222472497,
          1.8792788729898098,
          2.410449594793476
        ],
        "azimuth_rmse_deg": [
          0.1328599630754029,
          0.10092437934929913,
          0.1616744857186063
        ],
        "mean_af_db": [
          -0.0344002468066521,
          -0.06874270498507497,
          -0.012508454597989868
        ],
        "ber": [
          0.037075446368640096,
          0.026773358840112765,
          0.04732034501275339
        ]
      }
    },
    {
      "mode": "pred_beam_power",
      "ber": 0.03712914485165794,
      "range_rmse_m": 2.146072291596892,
      "azimuth_rmse_deg": 0.13285996307540288,
      "mean_af_db": -0.019666699384858103,
      "cis": {
        "range_rmse_m": [
          2.146072291596892,
          1.873389208978968,
          2.407138930996444
        ],
        "azimuth_rmse_deg": [
          0.1328599630754029,
          0.10092437934929913,
          0.1616744857186063
        ],
        "mean_af_db": [
          -0.019666699384858103,
          -0.02923443405549974,
          -0.011341508221019215
        ],
        "ber": [
          0.03712914485165794,
          0.026601020271177337,
          0.04737370788025239
        ]
      }
    }
  ]
}
````

## File: scripts/__init__.py
````python
"""Offline training and calibration scripts for OTFS-V2V-ISAC."""
````

## File: scripts/build_gps_windows.py
````python
"""Dump causal GPS windows for Scenarios 36-39.
    python -m scripts.build_gps_windows
"""
from __future__ import annotations
from pathlib import Path
from src.config import SimConfig
from src.data_generator import (
    assert_causal_windows,
    save_windows_npz,
    windows_from_trajectory,
)
from src.predictive_simulation import load_or_build_trajectory
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data" / "ml"
SCENARIOS = (
    ("scenario36", "s36"),
    ("scenario37", "s37"),
    ("scenario38", "s38"),
    ("scenario39", "s39"),
)
def build_scenario(name: str, short: str, window: int, gps_rate_hz: float) -> Path | None:
    try:
        frame = load_or_build_trajectory(ROOT, name)
    except FileNotFoundError as exc:
        print(f"Skipping {name}: {exc}")
        return None
    x, y, idx, horizons = windows_from_trajectory(
        frame, window=window, gps_rate_hz=gps_rate_hz
    )
    assert_causal_windows(x, idx, window)
    path = save_windows_npz(
        OUT_DIR / f"{short}_train.npz",
        x,
        y,
        idx,
        horizons_s=horizons,
        scenario_name=name,
        window=window,
    )
    print(f"{name}: {x.shape[0]} windows -> {path}")
    return path
def main() -> None:
    cfg = SimConfig()
    window = cfg.history_window_samples
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    built = [
        build_scenario(name, short, window, cfg.gps_update_rate_hz)
        for name, short in SCENARIOS
    ]
    if all(p is None for p in built):
        raise SystemExit("No GPS trajectories found. Place DeepSense logs under the repo root.")
if __name__ == "__main__":
    main()
````

## File: scripts/plot_azimuth_rates.py
````python
"""Plot |dθ/dt| histograms for DeepSense scenarios 36-39.
    python -m scripts.plot_azimuth_rates
"""
from __future__ import annotations
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.predictive_simulation import load_or_build_trajectory
from src.synthetic_trajectory import azimuth_rate_series
FIG_DIR = ROOT / "results" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
def main() -> None:
    frames = {}
    for name, label in (
        ("scenario36", "S36 highway"),
        ("scenario37", "S37 highway"),
        ("scenario38", "S38 urban"),
        ("scenario39", "S39 urban"),
    ):
        try:
            frames[label] = load_or_build_trajectory(ROOT, name)
        except Exception as exc:
            print(f"skip {name}: {exc}")
    if not frames:
        raise SystemExit("No trajectories available.")
    fig, axes = plt.subplots(1, len(frames), figsize=(3.2 * len(frames), 3.4), sharey=True)
    if len(frames) == 1:
        axes = [axes]
    for ax, (name, frame) in zip(axes, frames.items()):
        rate = azimuth_rate_series(frame) * 180.0 / np.pi
        ax.hist(rate, bins=40, color="#1f4e79", alpha=0.85)
        ax.set_title(name)
        ax.set_xlabel("|dθ/dt| (deg/s)")
        med = float(np.median(rate))
        p90 = float(np.quantile(rate, 0.9))
        ax.axvline(med, color="#9b2d30", linestyle="--", label=f"med={med:.2f}")
        ax.axvline(p90, color="#e9c46a", linestyle=":", label=f"p90={p90:.2f}")
        ax.legend(fontsize=7)
        print(f"{name}: median={med:.3f} deg/s, p90={p90:.3f}, n={rate.size}")
    axes[0].set_ylabel("Count")
    fig.suptitle("Azimuth rate by DeepSense scenario", y=1.02)
    fig.tight_layout()
    stem = "fig21_azimuth_rate_by_scenario"
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{stem}.pdf", bbox_inches="tight")
    print(f"wrote {stem}")
if __name__ == "__main__":
    main()
````

## File: scripts/run_full_campaign.py
````python
"""Full project campaign: verify, train, main.py, and all companion sweeps.
    python -m scripts.run_full_campaign
Respects OTFS_MC_TRIALS (default 300).  Writes
``results/full_campaign_summary.json`` and a human-readable
``results/full_campaign_summary.md``.
"""
from __future__ import annotations
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
FIG = RESULTS / "figures"
PY = sys.executable
STEPS: list[tuple[str, list[str]]] = [
    ("verify_unified_precomp", [PY, str(ROOT / "verification" / "verify_unified_precomp.py")]),
    ("verify_horizon_linear", [PY, str(ROOT / "verification" / "verify_horizon_linear.py")]),
    ("build_gps_windows", [PY, "-m", "scripts.build_gps_windows"]),
    ("train_gps_predictor", [PY, "-m", "scripts.train_gps_predictor"]),
    ("main_py", [PY, str(ROOT / "main.py")]),
    ("plot_azimuth_rates", [PY, "-m", "scripts.plot_azimuth_rates"]),
    ("run_phase4_campaign", [PY, "-m", "scripts.run_phase4_campaign"]),
    ("run_synthetic_severity", [PY, "-m", "scripts.run_synthetic_severity"]),
    ("run_si_fec_sweep", [PY, "-m", "scripts.run_si_fec_sweep"]),
    ("train_radar_bias", [PY, "-m", "scripts.train_radar_bias"]),
]
def _run(name: str, cmd: list[str], log_path: Path) -> dict:
    print("\n" + "=" * 72, flush=True)
    print(f"STEP: {name}", flush=True)
    print("CMD:", " ".join(cmd), flush=True)
    print("=" * 72, flush=True)
    t0 = time.perf_counter()
    env = os.environ.copy()
    env.setdefault("PYTHONUNBUFFERED", "1")
    env.setdefault("OTFS_HEADLESS", "1")
    with log_path.open("a", encoding="utf-8") as log:
        log.write(f"\n\n##### {name} @ {datetime.now(timezone.utc).isoformat()} #####\n")
        log.flush()
        proc = subprocess.run(
            cmd,
            cwd=str(ROOT),
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=False,
        )
    elapsed = time.perf_counter() - t0
    row = {
        "step": name,
        "returncode": int(proc.returncode),
        "elapsed_s": round(elapsed, 1),
        "ok": proc.returncode == 0,
    }
    print(f"STEP {name}: rc={proc.returncode} elapsed={elapsed:.1f}s", flush=True)
    return row
def _load_json(path: Path):
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
def _summarize() -> dict:
    phase4 = _load_json(RESULTS / "phase4_campaign.json") or {}
    synth = _load_json(RESULTS / "synthetic_severity.json") or {}
    si = _load_json(RESULTS / "si_fec_sweep.json") or {}
    gru_meta = _load_json(ROOT / "models" / "gps_gru.json") or {}
    figures = sorted(p.name for p in FIG.glob("fig*.png")) if FIG.is_dir() else []
    models = sorted(p.name for p in (ROOT / "models").glob("*") if p.suffix in {".pth", ".pkl", ".json"})
    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "otfs_mc_trials": os.environ.get("OTFS_MC_TRIALS", "300 (default)"),
        "figures_png": figures,
        "models": models,
        "gru_cross_scenario": gru_meta.get("cross_scenario"),
        "phase4_headline_39": phase4.get("headline_39"),
        "phase4_sanity_38": phase4.get("sanity_38"),
        "phase4_highway_37": phase4.get("highway_37"),
        "phase4_ablation_h1_39": phase4.get("ablation_h1_39"),
        "phase4_ablation_38to39": phase4.get("ablation_38to39"),
        "phase4_ablation_hybrid_39": phase4.get("ablation_hybrid_39"),
        "synthetic_turn_sweep": synth.get("turn_sweep"),
        "synthetic_brake": synth.get("brake"),
        "si_fec": {
            "n_monte_carlo": si.get("n_monte_carlo"),
            "si_keys": list((si.get("si") or {}).keys()),
            "has_coded": "coded_ber" in si,
        },
        "artifacts": {
            "monte_carlo_results": str(RESULTS / "monte_carlo_results.npz"),
            "phase4_campaign": str(RESULTS / "phase4_campaign.json"),
            "synthetic_severity": str(RESULTS / "synthetic_severity.json"),
            "si_fec_sweep": str(RESULTS / "si_fec_sweep.json"),
        },
    }
def _write_markdown(summary: dict, step_rows: list[dict]) -> Path:
    lines = [
        "# Full campaign summary",
        "",
        f"- Generated (UTC): `{summary['generated_at_utc']}`",
        f"- `OTFS_MC_TRIALS`: `{summary['otfs_mc_trials']}`",
        "",
        "## Steps",
        "",
        "| Step | OK | Return code | Elapsed (s) |",
        "|---|---|---:|---:|",
    ]
    for r in step_rows:
        lines.append(
            f"| `{r['step']}` | {'yes' if r['ok'] else 'NO'} | {r['returncode']} | {r['elapsed_s']} |"
        )
    lines += ["", "## Models", ""]
    for m in summary.get("models") or []:
        lines.append(f"- `{m}`")
    lines += ["", "## Figures (PNG)", ""]
    for f in summary.get("figures_png") or []:
        lines.append(f"- `{f}`")
    h39 = summary.get("phase4_headline_39") or {}
    if h39:
        lines += ["", "## Phase 4 headline (Scenario 39)", ""]
        for tag in ("gru", "linear", "hybrid"):
            rows = h39.get(tag) or []
            if not rows:
                continue
            lines.append(f"### {tag}")
            lines.append("")
            lines.append("| Mode | BER mean±std | AF mean±std (dB) | Az RMSE mean |")
            lines.append("|---|---|---|---|")
            for row in rows:
                lines.append(
                    f"| {row.get('mode')} | "
                    f"{row.get('ber_mean', float('nan')):.3e}±{row.get('ber_std', float('nan')):.3e} | "
                    f"{row.get('af_mean', float('nan')):.2f}±{row.get('af_std', float('nan')):.2f} | "
                    f"{row.get('az_rmse_mean', float('nan')):.2f} |"
                )
            lines.append("")
    for abl_key, abl_title in (
        ("phase4_ablation_h1_39", "Phase 4 ablation: single-horizon H=1 on S39"),
        ("phase4_ablation_38to39", "Phase 4 ablation: urban 38→39 on S39"),
        ("phase4_ablation_hybrid_39", "Phase 4 ablation: hybrid CTR+GRU on S39"),
    ):
        rows = summary.get(abl_key) or []
        if not rows:
            continue
        lines += ["", f"## {abl_title}", ""]
        lines.append("| Mode | BER | AF (dB) | Az RMSE (deg) |")
        lines.append("|---|---|---|---|")
        for row in rows:
            lines.append(
                f"| {row.get('mode')} | "
                f"{row.get('ber', float('nan')):.3e} | "
                f"{row.get('mean_af_db', float('nan')):.2f} | "
                f"{row.get('azimuth_rmse_deg', float('nan')):.2f} |"
            )
        lines.append("")
    cross = summary.get("gru_cross_scenario") or {}
    if cross:
        lines += ["", "## GRU offline metrics", ""]
        lines.append("```json")
        lines.append(json.dumps(cross, indent=2))
        lines.append("```")
    out = RESULTS / "full_campaign_summary.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out
def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    log_path = RESULTS / "full_campaign_log.txt"
    log_path.write_text(
        f"Full campaign start {datetime.now(timezone.utc).isoformat()}\n"
        f"OTFS_MC_TRIALS={os.environ.get('OTFS_MC_TRIALS', '<default 300>')}\n",
        encoding="utf-8",
    )
    step_rows: list[dict] = []
    failed = False
    for name, cmd in STEPS:
        row = _run(name, cmd, log_path)
        step_rows.append(row)
        if not row["ok"]:
            failed = True
            print(f"STOPPING: step {name} failed (see {log_path})", flush=True)
            break
    summary = _summarize()
    summary["steps"] = step_rows
    summary["failed"] = failed
    json_path = RESULTS / "full_campaign_summary.json"
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    md_path = _write_markdown(summary, step_rows)
    print(f"\nSummary JSON: {json_path}", flush=True)
    print(f"Summary MD:   {md_path}", flush=True)
    print(f"Full log:     {log_path}", flush=True)
    if failed:
        raise SystemExit(1)
    print("FULL CAMPAIGN COMPLETE", flush=True)
if __name__ == "__main__":
    main()
````

## File: scripts/run_phase4_campaign.py
````python
"""Phase-4 campaign: horizon-fixed GRU, linear CTR, hybrid residual, Scenarios 37/39.
    python -m scripts.run_phase4_campaign
Writes ``results/phase4_campaign.npz`` and figures fig17-fig21 under
``results/figures/``.
"""
from __future__ import annotations
import json
import sys
from dataclasses import replace
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.config import SimConfig
from src.data_generator import save_windows_npz, windows_from_trajectory
from src.predictive_simulation import (
    CONTROL_MODES,
    bootstrap_control_cis,
    load_or_build_trajectory,
    run_control_ber_sweep,
    run_control_replay,
)
from src.synthetic_trajectory import azimuth_rate_series
FIG_DIR = ROOT / "results" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
def _savefig(fig: plt.Figure, stem: str) -> None:
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{stem}.pdf", bbox_inches="tight")
    print(f"  wrote {stem}")
def _ensure_models(cfg: SimConfig) -> tuple[Path, Path, Path, Path, Path]:
    from scripts.train_gps_predictor import (
        MODEL_36TO38,
        MODEL_38TO39,
        MODEL_H1,
        MODEL_HYBRID,
        MODEL_PATH,
        _is_hybrid_ckpt,
    )
    ml_dir = ROOT / "data" / "ml"
    ml_dir.mkdir(parents=True, exist_ok=True)
    window = cfg.history_window_samples
    rate = cfg.gps_update_rate_hz
    for name, short in (
        ("scenario36", "s36"),
        ("scenario37", "s37"),
        ("scenario38", "s38"),
        ("scenario39", "s39"),
    ):
        try:
            frame = load_or_build_trajectory(ROOT, name)
        except FileNotFoundError as exc:
            print(f"skip windows {name}: {exc}")
            continue
        x, y, idx, h = windows_from_trajectory(frame, window=window, gps_rate_hz=rate)
        save_windows_npz(
            ml_dir / f"{short}_train.npz",
            x,
            y,
            idx,
            horizons_s=h,
            scenario_name=name,
            window=window,
        )
    needed = (MODEL_PATH, MODEL_36TO38, MODEL_H1, MODEL_38TO39)
    if not all(p.exists() for p in needed) or not _is_hybrid_ckpt(MODEL_HYBRID):
        print("Training GRU / hybrid checkpoints (paper + ablations + hybrid)...")
        from scripts.train_gps_predictor import main as train_main
        train_main()
    return MODEL_PATH, MODEL_36TO38, MODEL_H1, MODEL_38TO39, MODEL_HYBRID
def _ablation_table(replays, title: str) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(8.0, 3.2))
    ax.axis("off")
    labels = {
        "reactive_nobeam": "C1 reactive nobeam",
        "reactive_beam_power": "C2 reactive beam",
        "pred_doppler": "C3 pred. Doppler",
        "pred_beam_power": "C4 pred. beam+P",
        "unified": "C5 unified",
    }
    cells = []
    for rec in replays:
        cells.append(
            [
                f"{labels.get(rec.control_mode, rec.control_mode)} [{rec.predictor_type}]",
                f"{rec.ber:.3e}",
                f"{rec.range_rmse_m:.3f}",
                f"{rec.azimuth_rmse_deg:.2f}",
                f"{rec.mean_af_db:.2f}",
            ]
        )
    table = ax.table(
        cellText=cells,
        colLabels=["Mode", "BER", "Range RMSE (m)", "Az RMSE (deg)", "Mean AF (dB)"],
        loc="center",
        cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(7.5)
    table.scale(1.0, 1.3)
    ax.set_title(title, pad=16)
    fig.tight_layout()
    return fig
def _plot_azimuth_rates(frames: dict[str, object]) -> plt.Figure:
    fig, axes = plt.subplots(1, len(frames), figsize=(3.2 * len(frames), 3.4), sharey=True)
    if len(frames) == 1:
        axes = [axes]
    for ax, (name, frame) in zip(axes, frames.items()):
        rate = azimuth_rate_series(frame) * 180.0 / np.pi
        ax.hist(rate, bins=40, color="#1f4e79", alpha=0.85)
        ax.set_title(name)
        ax.set_xlabel("|dθ/dt| (deg/s)")
        ax.axvline(np.median(rate), color="#9b2d30", linestyle="--", label=f"med={np.median(rate):.2f}")
        ax.legend(fontsize=7)
    axes[0].set_ylabel("Count")
    fig.suptitle("Azimuth rate by DeepSense scenario", y=1.02)
    fig.tight_layout()
    return fig
def _replay_row(rec) -> dict:
    return {
        "mode": rec.control_mode,
        "ber": rec.ber,
        "range_rmse_m": rec.range_rmse_m,
        "azimuth_rmse_deg": rec.azimuth_rmse_deg,
        "mean_af_db": rec.mean_af_db,
        "cis": {k: list(v) for k, v in bootstrap_control_cis(rec).items()},
    }
def main() -> None:
    cfg = SimConfig()
    model_path, model_36to38, model_h1, model_38to39, model_hybrid = _ensure_models(cfg)
    phase4_cfg = replace(
        cfg,
        use_array_factor=True,
        n_array_elements=32,
        use_ml_predictor=True,
        ml_model_path=str(model_path),
        use_iterative_equalizer=True,
        adaptive_ridge=True,
        radar_bias_model_path=None,
    )
    n_replay = 80
    n_sweep = 40
    # Multi-seed headline uses fewer frames; sanity/highway keep n_replay.
    trajs = {}
    for name, label in (
        ("scenario36", "S36"),
        ("scenario37", "S37"),
        ("scenario38", "S38"),
        ("scenario39", "S39"),
    ):
        try:
            tr = load_or_build_trajectory(ROOT, name)
            tr.attrs["scenario_name"] = label
            trajs[name] = tr
        except Exception as exc:
            print(f"Missing {name}: {exc}")
    # Azimuth-rate figure.
    if trajs:
        fig21 = _plot_azimuth_rates({k: trajs[k] for k in trajs})
        _savefig(fig21, "fig21_azimuth_rate_by_scenario")
        plt.close(fig21)
    summary: dict = {"seeds": {}, "sanity_38": [], "highway_37": [], "headline_39": {}}
    # Sanity: train-36 model on held-out 38.
    if "scenario38" in trajs:
        print("\n=== Sanity C1-C5 on Scenario 38 (gps_gru_36to38) ===")
        cfg38 = replace(phase4_cfg, ml_model_path=str(model_36to38))
        replays38 = []
        for mode in CONTROL_MODES:
            rec = run_control_replay(
                cfg38,
                trajs["scenario38"],
                control_mode=mode,
                predictor_type="ml",
                snr_db=20.0,
                max_frames=n_replay,
                ml_model_path=model_36to38,
            )
            replays38.append(rec)
            print(
                f"  {mode}: BER={rec.ber:.3e} AF={rec.mean_af_db:.2f} dB "
                f"azRMSE={rec.azimuth_rmse_deg:.2f}"
            )
            summary["sanity_38"].append(
                {
                    "mode": mode,
                    "ber": rec.ber,
                    "range_rmse_m": rec.range_rmse_m,
                    "azimuth_rmse_deg": rec.azimuth_rmse_deg,
                    "mean_af_db": rec.mean_af_db,
                    "cis": {k: list(v) for k, v in bootstrap_control_cis(rec).items()},
                }
            )
        _savefig(_ablation_table(replays38, "Sanity: S38 with train-36 GRU"), "fig19_ablation_table_s38_sanity")
    # Highway check: train-36 on 37.
    if "scenario37" in trajs:
        print("\n=== Highway C1-C5 on Scenario 37 (gps_gru_36to38) ===")
        cfg37 = replace(phase4_cfg, ml_model_path=str(model_36to38))
        for mode in CONTROL_MODES:
            rec = run_control_replay(
                cfg37,
                trajs["scenario37"],
                control_mode=mode,
                predictor_type="ml",
                snr_db=20.0,
                max_frames=n_replay,
                ml_model_path=model_36to38,
            )
            summary["highway_37"].append(
                {
                    "mode": mode,
                    "ber": rec.ber,
                    "range_rmse_m": rec.range_rmse_m,
                    "azimuth_rmse_deg": rec.azimuth_rmse_deg,
                    "mean_af_db": rec.mean_af_db,
                }
            )
            print(f"  {mode}: BER={rec.ber:.3e} AF={rec.mean_af_db:.2f} dB")
    # Headline: Scenario 39, GRU + linear + hybrid, multi-seed.
    if "scenario39" not in trajs:
        print("Scenario 39 unavailable; skipping headline Phase 4.")
        (ROOT / "results" / "phase4_campaign.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        return
    traj39 = trajs["scenario39"]
    # Multi-seed on S39 is expensive; use 3 seeds x 60 frames while keeping C1-C5.
    seeds = list(range(cfg.rng_seed, cfg.rng_seed + 3))
    n_replay_seed = 60
    print(f"\n=== Headline Scenario 39, seeds {seeds} (max_frames={n_replay_seed}) ===")
    all_gru: dict[str, list] = {m: [] for m in CONTROL_MODES}
    all_lin: dict[str, list] = {m: [] for m in CONTROL_MODES}
    all_hyb: dict[str, list] = {m: [] for m in CONTROL_MODES}
    for seed in seeds:
        print(f"-- seed {seed}")
        cfg_s = replace(phase4_cfg, rng_seed=seed, ml_model_path=str(model_path))
        for mode in CONTROL_MODES:
            rec_g = run_control_replay(
                cfg_s,
                traj39,
                control_mode=mode,
                predictor_type="ml",
                snr_db=20.0,
                max_frames=n_replay_seed,
                ml_model_path=model_path,
            )
            all_gru[mode].append(rec_g)
            # C1/C2 policy ignores the predictor (lag-1 / boresight). Reuse the
            # GRU replay into the linear/hybrid tables for grouping.
            if mode in ("reactive_nobeam", "reactive_beam_power"):
                all_lin[mode].append(rec_g)
                all_hyb[mode].append(rec_g)
                print(
                    f"  {mode}: GRU/lag BER={rec_g.ber:.3e} AF={rec_g.mean_af_db:.2f}"
                )
                continue
            rec_l = run_control_replay(
                cfg_s,
                traj39,
                control_mode=mode,
                predictor_type="linear",
                snr_db=20.0,
                max_frames=n_replay_seed,
            )
            all_lin[mode].append(rec_l)
            rec_h = run_control_replay(
                replace(cfg_s, ml_model_path=str(model_hybrid)),
                traj39,
                control_mode=mode,
                predictor_type="hybrid",
                snr_db=20.0,
                max_frames=n_replay_seed,
                ml_model_path=model_hybrid,
            )
            all_hyb[mode].append(rec_h)
            print(
                f"  {mode}: GRU BER={rec_g.ber:.3e} AF={rec_g.mean_af_db:.2f} | "
                f"LIN BER={rec_l.ber:.3e} AF={rec_l.mean_af_db:.2f} | "
                f"HYB BER={rec_h.ber:.3e} AF={rec_h.mean_af_db:.2f}"
            )
    def _agg(store: dict[str, list]) -> list[dict]:
        rows = []
        for mode, recs in store.items():
            bers = np.array([r.ber for r in recs])
            afs = np.array([r.mean_af_db for r in recs])
            azs = np.array([r.azimuth_rmse_deg for r in recs])
            rms = np.array([r.range_rmse_m for r in recs])
            cis0 = bootstrap_control_cis(recs[0])
            rows.append(
                {
                    "mode": mode,
                    "ber_mean": float(bers.mean()),
                    "ber_std": float(bers.std(ddof=0)),
                    "af_mean": float(afs.mean()),
                    "af_std": float(afs.std(ddof=0)),
                    "az_rmse_mean": float(azs.mean()),
                    "az_rmse_std": float(azs.std(ddof=0)),
                    "range_rmse_mean": float(rms.mean()),
                    "range_rmse_std": float(rms.std(ddof=0)),
                    "bootstrap_seed0": {k: list(v) for k, v in cis0.items()},
                }
            )
        return rows
    summary["headline_39"]["gru"] = _agg(all_gru)
    summary["headline_39"]["linear"] = _agg(all_lin)
    summary["headline_39"]["hybrid"] = _agg(all_hyb)
    summary["seeds"] = seeds
    # Figures from seed-0 GRU (and linear / hybrid overlay in table).
    seed0_gru = [all_gru[m][0] for m in CONTROL_MODES]
    seed0_lin = [all_lin[m][0] for m in CONTROL_MODES]
    seed0_hyb = [all_hyb[m][0] for m in CONTROL_MODES]
    from main import (
        plot_azimuth_prediction_error,
        plot_predictive_beam_gain,
        plot_unified_ber_gain,
    )
    fig17 = plot_predictive_beam_gain(seed0_gru)
    _savefig(fig17, "fig17_predictive_beam_gain")
    plt.close(fig17)
    sweeps = []
    for mode in CONTROL_MODES:
        sweeps.append(
            run_control_ber_sweep(
                replace(phase4_cfg, rng_seed=seeds[0]),
                traj39,
                control_mode=mode,
                predictor_type="ml",
                max_frames=n_sweep,
                ml_model_path=model_path,
            )
        )
    fig18 = plot_unified_ber_gain(sweeps)
    _savefig(fig18, "fig18_unified_ber_gain")
    plt.close(fig18)
    fig19 = _ablation_table(
        seed0_gru + seed0_lin + seed0_hyb,
        "Phase 4 ablation @ 20 dB (S39, seed 0; GRU / linear / hybrid)",
    )
    _savefig(fig19, "fig19_ablation_table")
    plt.close(fig19)
    unified = next(r for r in seed0_gru if r.control_mode == "unified")
    fig20 = plot_azimuth_prediction_error(unified)
    # Overlay linear and hybrid unified azimuth error.
    lin_u = next(r for r in seed0_lin if r.control_mode == "unified")
    hyb_u = next(r for r in seed0_hyb if r.control_mode == "unified")
    ax = fig20.axes[0]
    for rec, color, label in (
        (lin_u, "#2a9d8f", "Linear CTR"),
        (hyb_u, "#e9c46a", "Hybrid CTR+GRU"),
    ):
        err = (
            np.arctan2(
                np.sin(rec.predicted_azimuth_rad - rec.true_azimuth_rad),
                np.cos(rec.predicted_azimuth_rad - rec.true_azimuth_rad),
            )
            * 180.0
            / np.pi
        )
        ax.plot(np.arange(err.size), err, color=color, linewidth=1.2, label=label)
    ax.legend(loc="best")
    _savefig(fig20, "fig20_azimuth_prediction_error")
    plt.close(fig20)
    # Companion ablations: single-horizon, urban 38->39, and hybrid C2/C4.
    n_abl = n_replay_seed
    cfg_abl = replace(phase4_cfg, rng_seed=seeds[0])
    for key, ckpt, label, ptype in (
        ("ablation_h1_39", model_h1, "H=1 GRU", "ml"),
        ("ablation_38to39", model_38to39, "train38->39 GRU", "ml"),
        ("ablation_hybrid_39", model_hybrid, "hybrid CTR+GRU", "hybrid"),
    ):
        print(f"\n=== {label} ablation on Scenario 39 (C2/C4, {n_abl} frames) ===")
        rows = []
        for mode in ("reactive_beam_power", "pred_beam_power"):
            rec = run_control_replay(
                replace(cfg_abl, ml_model_path=str(ckpt)),
                traj39,
                control_mode=mode,
                predictor_type=ptype,  # type: ignore[arg-type]
                snr_db=20.0,
                max_frames=n_abl,
                ml_model_path=ckpt,
            )
            rows.append(_replay_row(rec))
            print(
                f"  {mode}: BER={rec.ber:.3e} AF={rec.mean_af_db:.2f} dB "
                f"azRMSE={rec.azimuth_rmse_deg:.2f}"
            )
        summary[key] = rows
    out_json = ROOT / "results" / "phase4_campaign.json"
    out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    np.savez(
        ROOT / "results" / "phase4_campaign.npz",
        seeds=np.asarray(seeds),
        summary_json=np.asarray(json.dumps(summary)),
    )
    print(f"Wrote {out_json}")
if __name__ == "__main__":
    main()
````

## File: scripts/run_si_fec_sweep.py
````python
"""Phase-1 companion sweeps: SI cancellation and Hamming FEC.
Does not replace the headline uncoded / ideal-SI Phase-1 tables in main.py.
    python -m scripts.run_si_fec_sweep
"""
from __future__ import annotations
import json
import os
import sys
from dataclasses import replace
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.config import SimConfig
from src.simulation import run_monte_carlo
FIG_DIR = ROOT / "results" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
SI_LEVELS = (None, 80.0, 60.0, 40.0)
def main() -> None:
    # Allow a lighter companion run via OTFS_MC_TRIALS; default keeps campaign size.
    base = SimConfig(
        use_iterative_equalizer=True,
        adaptive_ridge=False,
        radar_bias_model_path=None,
        use_hamming_fec=False,
        si_cancellation_db=None,
    )
    print(f"n_monte_carlo = {base.n_monte_carlo}")
    si_results = {}
    for si in SI_LEVELS:
        label = "ideal" if si is None else f"{si:g}dB"
        print(f"\n=== SI cancellation = {label} ===")
        res = run_monte_carlo(
            replace(base, si_cancellation_db=si),
            verbose=True,
            collect_snapshot=False,
        )
        si_results[label] = {
            "snr_db": res.snr_db.tolist(),
            "ber": res.ber.tolist(),
            "range_rmse_m": res.range_rmse_m.tolist(),
            "velocity_rmse_mps": res.velocity_rmse_mps.tolist(),
        }
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.6))
    colors = {"ideal": "#1f4e79", "80dB": "#2a9d8f", "60dB": "#e9c46a", "40dB": "#9b2d30"}
    for label, data in si_results.items():
        c = colors.get(label, "black")
        axes[0].semilogy(data["snr_db"], np.maximum(data["ber"], 1e-6), marker="o", color=c, label=label)
        axes[1].semilogy(data["snr_db"], np.maximum(data["range_rmse_m"], 1e-3), marker="o", color=c, label=label)
    axes[0].set_xlabel("SNR (dB)")
    axes[0].set_ylabel("BER")
    axes[0].set_title("SI sensitivity — BER")
    axes[0].legend(fontsize=8)
    axes[1].set_xlabel("SNR (dB)")
    axes[1].set_ylabel("Range RMSE (m)")
    axes[1].set_title("SI sensitivity — range RMSE")
    axes[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig23_si_sensitivity.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig23_si_sensitivity.pdf", bbox_inches="tight")
    plt.close(fig)
    print("\n=== Hamming FEC ON (ideal SI) ===")
    uncoded = run_monte_carlo(base, verbose=True, collect_snapshot=False)
    coded = run_monte_carlo(replace(base, use_hamming_fec=True), verbose=True, collect_snapshot=False)
    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    ax.semilogy(uncoded.snr_db, np.maximum(uncoded.ber, 1e-6), "o-", color="#1f4e79", label="Uncoded")
    ax.semilogy(coded.snr_db, np.maximum(coded.ber, 1e-6), "s--", color="#9b2d30", label="Hamming (7,4)")
    ax.set_xlabel("SNR (dB)")
    ax.set_ylabel("BER")
    ax.set_title("Coded vs uncoded BER (companion)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig24_coded_ber.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig24_coded_ber.pdf", bbox_inches="tight")
    plt.close(fig)
    out = {
        "si": si_results,
        "uncoded_ber": {"snr_db": uncoded.snr_db.tolist(), "ber": uncoded.ber.tolist()},
        "coded_ber": {"snr_db": coded.snr_db.tolist(), "ber": coded.ber.tolist()},
        "n_monte_carlo": int(base.n_monte_carlo),
        "otfs_mc_trials_env": os.environ.get("OTFS_MC_TRIALS"),
    }
    (ROOT / "results" / "si_fec_sweep.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("Wrote results/si_fec_sweep.json and fig23/fig24")
if __name__ == "__main__":
    main()
````

## File: scripts/run_synthetic_severity.py
````python
"""Synthetic turning-severity sweep (secondary figure, not the headline claim).
    python -m scripts.run_synthetic_severity
"""
from __future__ import annotations
import json
import sys
from dataclasses import replace
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.config import SimConfig
from src.predictive_simulation import run_control_replay
from src.synthetic_trajectory import generate_brake_trajectory, generate_maneuver_trajectory
FIG_DIR = ROOT / "results" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
TURN_RATES = (5.0, 15.0, 30.0)
MODES = ("reactive_beam_power", "pred_beam_power", "unified")
def main() -> None:
    cfg = SimConfig(
        use_array_factor=True,
        n_array_elements=32,
        use_iterative_equalizer=True,
        adaptive_ridge=True,
        radar_bias_model_path=None,
        ml_model_path="models/gps_gru.pth",
    )
    model_path = ROOT / cfg.ml_model_path
    if not model_path.is_file():
        raise SystemExit(f"Missing {model_path}; run scripts.train_gps_predictor first.")
    rows = []
    for rate in TURN_RATES:
        traj = generate_maneuver_trajectory(turn_rate_deg_s=rate, seed=cfg.rng_seed)
        traj.attrs["scenario_name"] = f"synth_{rate:g}dps"
        print(f"\nTurn rate {rate:g} deg/s, {len(traj)} frames")
        for mode in MODES:
            for ptype in ("ml", "linear"):
                if mode == "reactive_beam_power" and ptype == "linear":
                    # Lag-1 policy is predictor-agnostic; run once.
                    continue
                p = "linear" if mode == "reactive_beam_power" else ptype
                # C2 uses lag-1; still need some predictor for the ingest API.
                rec = run_control_replay(
                    replace(cfg, use_ml_predictor=(p == "ml")),
                    traj,
                    control_mode=mode,
                    predictor_type=p if mode != "reactive_beam_power" else "linear",
                    snr_db=20.0,
                    max_frames=min(120, len(traj)),
                    ml_model_path=model_path,
                )
                label = "lag1" if mode == "reactive_beam_power" else ptype
                rows.append(
                    {
                        "turn_rate_deg_s": rate,
                        "mode": mode,
                        "predictor": label,
                        "ber": rec.ber,
                        "mean_af_db": rec.mean_af_db,
                        "azimuth_rmse_deg": rec.azimuth_rmse_deg,
                        "range_rmse_m": rec.range_rmse_m,
                    }
                )
                print(f"  {mode}/{label}: BER={rec.ber:.3e} AF={rec.mean_af_db:.2f} dB")
    # Brake event (no azimuth dynamics).
    brake = generate_brake_trajectory(seed=cfg.rng_seed)
    brake.attrs["scenario_name"] = "synth_brake"
    brake_rows = []
    for mode in MODES:
        for ptype in ("ml", "linear"):
            if mode == "reactive_beam_power" and ptype == "ml":
                continue
            rec = run_control_replay(
                cfg,
                brake,
                control_mode=mode,
                predictor_type="linear" if mode == "reactive_beam_power" else ptype,
                snr_db=20.0,
                max_frames=min(120, len(brake)),
                ml_model_path=model_path,
            )
            brake_rows.append(
                {
                    "mode": mode,
                    "predictor": "lag1" if mode == "reactive_beam_power" else ptype,
                    "ber": rec.ber,
                    "mean_af_db": rec.mean_af_db,
                    "range_rmse_m": rec.range_rmse_m,
                    "velocity_rmse_mps": rec.velocity_rmse_mps,
                }
            )
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.6))
    for pred, color, marker in (("lag1", "#9b2d30", "o"), ("ml", "#1f4e79", "s"), ("linear", "#2a9d8f", "^")):
        xs, bers, afs = [], [], []
        for rate in TURN_RATES:
            # Prefer unified for predictive; lag1 from C2.
            mode = "reactive_beam_power" if pred == "lag1" else "unified"
            hit = next(
                (r for r in rows if r["turn_rate_deg_s"] == rate and r["mode"] == mode and r["predictor"] == pred),
                None,
            )
            if hit is None and pred != "lag1":
                hit = next(
                    (
                        r
                        for r in rows
                        if r["turn_rate_deg_s"] == rate
                        and r["mode"] == "pred_beam_power"
                        and r["predictor"] == pred
                    ),
                    None,
                )
            if hit is None:
                continue
            xs.append(rate)
            bers.append(hit["ber"])
            afs.append(hit["mean_af_db"])
        if not xs:
            continue
        axes[0].semilogy(xs, np.maximum(bers, 1e-6), color=color, marker=marker, label=pred)
        axes[1].plot(xs, afs, color=color, marker=marker, label=pred)
    axes[0].set_xlabel("Turn rate (deg/s)")
    axes[0].set_ylabel("BER @ 20 dB")
    axes[0].set_title("BER vs turning severity")
    axes[0].legend(fontsize=8)
    axes[1].set_xlabel("Turn rate (deg/s)")
    axes[1].set_ylabel("Mean AF (dB)")
    axes[1].set_title("Array factor vs turning severity")
    axes[1].legend(fontsize=8)
    fig.suptitle("Synthetic complement (not headline DeepSense result)", y=1.02)
    fig.tight_layout()
    stem = "fig22_ber_af_vs_turn_rate"
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{stem}.pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {stem}")
    out = {"turn_sweep": rows, "brake": brake_rows}
    (ROOT / "results" / "synthetic_severity.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
if __name__ == "__main__":
    main()
````

## File: scripts/train_adaptive_ridge.py
````python
"""Fit and persist the learned adaptive-ridge model (src.adaptive.LearnedRidgeSelector).
Run once (or whenever the PHY numerology changes) before setting
``SimConfig(adaptive_ridge_mode="learned")`` in main.py:
    python -m scripts.train_adaptive_ridge
Produces ``models/adaptive_ridge_gbr.pkl``, loaded automatically by
``src.adaptive.ridge_from_features``.
"""
from __future__ import annotations
from pathlib import Path
from src.adaptive import LearnedRidgeSelector, calibrate_ridge_mapping
from src.config import SimConfig
ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "models" / "adaptive_ridge_gbr.pkl"
def main() -> None:
    config = SimConfig(n_monte_carlo=1)
    print("Running (velocity x SNR) grid search for adaptive-ridge calibration...")
    data = calibrate_ridge_mapping(
        config,
        ridges=(0.01, 0.05, 0.10, 0.20, 0.35, 0.50),
        velocities_kmh=(30.0, 60.0, 90.0, 120.0, 150.0),
        snr_db_values=(5.0, 10.0, 15.0, 20.0, 25.0, 30.0),
        n_trials=12,
        verbose=True,
    )
    print(f"\nCollected {len(data.best_ridge)} calibration rows. Fitting GradientBoostingRegressor...")
    selector = LearnedRidgeSelector().fit(data)
    selector.save(MODEL_PATH)
    print(f"Saved learned ridge model to {MODEL_PATH}")
    print("\nSanity check against a few held-out (fd_rms, SNR, v) points:")
    for fd, snr, v in [(500.0, 20.0, 60.0), (2200.0, 20.0, 120.0), (1000.0, 10.0, 90.0)]:
        print(f"  fd={fd:6.0f} Hz  SNR={snr:5.1f} dB  v={v:5.0f} km/h  ->  ridge={selector.predict(fd, snr, v):.4f}")
if __name__ == "__main__":
    main()
````

## File: scripts/train_gps_predictor.py
````python
"""Train horizon-conditioned multi-task GRU GPS predictors.
Default paper checkpoint: train 36+38, validate on 39 (multi-horizon).
Sanity checkpoint: train 36, validate on 38.
Ablations:
  - single-horizon (H=1 only): ``models/gps_gru_h1.pth``
  - urban->urban 38->39: ``models/gps_gru_38to39.pth``
  - hybrid residual CTR+GRU: ``models/gps_gru_hybrid.pth``
    python -m scripts.train_gps_predictor
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from src.config import SimConfig
from src.data_generator import load_windows_npz, save_windows_npz, windows_from_trajectory
from src.hybrid_predictor import evaluate_hybrid_predictions, train_hybrid_residual_gru
from src.ml_predictor import (
    checkpoint_is_sincos,
    evaluate_predictions,
    load_checkpoint,
    save_checkpoint,
    train_multitask_gru,
)
from src.predictive_simulation import load_or_build_trajectory
ROOT = Path(__file__).resolve().parent.parent
ML_DIR = ROOT / "data" / "ml"
MODEL_PATH = ROOT / "models" / "gps_gru.pth"
MODEL_36TO38 = ROOT / "models" / "gps_gru_36to38.pth"
MODEL_H1 = ROOT / "models" / "gps_gru_h1.pth"
MODEL_38TO39 = ROOT / "models" / "gps_gru_38to39.pth"
MODEL_HYBRID = ROOT / "models" / "gps_gru_hybrid.pth"
def _is_sincos_ckpt(path: Path) -> bool:
    """True if ``path`` is a saved sin/cos-azimuth checkpoint (safe to reuse)."""
    return checkpoint_is_sincos(path)
def _is_hybrid_ckpt(path: Path) -> bool:
    """True if ``path`` is a saved hybrid residual CTR+GRU checkpoint."""
    meta_path = path.with_suffix(".json")
    if not path.exists() or not meta_path.exists():
        return False
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return (
        bool(meta.get("horizon_conditioned"))
        and meta.get("azimuth_encoding") == "sincos"
        and meta.get("predictor_kind") == "hybrid_residual_ctr"
    )
def _cross(meta: dict, key: str) -> dict | None:
    value = (meta.get("cross_scenario") or {}).get(key)
    return value if isinstance(value, dict) else None
def _load_or_build(short: str, scenario: str, window: int, gps_rate_hz: float):
    npz = ML_DIR / f"{short}_train.npz"
    if npz.exists():
        try:
            return load_windows_npz(npz)
        except ValueError as exc:
            print(f"Stale window cache {npz}: {exc}\nRebuilding.", flush=True)
            npz.unlink(missing_ok=True)
    frame = load_or_build_trajectory(ROOT, scenario)
    x, y, idx, h = windows_from_trajectory(frame, window=window, gps_rate_hz=gps_rate_hz)
    save_windows_npz(
        npz, x, y, idx, horizons_s=h, scenario_name=scenario, window=window
    )
    return x, y, idx, h
def _windows_h1(scenario: str, window: int, gps_rate_hz: float):
    """In-memory single-horizon windows; does not overwrite multi-horizon npz."""
    frame = load_or_build_trajectory(ROOT, scenario)
    return windows_from_trajectory(
        frame,
        window=window,
        gps_rate_hz=gps_rate_hz,
        horizon_steps=(1,),
    )
def main() -> None:
    cfg = SimConfig()
    window = cfg.history_window_samples
    rate = cfg.gps_update_rate_hz
    x36, y36, _, h36 = _load_or_build("s36", "scenario36", window, rate)
    x38, y38, _, h38 = _load_or_build("s38", "scenario38", window, rate)
    x39, y39, _, h39 = _load_or_build("s39", "scenario39", window, rate)
    if x36.shape[0] == 0 or x38.shape[0] == 0:
        raise SystemExit("Need Scenario 36 and 38 windows. Run scripts.build_gps_windows first.")
    # Sanity: train 36 -> val 38 (compare against pre-horizon-fix campaign).
    if _is_sincos_ckpt(MODEL_36TO38):
        print(f"Skipping sanity train; reusing {MODEL_36TO38}", flush=True)
        model_s, meta_s = load_checkpoint(MODEL_36TO38)
        metrics_36to38 = _cross(meta_s, "train36_test38")
        if metrics_36to38 is None:
            metrics_36to38 = evaluate_predictions(model_s, x38, y38, meta_s, horizons_s=h38)
            meta_s["cross_scenario"] = {"train36_test38": metrics_36to38}
            save_checkpoint(MODEL_36TO38, model_s, meta_s)
    else:
        print(f"Sanity train on 36 ({x36.shape[0]}), validate on 38 ({x38.shape[0]})", flush=True)
        model_s, meta_s = train_multitask_gru(
            x36,
            y36,
            horizons_s=h36,
            val_features=x38,
            val_targets=y38,
            val_horizons_s=h38,
            epochs=25,
            batch_size=256,
            seed=cfg.rng_seed,
            horizon_ref_s=1.0 / rate,
        )
        save_checkpoint(MODEL_36TO38, model_s, meta_s)
        metrics_36to38 = evaluate_predictions(model_s, x38, y38, meta_s, horizons_s=h38)
        print("Held-out Scenario 38:", json.dumps(metrics_36to38, indent=2), flush=True)
        meta_s["cross_scenario"] = {"train36_test38": metrics_36to38}
        save_checkpoint(MODEL_36TO38, model_s, meta_s)
        print(f"Saved sanity checkpoint to {MODEL_36TO38}", flush=True)
    # Paper default: train 36+38 -> val 39.
    if x39.shape[0] == 0:
        print("Scenario 39 missing; saving 36-only model as default gps_gru.pth")
        save_checkpoint(MODEL_PATH, model_s, meta_s)
        return
    if _is_sincos_ckpt(MODEL_PATH):
        print(f"Skipping paper train; reusing {MODEL_PATH}", flush=True)
        model, meta = load_checkpoint(MODEL_PATH)
        metrics_39 = _cross(meta, "train36plus38_test39")
        metrics_38_id = _cross(meta, "train36plus38_test38")
        if metrics_39 is None:
            metrics_39 = evaluate_predictions(model, x39, y39, meta, horizons_s=h39)
        if metrics_38_id is None:
            metrics_38_id = evaluate_predictions(model, x38, y38, meta, horizons_s=h38)
        meta["cross_scenario"] = {
            "train36_test38": metrics_36to38,
            "train36plus38_test39": metrics_39,
            "train36plus38_test38": metrics_38_id,
        }
    else:
        x_train = np.concatenate([x36, x38], axis=0)
        y_train = np.concatenate([y36, y38], axis=0)
        h_train = np.concatenate([h36, h38], axis=0)
        print(
            f"Paper train on 36+38 ({x_train.shape[0]} windows), validate on 39 ({x39.shape[0]})",
            flush=True,
        )
        model, meta = train_multitask_gru(
            x_train,
            y_train,
            horizons_s=h_train,
            val_features=x39,
            val_targets=y39,
            val_horizons_s=h39,
            epochs=25,
            batch_size=256,
            seed=cfg.rng_seed,
            horizon_ref_s=1.0 / rate,
        )
        save_checkpoint(MODEL_PATH, model, meta)
        metrics_39 = evaluate_predictions(model, x39, y39, meta, horizons_s=h39)
        metrics_38_id = evaluate_predictions(model, x38, y38, meta, horizons_s=h38)
        print("Held-out Scenario 39:", json.dumps(metrics_39, indent=2), flush=True)
        print("In-distribution Scenario 38:", json.dumps(metrics_38_id, indent=2), flush=True)
        meta["cross_scenario"] = {
            "train36_test38": metrics_36to38,
            "train36plus38_test39": metrics_39,
            "train36plus38_test38": metrics_38_id,
        }
        path = save_checkpoint(MODEL_PATH, model, meta)
        print(f"Saved default (train 36+38) model to {path}", flush=True)
    # Ablation: single-horizon (H=1) only, same 36+38 -> 39 split.
    print("\n=== Ablation: single-horizon H=1 train 36+38 -> 39 ===", flush=True)
    if _is_sincos_ckpt(MODEL_H1):
        print(f"Skipping H=1 train; reusing {MODEL_H1}", flush=True)
        model_h1, meta_h1 = load_checkpoint(MODEL_H1)
        metrics_h1 = _cross(meta_h1, "train36plus38_test39_h1")
        if metrics_h1 is None:
            x36_h1, y36_h1, _, h36_h1 = _windows_h1("scenario36", window, rate)
            x38_h1, y38_h1, _, h38_h1 = _windows_h1("scenario38", window, rate)
            x39_h1, y39_h1, _, h39_h1 = _windows_h1("scenario39", window, rate)
            metrics_h1 = evaluate_predictions(model_h1, x39_h1, y39_h1, meta_h1, horizons_s=h39_h1)
            meta_h1.setdefault("cross_scenario", {})["train36plus38_test39_h1"] = metrics_h1
            save_checkpoint(MODEL_H1, model_h1, meta_h1)
    else:
        x36_h1, y36_h1, _, h36_h1 = _windows_h1("scenario36", window, rate)
        x38_h1, y38_h1, _, h38_h1 = _windows_h1("scenario38", window, rate)
        x39_h1, y39_h1, _, h39_h1 = _windows_h1("scenario39", window, rate)
        x_h1 = np.concatenate([x36_h1, x38_h1], axis=0)
        y_h1 = np.concatenate([y36_h1, y38_h1], axis=0)
        h_h1 = np.concatenate([h36_h1, h38_h1], axis=0)
        print(
            f"H=1 train on 36+38 ({x_h1.shape[0]} windows), validate on 39 ({x39_h1.shape[0]})",
            flush=True,
        )
        model_h1, meta_h1 = train_multitask_gru(
            x_h1,
            y_h1,
            horizons_s=h_h1,
            val_features=x39_h1,
            val_targets=y39_h1,
            val_horizons_s=h39_h1,
            epochs=25,
            batch_size=256,
            seed=cfg.rng_seed,
            horizon_ref_s=1.0 / rate,
        )
        save_checkpoint(MODEL_H1, model_h1, meta_h1)
        metrics_h1 = evaluate_predictions(model_h1, x39_h1, y39_h1, meta_h1, horizons_s=h39_h1)
        print("H=1 held-out Scenario 39:", json.dumps(metrics_h1, indent=2), flush=True)
        meta_h1["cross_scenario"] = {
            "train36plus38_test39_h1": metrics_h1,
            "train36plus38_test39_multih": metrics_39,
        }
        meta_h1["horizon_steps"] = [1]
        save_checkpoint(MODEL_H1, model_h1, meta_h1)
        print(f"Saved single-horizon ablation to {MODEL_H1}", flush=True)
    # Ablation: urban-only train 38 -> test 39 (multi-horizon).
    print("\n=== Ablation: urban->urban train 38 -> 39 ===", flush=True)
    if _is_sincos_ckpt(MODEL_38TO39):
        print(f"Skipping urban 38->39 train; reusing {MODEL_38TO39}", flush=True)
        model_u, meta_u = load_checkpoint(MODEL_38TO39)
        metrics_38to39 = _cross(meta_u, "train38_test39")
        if metrics_38to39 is None:
            metrics_38to39 = evaluate_predictions(model_u, x39, y39, meta_u, horizons_s=h39)
            meta_u.setdefault("cross_scenario", {})["train38_test39"] = metrics_38to39
            save_checkpoint(MODEL_38TO39, model_u, meta_u)
    else:
        print(f"Urban train on 38 ({x38.shape[0]}), validate on 39 ({x39.shape[0]})", flush=True)
        model_u, meta_u = train_multitask_gru(
            x38,
            y38,
            horizons_s=h38,
            val_features=x39,
            val_targets=y39,
            val_horizons_s=h39,
            epochs=25,
            batch_size=256,
            seed=cfg.rng_seed,
            horizon_ref_s=1.0 / rate,
        )
        save_checkpoint(MODEL_38TO39, model_u, meta_u)
        metrics_38to39 = evaluate_predictions(model_u, x39, y39, meta_u, horizons_s=h39)
        print("Urban 38->39 held-out Scenario 39:", json.dumps(metrics_38to39, indent=2), flush=True)
        meta_u["cross_scenario"] = {
            "train38_test39": metrics_38to39,
            "train36plus38_test39": metrics_39,
        }
        save_checkpoint(MODEL_38TO39, model_u, meta_u)
        print(f"Saved urban->urban ablation to {MODEL_38TO39}", flush=True)
    # Fold ablation offline metrics into the paper checkpoint JSON for summaries.
    meta["cross_scenario"]["train36plus38_test39_h1"] = metrics_h1
    meta["cross_scenario"]["train38_test39"] = metrics_38to39
    save_checkpoint(MODEL_PATH, model, meta)
    # Hybrid residual: linear CTR baseline + GRU correction (same 36+38 -> 39 split).
    print("\n=== Hybrid residual CTR+GRU train 36+38 -> 39 ===", flush=True)
    x_train = np.concatenate([x36, x38], axis=0)
    y_train = np.concatenate([y36, y38], axis=0)
    h_train = np.concatenate([h36, h38], axis=0)
    if _is_hybrid_ckpt(MODEL_HYBRID):
        print(f"Skipping hybrid train; reusing {MODEL_HYBRID}", flush=True)
        model_h, meta_h = load_checkpoint(MODEL_HYBRID)
        metrics_hybrid = _cross(meta_h, "train36plus38_test39_hybrid")
        if metrics_hybrid is None:
            metrics_hybrid = evaluate_hybrid_predictions(
                model_h, x39, y39, meta_h, horizons_s=h39
            )
            meta_h.setdefault("cross_scenario", {})["train36plus38_test39_hybrid"] = metrics_hybrid
            save_checkpoint(MODEL_HYBRID, model_h, meta_h)
    else:
        print(
            f"Hybrid train on 36+38 ({x_train.shape[0]} windows), validate on 39 ({x39.shape[0]})",
            flush=True,
        )
        model_h, meta_h = train_hybrid_residual_gru(
            x_train,
            y_train,
            horizons_s=h_train,
            val_features=x39,
            val_targets=y39,
            val_horizons_s=h39,
            epochs=25,
            batch_size=256,
            seed=cfg.rng_seed,
            horizon_ref_s=1.0 / rate,
            gps_dt_s=1.0 / rate,
        )
        save_checkpoint(MODEL_HYBRID, model_h, meta_h)
        metrics_hybrid = evaluate_hybrid_predictions(model_h, x39, y39, meta_h, horizons_s=h39)
        print("Hybrid held-out Scenario 39:", json.dumps(metrics_hybrid, indent=2), flush=True)
        meta_h["cross_scenario"] = {
            "train36plus38_test39_hybrid": metrics_hybrid,
            "train36plus38_test39_multih": metrics_39,
        }
        save_checkpoint(MODEL_HYBRID, model_h, meta_h)
        print(f"Saved hybrid residual checkpoint to {MODEL_HYBRID}", flush=True)
    meta["cross_scenario"]["train36plus38_test39_hybrid"] = metrics_hybrid
    save_checkpoint(MODEL_PATH, model, meta)
    print("Training complete.", flush=True)
if __name__ == "__main__":
    main()
````

## File: scripts/train_radar_bias.py
````python
"""Fit reactive and split-precomp radar bias calibrators; plot vs CRLB.
    python -m scripts.train_radar_bias
Writes ``models/radar_bias_ridge.pkl`` and ``models/radar_bias_split.pkl``
plus ``fig25_bias_calibration``.  Does **not** enable the pickle in default
Phase 1 (headline tables stay uncorrected).
"""
from __future__ import annotations
import sys
from dataclasses import replace
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.bias_calibration import RadarBiasCalibrator, collect_calibration_data
from src.config import SimConfig
from src.simulation import run_monte_carlo
FIG_DIR = ROOT / "results" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
MODEL_REACTIVE = ROOT / "models" / "radar_bias_ridge.pkl"
MODEL_SPLIT = ROOT / "models" / "radar_bias_split.pkl"
def main() -> None:
    config = SimConfig(n_monte_carlo=1, radar_bias_model_path=None)
    snrs = (10.0, 15.0, 20.0, 25.0, 30.0)
    n_per = 40
    print("Collecting reactive calibration trials...")
    data_r = collect_calibration_data(
        config, snr_db_values=snrs, n_trials_per_point=n_per, trial_mode="reactive"
    )
    cal_r = RadarBiasCalibrator().fit(data_r)
    cal_r.save(MODEL_REACTIVE)
    print(f"Saved {MODEL_REACTIVE}")
    print("Collecting split-precomp calibration trials...")
    data_s = collect_calibration_data(
        config, snr_db_values=snrs, n_trials_per_point=n_per, trial_mode="split"
    )
    cal_s = RadarBiasCalibrator().fit(data_s)
    cal_s.save(MODEL_SPLIT)
    print(f"Saved {MODEL_SPLIT}")
    # Companion Monte Carlo: uncorrected vs reactive-corrected (not headline Phase 1).
    print("Monte Carlo: uncorrected vs bias-corrected (companion)...")
    cfg_base = SimConfig(
        use_iterative_equalizer=True,
        adaptive_ridge=False,
        radar_bias_model_path=None,
        n_monte_carlo=int(__import__("os").environ.get("OTFS_MC_TRIALS", "80")),
    )
    res_raw = run_monte_carlo(cfg_base, verbose=True, collect_snapshot=False)
    res_corr = run_monte_carlo(
        replace(cfg_base, radar_bias_model_path=str(MODEL_REACTIVE)),
        verbose=True,
        collect_snapshot=False,
    )
    fig, ax = plt.subplots(figsize=(5.6, 3.8))
    ax.semilogy(res_raw.snr_db, np.maximum(res_raw.range_rmse_m, 1e-3), "o-", color="#9b2d30", label="Uncorrected")
    ax.semilogy(
        res_corr.snr_db,
        np.maximum(res_corr.range_rmse_m, 1e-3),
        "s--",
        color="#1f4e79",
        label="Bias-corrected",
    )
    crlb = res_raw.extra.get("crlb_range_m")
    if crlb is not None and len(crlb):
        ax.semilogy(res_raw.snr_db, np.maximum(crlb, 1e-4), ":", color="#2a9d8f", label="CRLB (range)")
    ax.set_xlabel("SNR (dB)")
    ax.set_ylabel("Range RMSE (m)")
    ax.set_title("Radar bias calibrator (companion, not Phase-1 headline)")
    ax.legend()
    fig.tight_layout()
    stem = "fig25_bias_calibration"
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{stem}.pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {stem}")
    r_bias, v_bias = cal_r.predict_bias(0.25, 0.25, 20.0)
    print(f"Reactive example correction @20 dB: {r_bias:+.3f} m, {v_bias:+.3f} m/s")
if __name__ == "__main__":
    main()
````

## File: src/__init__.py
````python
"""OTFS-ISAC physical-layer simulation package for high-mobility V2V."""
````

## File: src/adaptive.py
````python
"""Adaptive MMSE-ridge selection from an estimated Delay-Doppler spread.
Two selectors are available:
* :func:`ridge_from_doppler_spread` -- the original closed-form degree-2
  polynomial in Doppler spread only.  Report Fig. 6 shows this
  under-performs a fixed ridge at every tested speed (over-regularizes),
  so it is kept as the default / ablation baseline.
* :class:`LearnedRidgeSelector` -- a scikit-learn regressor (gradient-
  boosted trees by default) trained on three features (Doppler spread,
  SNR, relative velocity) rather than Doppler spread alone, fit directly
  against the BER-minimizing ridge found by :func:`calibrate_ridge_mapping`.
  Persisted under ``models/`` so a paper run does not need to recalibrate
  from scratch.  Falls back to the polynomial if sklearn is missing or
  the model has not been trained.
"""
from __future__ import annotations
import pickle
from dataclasses import dataclass, replace
from pathlib import Path
import numpy as np
from src.config import SimConfig
from src.otfs_modem import ComplexArray
# poly(fd_rms_hz) = c2 * fd^2 + c1 * fd + c0
# Seeded so ridge ≈ 0.03 at 500 Hz, 0.05 at 1 kHz, 0.10 at 2.2 kHz, 0.18 at 2.8 kHz.
RIDGE_POLY_COEFFS: tuple[float, float, float] = (
    2.142857142857e-8,
    8.214285714286e-6,
    0.02275,
)
RIDGE_MIN: float = 0.01
RIDGE_MAX: float = 0.50
def estimate_doppler_spread(h_est: ComplexArray, config: SimConfig) -> float:
    """RMS Doppler spread (Hz) of a sparse DD channel estimate.
    Second moment of |h_est|^2 along the Doppler axis, using wrapped
    (signed) Doppler bin indices.
    """
    power = np.abs(h_est) ** 2
    p_k = np.sum(power, axis=0)
    total = float(np.sum(p_k))
    if total <= 1e-30:
        return 0.0
    p_k = p_k / total
    n = config.N
    k = np.arange(n, dtype=np.float64)
    k_signed = np.where(k >= n / 2.0, k - n, k)
    doppler_hz = k_signed * config.doppler_resolution_hz
    mean = float(np.sum(p_k * doppler_hz))
    rms = float(np.sqrt(max(np.sum(p_k * (doppler_hz - mean) ** 2), 0.0)))
    return rms
def ridge_from_doppler_spread(
    doppler_spread_hz: float,
    coeffs: tuple[float, float, float] = RIDGE_POLY_COEFFS,
) -> float:
    """Predict a Wiener ridge from RMS Doppler spread (Hz)."""
    fd = float(doppler_spread_hz)
    c2, c1, c0 = coeffs
    ridge = c2 * fd * fd + c1 * fd + c0
    return float(np.clip(ridge, RIDGE_MIN, RIDGE_MAX))
@dataclass
class CalibrationData:
    """Grid-search output: one row per (velocity, SNR) cell."""
    fd_rms_hz: np.ndarray
    snr_db: np.ndarray
    velocity_kmh: np.ndarray
    best_ridge: np.ndarray
    @property
    def features(self) -> np.ndarray:
        """Design matrix ``[fd_rms_hz, snr_db, velocity_kmh]``, shape (n, 3)."""
        return np.column_stack([self.fd_rms_hz, self.snr_db, self.velocity_kmh])
def calibrate_ridge_mapping(
    config: SimConfig,
    *,
    ridges: tuple[float, ...] = (0.01, 0.05, 0.10, 0.20, 0.50),
    velocities_kmh: tuple[float, ...] = (30.0, 60.0, 90.0, 120.0, 150.0),
    snr_db_values: tuple[float, ...] = (5.0, 10.0, 15.0, 20.0, 25.0, 30.0),
    n_trials: int = 8,
    verbose: bool = True,
) -> CalibrationData:
    """Grid-search the BER-minimizing ridge over (velocity x SNR).
    Unlike the original single-SNR, single-feature sweep, this varies both
    velocity and SNR so :class:`LearnedRidgeSelector` can learn the joint
    dependence the closed-form polynomial could not represent.  Offline
    helper -- not run by ``main.py``.
    """
    from src.channel import HighMobilityChannel
    from src.otfs_modem import OTFSDemodulator, OTFSModulator
    from src.simulation import run_single_trial
    rows: list[tuple[float, float, float, float]] = []  # (fd_rms, snr, v, best_ridge)
    for vel in velocities_kmh:
        for snr_db in snr_db_values:
            best_ber = 1.0
            best_r = ridges[0]
            best_fd = 0.0
            for ridge in ridges:
                cfg = replace(
                    config,
                    target_velocity_kmh=float(vel),
                    mmse_ridge=float(ridge),
                    adaptive_ridge=False,
                    n_monte_carlo=n_trials,
                )
                mod = OTFSModulator(cfg)
                dem = OTFSDemodulator(cfg)
                ch = HighMobilityChannel(cfg)
                rng = np.random.default_rng(cfg.rng_seed)
                bit_errors = 0
                n_bits = 0
                fd_acc = 0.0
                for _ in range(n_trials):
                    rec, _tx, _y = run_single_trial(
                        mod, dem, ch, snr_db, rng, config=cfg
                    )
                    bit_errors += rec.n_bit_errors
                    n_bits += rec.n_bits
                    fd_acc += rec.doppler_spread_hz
                ber = bit_errors / max(n_bits, 1)
                fd_mean = fd_acc / max(n_trials, 1)
                if verbose:
                    print(
                        f"  v={vel:5.0f} km/h  SNR={snr_db:5.1f} dB  ridge={ridge:.2f}  "
                        f"BER={ber:.4e}  fd_rms={fd_mean:.1f} Hz"
                    )
                if ber < best_ber:
                    best_ber = ber
                    best_r = ridge
                    best_fd = fd_mean
            rows.append((best_fd, float(snr_db), float(vel), best_r))
            if verbose:
                print(
                    f"  -> v={vel:.0f} km/h SNR={snr_db:.1f} dB  best ridge={best_r:.2f} "
                    f"at fd_rms={best_fd:.1f} Hz\n"
                )
    fd = np.array([r[0] for r in rows], dtype=np.float64)
    snr = np.array([r[1] for r in rows], dtype=np.float64)
    vel_arr = np.array([r[2] for r in rows], dtype=np.float64)
    ridge_star = np.array([r[3] for r in rows], dtype=np.float64)
    return CalibrationData(
        fd_rms_hz=fd, snr_db=snr, velocity_kmh=vel_arr, best_ridge=ridge_star
    )
class LearnedRidgeSelector:
    """Learned (fd_rms, SNR, velocity) -> optimal MMSE ridge regressor.
    Default model is a small gradient-boosted-tree regressor.  Falls back
    to :func:`ridge_from_doppler_spread` if scikit-learn is unavailable or
    the model has not been fit/loaded.
    """
    def __init__(self) -> None:
        self._model = None
        self._fitted = False
    def fit(self, data: CalibrationData) -> "LearnedRidgeSelector":
        try:
            from sklearn.ensemble import GradientBoostingRegressor
        except ImportError as exc:  # pragma: no cover - environment dependent
            raise RuntimeError(
                "scikit-learn is required to fit LearnedRidgeSelector; "
                "install it or continue using ridge_from_doppler_spread()."
            ) from exc
        model = GradientBoostingRegressor(
            n_estimators=150,
            max_depth=3,
            learning_rate=0.08,
            subsample=0.9,
            random_state=2026,
        )
        model.fit(data.features, np.clip(data.best_ridge, RIDGE_MIN, RIDGE_MAX))
        self._model = model
        self._fitted = True
        return self
    def predict(self, fd_rms_hz: float, snr_db: float, velocity_kmh: float) -> float:
        """Predict a ridge; falls back to the polynomial if unfit."""
        if not self._fitted or self._model is None:
            return ridge_from_doppler_spread(fd_rms_hz)
        x = np.array([[fd_rms_hz, snr_db, velocity_kmh]], dtype=np.float64)
        ridge = float(self._model.predict(x)[0])
        return float(np.clip(ridge, RIDGE_MIN, RIDGE_MAX))
    def save(self, path: str | Path) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("wb") as f:
            pickle.dump({"model": self._model, "fitted": self._fitted}, f)
    @classmethod
    def load(cls, path: str | Path) -> "LearnedRidgeSelector":
        selector = cls()
        path = Path(path)
        if not path.exists():
            return selector  # unfitted -> predict() falls back to the polynomial
        with path.open("rb") as f:
            state = pickle.load(f)
        selector._model = state.get("model")
        selector._fitted = bool(state.get("fitted", False))
        return selector
_REPO_ROOT = Path(__file__).resolve().parent.parent
_DEFAULT_MODEL_PATH = _REPO_ROOT / "models" / "adaptive_ridge_gbr.pkl"
_default_selector: LearnedRidgeSelector | None = None
def ridge_from_features(
    fd_rms_hz: float,
    snr_db: float,
    velocity_kmh: float,
    *,
    model_path: str | Path = _DEFAULT_MODEL_PATH,
) -> float:
    """Predict a ridge from (Doppler spread, SNR, velocity).
    Loads :class:`LearnedRidgeSelector` from ``model_path`` on first use.
    Falls back to :func:`ridge_from_doppler_spread` if no trained model
    file exists yet -- run ``python -m scripts.train_adaptive_ridge`` once
    to enable it.
    """
    global _default_selector
    if _default_selector is None:
        _default_selector = LearnedRidgeSelector.load(model_path)
    return _default_selector.predict(fd_rms_hz, snr_db, velocity_kmh)
````

## File: src/array_factor.py
````python
"""Analog ULA array factor for GPS-steered mmWave beams.
``SimConfig.tx_gain_dbi`` / ``rx_gain_dbi`` remain the *element* (or
boresight) gains.  This module supplies the additional power multiplier
``|AF(θ)|^2`` when the array is steered to a predicted azimuth.
"""
from __future__ import annotations
import numpy as np
def ula_power_gain(
    theta_true_rad: float,
    theta_steer_rad: float,
    n_elements: int = 8,
    d_over_lambda: float = 0.5,
) -> float:
    """Two-way-ready *one-way* ULA power gain relative to boresight.
    Returns 1 when the steer angle matches the true azimuth (or when
    ``n_elements < 2``).  Both the communication and radar links should
    multiply their power gains by this factor once per end, i.e. typically
    ``gain_tx * gain_rx``.
    """
    n = max(int(n_elements), 1)
    if n < 2:
        return 1.0
    psi = (
        2.0
        * np.pi
        * float(d_over_lambda)
        * (np.sin(float(theta_true_rad)) - np.sin(float(theta_steer_rad)))
    )
    half = 0.5 * psi
    if abs(np.sin(half)) < 1e-12:
        af = 1.0
    else:
        af = float(np.sin(n * half) / (n * np.sin(half)))
    return float(abs(af) ** 2)
````

## File: src/bias_calibration.py
````python
"""Learned correction for the radar estimator's systematic (quarter-bin) bias.
The technical report's Table 4 shows RMSE sitting ~9-9.5x the CRLB at high
SNR while IQR stays tight (0.27 m at 30 dB) -- i.e. the gap to the CRLB is
dominated by a *systematic* bias, not thermal scatter.  The parabolic/
quadratic sub-bin interpolators in ``src/isac_estimator.py`` are the likely
source.  This module learns the correction from Monte Carlo trials where
ground truth is known, using ridge regression on fractional bin position
and SNR -- quantities the receiver already has at inference time.
Usage
-----
1. Generate a calibration set with :func:`collect_calibration_data`.
2. Fit with :class:`RadarBiasCalibrator` and :meth:`save`.
3. Set ``SimConfig.radar_bias_model_path`` (or call :meth:`correct` directly)
   to subtract the learned bias from a fresh :class:`RadarEstimate`.
A model trained on reactive ``run_single_trial`` peaks does not automatically
transfer to split-precomp residuals near DC; retrain for that regime if
needed.
"""
from __future__ import annotations
import pickle
from dataclasses import dataclass
from pathlib import Path
import numpy as np
from src.config import SimConfig
from src.isac_estimator import RadarEstimate
@dataclass
class BiasCalibrationData:
    """One row per Monte Carlo trial: features + signed estimation error."""
    delay_bins_frac: np.ndarray  # fractional part of the estimated delay bin
    doppler_bins_frac: np.ndarray  # fractional part of the estimated Doppler bin
    snr_db: np.ndarray
    range_error_m: np.ndarray
    velocity_error_mps: np.ndarray
    @property
    def range_features(self) -> np.ndarray:
        return np.column_stack([self.delay_bins_frac, self.snr_db])
    @property
    def velocity_features(self) -> np.ndarray:
        return np.column_stack([self.doppler_bins_frac, self.snr_db])
def collect_calibration_data(
    config: SimConfig,
    *,
    snr_db_values: tuple[float, ...] = (10.0, 15.0, 20.0, 25.0, 30.0),
    n_trials_per_point: int = 60,
    trial_mode: str = "reactive",
) -> BiasCalibrationData:
    """Run Monte Carlo trials with known ground truth and record raw errors.
    ``trial_mode``:
      - ``"reactive"``: :func:`src.simulation.run_single_trial`
      - ``"split"``: predictive trial with split pre-compensation (near-DC residuals)
    """
    from src.channel import HighMobilityChannel
    from src.gps_predictor import prediction_from_state
    from src.otfs_modem import OTFSDemodulator, OTFSModulator
    from src.simulation import run_predictive_trial, run_single_trial
    mod = OTFSModulator(config)
    dem = OTFSDemodulator(config)
    ch = HighMobilityChannel(config)
    rng = np.random.default_rng(config.rng_seed + 777)
    delay_frac: list[float] = []
    doppler_frac: list[float] = []
    snrs: list[float] = []
    range_err: list[float] = []
    vel_err: list[float] = []
    mode = str(trial_mode).lower()
    for snr_db in snr_db_values:
        for _ in range(n_trials_per_point):
            if mode in ("split", "split_precomp", "predictive"):
                # Oracle kinematics for residual-near-DC collection only.
                pred = prediction_from_state(
                    config.carrier_freq_hz,
                    config.target_range_m,
                    config.target_velocity_mps,
                    config.prediction_horizon_s,
                    0.0,
                )
                rec, _tx, _y = run_predictive_trial(
                    mod,
                    dem,
                    ch,
                    snr_db,
                    rng,
                    pred,
                    config=config,
                    precomp_mode="split",
                )
            else:
                rec, _tx, _y = run_single_trial(mod, dem, ch, snr_db, rng, config=config)
            delay_frac.append(float(rec.radar.delay_bins % 1.0))
            doppler_frac.append(float(rec.radar.doppler_bins % 1.0))
            snrs.append(float(rec.radar_snr_db))
            range_err.append(float(rec.range_error_m))
            vel_err.append(float(rec.velocity_error_mps))
    return BiasCalibrationData(
        delay_bins_frac=np.asarray(delay_frac),
        doppler_bins_frac=np.asarray(doppler_frac),
        snr_db=np.asarray(snrs),
        range_error_m=np.asarray(range_err),
        velocity_error_mps=np.asarray(vel_err),
    )
class RadarBiasCalibrator:
    """Learned (range bias, velocity bias) predictor, subtracted at inference.
    Two independent ridge regressions predict the expected signed error given
    the estimator's own reported fractional bin position and SNR.  Subtracting
    the prediction is a calibration step, not a new estimator: it never uses
    ground truth at inference time.
    """
    def __init__(self) -> None:
        self._range_model = None
        self._vel_model = None
        self._fitted = False
    def fit(self, data: BiasCalibrationData) -> "RadarBiasCalibrator":
        from sklearn.linear_model import Ridge
        self._range_model = Ridge(alpha=1.0).fit(data.range_features, data.range_error_m)
        self._vel_model = Ridge(alpha=1.0).fit(data.velocity_features, data.velocity_error_mps)
        self._fitted = True
        return self
    def predict_bias(
        self, delay_bins_frac: float, doppler_bins_frac: float, snr_db: float
    ) -> tuple[float, float]:
        """Return (predicted range bias in m, predicted velocity bias in m/s)."""
        if not self._fitted:
            return 0.0, 0.0
        x_r = np.array([[delay_bins_frac % 1.0, snr_db]], dtype=np.float64)
        x_v = np.array([[doppler_bins_frac % 1.0, snr_db]], dtype=np.float64)
        return (
            float(self._range_model.predict(x_r)[0]),
            float(self._vel_model.predict(x_v)[0]),
        )
    def correct(self, estimate: RadarEstimate, snr_db: float) -> RadarEstimate:
        """Return a bias-corrected copy of a :class:`RadarEstimate`."""
        range_bias, vel_bias = self.predict_bias(
            estimate.delay_bins, estimate.doppler_bins, snr_db
        )
        return RadarEstimate(
            range_m=estimate.range_m - range_bias,
            velocity_mps=estimate.velocity_mps - vel_bias,
            delay_s=estimate.delay_s,
            doppler_hz=estimate.doppler_hz,
            delay_bins=estimate.delay_bins,
            doppler_bins=estimate.doppler_bins,
            peak_magnitude=estimate.peak_magnitude,
        )
    def save(self, path: str | Path) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("wb") as f:
            pickle.dump(
                {"range_model": self._range_model, "vel_model": self._vel_model, "fitted": self._fitted},
                f,
            )
    @classmethod
    def load(cls, path: str | Path) -> "RadarBiasCalibrator":
        calibrator = cls()
        path = Path(path)
        if not path.exists():
            return calibrator
        with path.open("rb") as f:
            state = pickle.load(f)
        calibrator._range_model = state.get("range_model")
        calibrator._vel_model = state.get("vel_model")
        calibrator._fitted = bool(state.get("fitted", False))
        return calibrator
````

## File: src/channel.py
````python
"""High-mobility V2V multipath: separate monostatic-radar and one-way-comm links.
The two receivers share the same transmitted OTFS frame and the same P_tx,
but they are physically distinct:
* RADAR (ego full-duplex, SI-cancelled — an idealization): a single LOS
  self-echo with two-way kinematics τ = 2R/c, ν = 2 v f_c / c and an
  R^{-4} radar-equation voltage gain.
* COMMUNICATION (partner vehicle): 3GPP TDL-D around the *one-way* direct
  path τ = R/c, ν = v f_c / c, with UMi-LOS R^{-2} path loss.
Each receiver adds independent thermal noise k_B T F f_s.
The discrete-time model for P paths at one receiver is
    r[q] = Σ_{i=0}^{P-1}  α_i  s(t_q - τ_i)  exp(j 2π ν_i t_q)  +  w[q]
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from numpy.typing import NDArray
from scipy.fft import fft, fftfreq, ifft
from src.array_factor import ula_power_gain
from src.config import SPEED_OF_LIGHT, SimConfig
from src.gps_predictor import apply_doppler_precompensation
ComplexArray = NDArray[np.complex128]
RealArray = NDArray[np.float64]
def _fractional_delay_linear(x: ComplexArray, delay_samples: float) -> ComplexArray:
    """Delay ``x`` by a (possibly fractional) number of samples.
    Reference single-path implementation used for identity tests.  Monte Carlo
    fading goes through :meth:`HighMobilityChannel.apply_fading` instead.
    """
    if delay_samples < 0.0:
        raise ValueError("delay_samples must be non-negative.")
    n = x.size
    n_pad = int(np.ceil(delay_samples)) + 16
    x_ext = np.concatenate(
        [
            np.zeros(n_pad, dtype=np.complex128),
            x.astype(np.complex128, copy=False),
            np.zeros(n_pad, dtype=np.complex128),
        ]
    )
    freqs = fftfreq(x_ext.size)
    x_del = ifft(fft(x_ext) * np.exp(-1j * 2.0 * np.pi * freqs * delay_samples))
    start = n_pad
    return x_del[start : start + n].astype(np.complex128, copy=False)
def _complex_awgn(shape: tuple[int, ...] | int, variance: float, rng: np.random.Generator) -> ComplexArray:
    """Unitary complex AWGN: E[|w|^2] = ``variance`` (I/Q each variance/2)."""
    sigma = np.sqrt(max(variance, 0.0) / 2.0)
    n = rng.standard_normal(shape) + 1j * rng.standard_normal(shape)
    return (sigma * n).astype(np.complex128)
def scale_to_tx_power(s: ComplexArray, p_tx_w: float) -> ComplexArray:
    """Scale a unit-energy baseband waveform so E[|s|^2] = ``p_tx_w`` watts."""
    avg = float(np.mean(np.abs(s) ** 2))
    if avg <= 0.0:
        raise RuntimeError("Transmit waveform has zero power.")
    return (s * np.sqrt(p_tx_w / avg)).astype(np.complex128, copy=False)
@dataclass
class ChannelRealization:
    """One draw of the *two* physically distinct V2V links.
    Gains are **unit-P_tx voltage gains** (path amplitude for 1 W transmit).
    Physical received power is obtained by scaling the waveform to P_tx first.
    Radar tap models the ego vehicle's own receiver picking up its transmitted
    pilot reflected off the target vehicle (self-interference-cancelled
    full-duplex sensing).  Perfect SI cancellation is an idealization.
    """
    radar_gains: ComplexArray
    radar_delays_s: RealArray
    radar_delays_samples: RealArray
    radar_dopplers_hz: RealArray
    comm_gains: ComplexArray
    comm_delays_s: RealArray
    comm_delays_samples: RealArray
    comm_dopplers_hz: RealArray
    comm_is_los: NDArray[np.bool_]
    blocked: bool = False
    p_tx_w: float = 0.0
    comm_snr_db: float = 0.0
    radar_snr_db: float = 0.0
    extra_loss_db: float = 0.0
    shadow_db: float = 0.0
    azimuth_true_rad: float = 0.0
    azimuth_steer_rad: float = 0.0
    array_power_gain: float = 1.0
class HighMobilityChannel:
    """Time-varying multipath channel with a physical link budget and thermal noise."""
    def __init__(self, config: SimConfig) -> None:
        self.cfg = config
    def realize(
        self,
        rng: np.random.Generator,
        extra_loss_db: float = 0.0,
        azimuth_true_rad: float | None = None,
        azimuth_steer_rad: float | None = None,
    ) -> ChannelRealization:
        """Draw the radar self-echo and the one-way TDL-D communication taps.
        Shadow fading (and optional blockage) is a single per-frame draw
        shared by both links: they observe the same geometry.  P_tx is
        *not* computed here; it is applied in :meth:`apply`.
        ``extra_loss_db`` is added on top of shadow/blockage (used for
        DeepSense ``unit1_pwr*_max-pwr`` relative fading).
        """
        cfg = self.cfg
        blocked = False
        block_loss_db = 0.0
        if cfg.blockage_enabled:
            blocked = bool(rng.random() < cfg.blockage_prob)
            if blocked:
                block_loss_db = float(cfg.nlos_extra_loss_db)
        shadow_db = 0.0
        if cfg.shadow_fading_std_db > 0.0:
            shadow_db = float(rng.normal(0.0, cfg.shadow_fading_std_db))
        link_loss_db = shadow_db + block_loss_db + float(extra_loss_db)
        az_true = 0.0 if azimuth_true_rad is None else float(azimuth_true_rad)
        az_steer = az_true if azimuth_steer_rad is None else float(azimuth_steer_rad)
        af = 1.0
        if cfg.use_array_factor:
            af = ula_power_gain(
                az_true,
                az_steer,
                n_elements=cfg.n_array_elements,
                d_over_lambda=cfg.element_spacing_lambda,
            )
            # Same ULA on both ends: one-way power ~ AF_tx * AF_rx = AF^2.
            af = af * af
        # --- Radar self-echo (two-way, R^{-4}) --------------------------------
        # Idealization: SI-cancelled full-duplex monostatic sensing, unless
        # ``si_cancellation_db`` is finite (leakage added in :meth:`apply`).
        g_radar = np.sqrt(cfg.radar_power_gain(extra_loss_db=link_loss_db) * af)
        radar_phase = rng.uniform(0.0, 2.0 * np.pi)
        radar_gains = np.array([g_radar * np.exp(1j * radar_phase)], dtype=np.complex128)
        radar_delays_s = np.array([cfg.target_delay_s], dtype=np.float64)
        radar_dopplers = np.array([cfg.target_doppler_hz], dtype=np.float64)
        # --- Communication TDL-D (one-way, R^{-2}) ---------------------------
        powers = cfg.tdl_power_linear.copy()
        n_paths = powers.size
        comm_delays_s = cfg.comm_path_delays_s()
        g_comm = np.sqrt(cfg.one_way_power_gain(extra_loss_db=link_loss_db) * af)
        comm_dopplers = np.empty(n_paths, dtype=np.float64)
        comm_gains = np.empty(n_paths, dtype=np.complex128)
        is_los = np.asarray(cfg.tdl_is_los, dtype=bool)
        tap_delay_norm = np.asarray(cfg.tdl_normalized_delay, dtype=np.float64)
        nu_max = cfg.one_way_doppler_hz
        for i in range(n_paths):
            colocated = bool(is_los[i]) or abs(float(tap_delay_norm[i])) < 1e-12
            if colocated:
                comm_dopplers[i] = cfg.one_way_doppler_hz
            else:
                theta = rng.uniform(0.0, 2.0 * np.pi)
                comm_dopplers[i] = nu_max * np.cos(theta)
            if is_los[i]:
                phase = rng.uniform(0.0, 2.0 * np.pi)
                comm_gains[i] = g_comm * np.sqrt(powers[i]) * np.exp(1j * phase)
            else:
                cn = (rng.standard_normal() + 1j * rng.standard_normal()) / np.sqrt(2.0)
                comm_gains[i] = g_comm * np.sqrt(powers[i]) * cn
        return ChannelRealization(
            radar_gains=radar_gains,
            radar_delays_s=radar_delays_s,
            radar_delays_samples=radar_delays_s * cfg.sample_rate_hz,
            radar_dopplers_hz=radar_dopplers,
            comm_gains=comm_gains,
            comm_delays_s=comm_delays_s,
            comm_delays_samples=comm_delays_s * cfg.sample_rate_hz,
            comm_dopplers_hz=comm_dopplers,
            comm_is_los=is_los,
            blocked=blocked,
            extra_loss_db=link_loss_db,
            shadow_db=shadow_db,
            azimuth_true_rad=az_true,
            azimuth_steer_rad=az_steer,
            array_power_gain=af,
        )
    def apply_fading(
        self,
        s: ComplexArray,
        gains: ComplexArray,
        delays_samples: RealArray,
        dopplers_hz: RealArray,
    ) -> ComplexArray:
        """Apply the noiseless linear time-varying multipath operator to ``s``.
        All path delays share one FFT: a phase-shift matrix implements
        ``exp(-j 2π f τ_i)``, then one IFFT and a time-domain Doppler mix.
        """
        cfg = self.cfg
        delays = np.asarray(delays_samples, dtype=np.float64)
        gains_a = np.asarray(gains, dtype=np.complex128)
        dopplers = np.asarray(dopplers_hz, dtype=np.float64)
        n_paths = int(gains_a.size)
        n = int(s.size)
        if n_paths == 0:
            return np.zeros(n, dtype=np.complex128)
        if np.any(delays < 0.0):
            raise ValueError("Path delays must be non-negative.")
        max_delay = float(np.max(delays)) if delays.size else 0.0
        n_pad = int(np.ceil(max_delay)) + 16
        s_ext = np.concatenate(
            [
                np.zeros(n_pad, dtype=np.complex128),
                np.asarray(s, dtype=np.complex128),
                np.zeros(n_pad, dtype=np.complex128),
            ]
        )
        spec = fft(s_ext)
        freqs = fftfreq(s_ext.size)
        phase = np.exp(-1j * 2.0 * np.pi * freqs[:, None] * delays[None, :])
        delayed_ext = ifft(spec[:, None] * phase * gains_a[None, :], axis=0)
        delayed = delayed_ext[n_pad : n_pad + n, :]
        t = np.arange(n, dtype=np.float64) / cfg.sample_rate_hz
        delayed *= np.exp(1j * 2.0 * np.pi * t[:, None] * dopplers[None, :])
        return np.sum(delayed, axis=1).astype(np.complex128, copy=False)
    def _add_si_leakage(self, r_radar_clean: ComplexArray, s_phys: ComplexArray) -> ComplexArray:
        """Add residual full-duplex self-interference at delay 0.
        ``si_cancellation_db`` is the power suppression relative to P_tx.
        None means ideal (no leakage).
        """
        db = self.cfg.si_cancellation_db
        if db is None:
            return r_radar_clean
        leak = 10.0 ** (-float(db) / 20.0)
        return (r_radar_clean + leak * s_phys).astype(np.complex128, copy=False)
    def add_awgn(
        self,
        r_noiseless: ComplexArray,
        rng: np.random.Generator,
        noise_var: float | None = None,
    ) -> tuple[ComplexArray, float]:
        """Add complex AWGN at the thermal noise floor k_B T F f_s.
        Variance does **not** depend on received-signal power.
        """
        variance = float(self.cfg.thermal_noise_var if noise_var is None else noise_var)
        noise = _complex_awgn(r_noiseless.shape, variance, rng)
        return r_noiseless + noise, variance
    def apply(
        self,
        s: ComplexArray,
        snr_db: float,
        rng: np.random.Generator,
        realization: ChannelRealization | None = None,
        p_tx_w: float | None = None,
        extra_loss_db: float = 0.0,
        azimuth_true_rad: float | None = None,
        azimuth_steer_rad: float | None = None,
    ) -> tuple[ComplexArray, ComplexArray, float, ChannelRealization]:
        """Scale to P_tx, fade both links, add independent thermal noise.
        ``snr_db`` is the *mean* one-way UMi communication SNR used to choose
        P_tx (shadowing/blockage are not folded into P_tx).  Pass ``p_tx_w``
        to freeze transmit power (Phase-2 ``fixed_ptx`` mode).
        Returns
        -------
        r_comm, r_radar, noise_variance, realization
        """
        if realization is None:
            realization = self.realize(
                rng,
                extra_loss_db=extra_loss_db,
                azimuth_true_rad=azimuth_true_rad,
                azimuth_steer_rad=azimuth_steer_rad,
            )
        p_tx = float(p_tx_w) if p_tx_w is not None else self.cfg.tx_power_w_for_comm_snr(snr_db)
        s_phys = scale_to_tx_power(s, p_tx)
        r_comm_clean = self.apply_fading(
            s_phys,
            realization.comm_gains,
            realization.comm_delays_samples,
            realization.comm_dopplers_hz,
        )
        r_radar_clean = self.apply_fading(
            s_phys,
            realization.radar_gains,
            realization.radar_delays_samples,
            realization.radar_dopplers_hz,
        )
        r_radar_clean = self._add_si_leakage(r_radar_clean, s_phys)
        r_comm, noise_var = self.add_awgn(r_comm_clean, rng)
        r_radar, _ = self.add_awgn(r_radar_clean, rng)
        comm_pwr = float(np.sum(np.abs(realization.comm_gains) ** 2)) * p_tx
        radar_pwr = float(np.sum(np.abs(realization.radar_gains) ** 2)) * p_tx
        realization.p_tx_w = p_tx
        realization.comm_snr_db = float(10.0 * np.log10(max(comm_pwr / max(noise_var, 1e-30), 1e-30)))
        realization.radar_snr_db = float(10.0 * np.log10(max(radar_pwr / max(noise_var, 1e-30), 1e-30)))
        return r_comm, r_radar, noise_var, realization
    def apply_with_precomp(
        self,
        s: ComplexArray,
        snr_db: float,
        rng: np.random.Generator,
        predicted_comm_doppler_hz: float,
        realization: ChannelRealization | None = None,
        p_tx_w: float | None = None,
        extra_loss_db: float = 0.0,
        azimuth_true_rad: float | None = None,
        azimuth_steer_rad: float | None = None,
    ) -> tuple[ComplexArray, ComplexArray, float, ChannelRealization]:
        """Apply GPS-based time-domain Doppler pre-compensation before fading.
        A *single* transmitter-side ramp at the predicted **one-way** Doppler
        ``f̂_D`` is applied to the waveform before it is split into the two
        physically distinct receive branches (see module docstring).  The
        comm branch (true Doppler ``f_D``) therefore observes residual
        ``f_D − f̂_D`` (correctly nulled when the forecast is exact), but the
        radar branch (true Doppler ``2 f_D``, since it is a two-way echo)
        observes residual ``2 f_D − f̂_D``, **not** ``2 f_D − 2 f̂_D`` — a
        single one-way ramp cannot null a two-way echo.  This asymmetry is
        Eq. (19)/(18) of the technical report.  Two ways to handle it
        downstream:
        1. Keep this method and pass ``doppler_offset_hz=f̂_D`` to
           :func:`src.isac_estimator.estimate_radar_parameters` on the radar
           grid it returns, which algebraically undoes the mismatch
           (``(2 f_D − f̂_D) + f̂_D = 2 f_D``) after the fact.
        2. Use :meth:`apply_with_split_precomp` instead, which pre-rotates
           the radar branch by the full two-way ``2 f̂_D``.  The estimator
           must then add the same known ramp back
           (``doppler_offset_hz=2 f̂_D``).
        """
        compensated = apply_doppler_precompensation(
            np.asarray(s, dtype=np.complex128),
            self.cfg.sample_rate_hz,
            float(predicted_comm_doppler_hz),
        )
        return self.apply(
            compensated,
            snr_db,
            rng,
            realization=realization,
            p_tx_w=p_tx_w,
            extra_loss_db=extra_loss_db,
            azimuth_true_rad=azimuth_true_rad,
            azimuth_steer_rad=azimuth_steer_rad,
        )
    def apply_with_split_precomp(
        self,
        s: ComplexArray,
        snr_db: float,
        rng: np.random.Generator,
        predicted_comm_doppler_hz: float,
        realization: ChannelRealization | None = None,
        p_tx_w: float | None = None,
        extra_loss_db: float = 0.0,
        azimuth_true_rad: float | None = None,
        azimuth_steer_rad: float | None = None,
    ) -> tuple[ComplexArray, ComplexArray, float, ChannelRealization]:
        """GPS-predictive pre-compensation with *branch-matched* Doppler ramps.
        Unlike :meth:`apply_with_precomp`, which applies one shared one-way
        ramp before the signal is split, this method pre-rotates the
        waveform that feeds the **comm** receiver by ``-f̂_D`` and the
        waveform that feeds the **radar** receiver by ``-2 f̂_D`` (the
        predicted *two-way* Doppler).  When the forecast is exact this nulls
        both residuals directly:
            comm  residual = f_D − f̂_D        → 0
            radar residual = 2 f_D − 2 f̂_D    → 0
        Because the radar residual is then ``2 f_D − 2 f̂_D`` rather than
        the true two-way Doppler, callers **must** pass
        ``doppler_offset_hz = 2 f̂_D`` to
        :func:`src.isac_estimator.estimate_radar_parameters`.  Skipping that
        add-back silently zeros the radar's velocity reading whenever the
        GPS forecast is accurate.
        Physically this models a transmitter that knows which chain it is
        pre-compensating for (e.g. a monostatic radar with a digitally
        generated local-oscillator offset on the self-echo path).
        """
        cfg = self.cfg
        s_arr = np.asarray(s, dtype=np.complex128)
        comm_ramped = apply_doppler_precompensation(
            s_arr, cfg.sample_rate_hz, float(predicted_comm_doppler_hz)
        )
        radar_ramped = apply_doppler_precompensation(
            s_arr, cfg.sample_rate_hz, 2.0 * float(predicted_comm_doppler_hz)
        )
        if realization is None:
            realization = self.realize(
                rng,
                extra_loss_db=extra_loss_db,
                azimuth_true_rad=azimuth_true_rad,
                azimuth_steer_rad=azimuth_steer_rad,
            )
        p_tx = float(p_tx_w) if p_tx_w is not None else cfg.tx_power_w_for_comm_snr(snr_db)
        comm_phys = scale_to_tx_power(comm_ramped, p_tx)
        radar_phys = scale_to_tx_power(radar_ramped, p_tx)
        r_comm_clean = self.apply_fading(
            comm_phys,
            realization.comm_gains,
            realization.comm_delays_samples,
            realization.comm_dopplers_hz,
        )
        r_radar_clean = self.apply_fading(
            radar_phys,
            realization.radar_gains,
            realization.radar_delays_samples,
            realization.radar_dopplers_hz,
        )
        r_radar_clean = self._add_si_leakage(r_radar_clean, radar_phys)
        r_comm, noise_var = self.add_awgn(r_comm_clean, rng)
        r_radar, _ = self.add_awgn(r_radar_clean, rng)
        comm_pwr = float(np.sum(np.abs(realization.comm_gains) ** 2)) * p_tx
        radar_pwr = float(np.sum(np.abs(realization.radar_gains) ** 2)) * p_tx
        realization.p_tx_w = p_tx
        realization.comm_snr_db = float(10.0 * np.log10(max(comm_pwr / max(noise_var, 1e-30), 1e-30)))
        realization.radar_snr_db = float(10.0 * np.log10(max(radar_pwr / max(noise_var, 1e-30), 1e-30)))
        return r_comm, r_radar, noise_var, realization
    def apply_with_unified_precomp(
        self,
        s: ComplexArray,
        snr_db: float,
        rng: np.random.Generator,
        forecast,
        *,
        azimuth_true_rad: float | None = None,
        azimuth_steer_rad: float | None = None,
        precomp_mode: str = "split",
        p_tx_policy: str = "predicted",
        p_tx_w: float | None = None,
        extra_loss_db: float = 0.0,
    ) -> tuple[ComplexArray, ComplexArray, float, ChannelRealization]:
        """Actuate beam, power, and Doppler from a kinematic forecast.
        Geometry (delays, true Doppler, path loss, ``azimuth_true_rad``) still
        comes from this channel's true ``SimConfig``.  The forecast only sets
        TX policy: ULA steer, optional P_tx from ``predicted_range_m``, and
        the existing split/shared Doppler ramps.
        """
        steer = (
            float(azimuth_steer_rad)
            if azimuth_steer_rad is not None
            else float(getattr(forecast, "predicted_azimuth_rad", 0.0))
        )
        if p_tx_w is None:
            if p_tx_policy == "predicted":
                r_hat = float(getattr(forecast, "predicted_range_m", self.cfg.target_range_m))
                p_tx_w = self.cfg.tx_power_w_for_comm_snr(snr_db, range_m=r_hat)
            elif p_tx_policy == "oracle":
                p_tx_w = self.cfg.tx_power_w_for_comm_snr(snr_db)
            else:
                raise ValueError(f"Unknown p_tx_policy: {p_tx_policy!r}")
        fd = float(getattr(forecast, "predicted_comm_doppler_hz", 0.0))
        kwargs = dict(
            extra_loss_db=extra_loss_db,
            azimuth_true_rad=azimuth_true_rad,
            azimuth_steer_rad=steer,
            p_tx_w=p_tx_w,
        )
        if precomp_mode in {"none", "off"}:
            return self.apply(s, snr_db, rng, **kwargs)
        if precomp_mode == "split":
            return self.apply_with_split_precomp(
                s, snr_db, rng, predicted_comm_doppler_hz=fd, **kwargs
            )
        if precomp_mode == "shared":
            return self.apply_with_precomp(
                s, snr_db, rng, predicted_comm_doppler_hz=fd, **kwargs
            )
        raise ValueError(f"Unknown precomp_mode: {precomp_mode!r}")
    @staticmethod
    def true_target_state(config: SimConfig) -> tuple[float, float]:
        """Ground-truth (range_m, velocity_mps) of the radar target."""
        return config.target_range_m, config.target_velocity_mps
def two_way_range_m(delay_s: float) -> float:
    """Convert two-way delay (s) to range (m): R = c τ / 2."""
    return SPEED_OF_LIGHT * delay_s / 2.0
def two_way_velocity_mps(doppler_hz: float, carrier_hz: float) -> float:
    """Convert two-way Doppler (Hz) to relative speed (m/s): v = c ν / (2 f_c)."""
    return SPEED_OF_LIGHT * doppler_hz / (2.0 * carrier_hz)
````

## File: src/config.py
````python
"""Simulation parameters for the mmWave V2V OTFS-ISAC PHY.
Default numerology follows 3GPP NR-V2X-like 60 kHz subcarrier spacing on a
28 GHz carrier (mmWave). The Delay-Doppler (DD) grid is M delay bins by
N Doppler bins. Multipath taps follow 3GPP TR 38.901 TDL-D (LOS).
"""
from __future__ import annotations
import os
from dataclasses import dataclass, field
import numpy as np
from numpy.typing import NDArray
# Speed of light (m/s), ITU-standard vacuum value used in ranging.
SPEED_OF_LIGHT: float = 299_792_458.0
# Boltzmann constant (J/K), SI exact value.
BOLTZMANN: float = 1.380649e-23
# 3GPP TR 38.901 Table 7.7.2-4 (TDL-D). Tap 1 is Ricean: a deterministic LOS
# component plus a co-located Rayleigh component. Remaining taps are Rayleigh.
# Normalized delays are scaled by the RMS delay spread (see delay_spread_s).
TDL_D_NORMALIZED_DELAY: tuple[float, ...] = (
    0.000,
    0.000,
    0.035,
    0.612,
    1.363,
    1.405,
    1.804,
    2.596,
    1.775,
    4.042,
    7.937,
    9.424,
    9.708,
    12.525,
)
TDL_D_POWER_DB: tuple[float, ...] = (
    -0.2,   # LOS component of tap 1 (K = 13.3 dB, mean tap power 0 dB)
    -13.5,  # Rayleigh component of tap 1
    -18.8,
    -21.0,
    -22.8,
    -17.9,
    -20.1,
    -21.9,
    -22.9,
    -27.8,
    -23.6,
    -24.8,
    -30.0,
    -27.7,
)
TDL_D_IS_LOS: tuple[bool, ...] = (
    True,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
)
TDL_D_K_FACTOR_DB: float = 13.3
@dataclass(frozen=True)
class SimConfig:
    """Immutable container for all PHY / Monte-Carlo parameters."""
    # --- Radio / numerology ---
    carrier_freq_hz: float = 28.0e9
    subcarrier_spacing_hz: float = 60.0e3
    n_delay_bins: int = 256  # M: subcarriers / delay bins
    n_doppler_bins: int = 64  # N: time slots / Doppler bins
    # --- Modulation ---
    qam_order: int = 16
    # Pilot energy relative to unit-power data symbols, in dB.
    # High enough that the LOS echo outruns nearby 16-QAM data after
    # fractional-Doppler spreading, including the R^{-4} vs R^{-2} disparity.
    pilot_boost_db: float = 25.0
    # --- Delay-Doppler resource allocation ---
    # Guard half-width around the embedded DD pilot (bins on each side).
    # Must exceed the CSI support plus the maximum path offset so that
    # Doppler-shifted data cannot land inside the estimator window.
    delay_guard: int = 40
    doppler_guard: int = 24
    # Extra bins of CSI support beyond the physical TDL-D / target spread
    # (captures fractional-bin sinc leakage).
    csi_delay_margin: int = 6
    csi_doppler_margin: int = 6
    # --- Target kinematics ---
    # Range and relative speed of the partner vehicle.  The same geometry
    # feeds TWO distinct links that share the transmitted OTFS frame:
    #   * monostatic radar self-echo: two-way delay 2R/c, Doppler 2 v fc/c
    #   * one-way communication path: delay R/c, Doppler v fc/c
    target_range_m: float = 45.0
    target_velocity_kmh: float = 120.0
    # --- RF front-end / link budget (3GPP UMi + radar equation) ---
    T_kelvin: float = 290.0
    noise_figure_db: float = 7.0
    tx_gain_dbi: float = 15.0
    rx_gain_dbi: float = 15.0
    target_rcs_m2: float = 50.0
    # 3GPP TR 38.901 UMi-Street Canyon LOS shadow fading (Table 7.4.1-1).
    shadow_fading_std_db: float = 4.0
    # Per-frame Bernoulli blockage of the direct V2V path.  Short-term
    # vehicle blockage probabilities of 10–20% are typical in mmWave V2V
    # measurement campaigns (e.g. Boban et al., IEEE TVT; 3GPP TR 37.885
    # geometric blockage).  Disabled for the main SNR sweep; enable for
    # the blockage-ablation figure.
    blockage_prob: float = 0.15
    nlos_extra_loss_db: float = 20.0
    blockage_enabled: bool = False
    # --- Multipath (3GPP TDL-D scaled to a highway delay spread) ---
    # Typical V2V highway RMS DS is on the order of 50-150 ns.
    delay_spread_s: float = 100.0e-9
    tdl_normalized_delay: tuple[float, ...] = TDL_D_NORMALIZED_DELAY
    tdl_power_db: tuple[float, ...] = TDL_D_POWER_DB
    tdl_is_los: tuple[bool, ...] = TDL_D_IS_LOS
    # --- Cyclic prefix ---
    # Extra samples beyond the maximum excess delay (fractional-delay margin).
    cp_margin_samples: int = 8
    # --- Monte Carlo ---
    snr_db_min: float = -10.0
    snr_db_max: float = 30.0
    snr_db_step: float = 5.0
    n_monte_carlo: int = field(
        default_factory=lambda: int(os.environ.get("OTFS_MC_TRIALS", "300"))
    )
    rng_seed: int = 2026
    # Snapshot SNR used for the Delay-Doppler heatmap figure.
    heatmap_snr_db: float = 20.0
    # --- GPS-aided predictive DFRC ---
    gps_update_rate_hz: float = 10.0
    prediction_horizon_ms: float = 100.0
    use_ml_predictor: bool = False
    ml_model_path: str = "models/gps_gru.pth"
    history_window_samples: int = 30
    # Ridge term in the DD-domain Wiener equalizer. Absorbs residual Doppler
    # ICI and TDL-D model mismatch that a finite CSI window cannot capture.
    mmse_ridge: float = 0.10
    # Iterative residual-MMSE interference cancellation (Fix 3).
    use_iterative_equalizer: bool = True
    equalizer_iterations: int = 5
    # Per-frame ridge from estimated Doppler spread (Fix 8).
    adaptive_ridge: bool = True
    # "polynomial": original single-feature closed-form curve (Fig. 6 ablation
    #   baseline; over-regularizes at high mobility).
    # "learned": scikit-learn regressor over (fd_rms, SNR, velocity), see
    #   src/adaptive.py:ridge_from_features. Falls back to "polynomial"
    #   automatically if no trained model file is present.
    adaptive_ridge_mode: str = "polynomial"
    # Optional fitted RadarBiasCalibrator pickle.  None disables correction
    # so Phase-1 Table 4 numbers stay unchanged until a model is trained.
    radar_bias_model_path: str | None = None
    # Residual self-interference after full-duplex cancellation (dB).
    # None = ideal (infinite) cancellation, matching the Phase-1 campaign.
    # A finite value (e.g. 80 dB) injects a delay-0 leakage of the transmit
    # waveform into the radar receiver.
    si_cancellation_db: float | None = None
    # Analog ULA array factor.  Off by default so Gt/Gr stay scalar 15 dBi.
    # When True, both links are multiplied by |AF(θ_true, θ_steer)|^2.
    use_array_factor: bool = False
    n_array_elements: int = 8
    element_spacing_lambda: float = 0.5
    # Hamming (7,4) FEC on the OTFS data bits.  Off by default so uncoded
    # BER tables stay comparable; enable for a coded-BER ablation.
    use_hamming_fec: bool = False
    # Phase-2: multiply the UMi gain by DeepSense unit1_pwr*_max-pwr
    # relative to the trajectory median (measured large-scale fading).
    use_measured_beam_power: bool = True
    # Optional user-provided CP length. If None, it is derived from the
    # maximum TDL-D delay so that CP >= delay spread.
    cp_len_override: int | None = None
    name: str = field(default="mmWave-V2V-OTFS-ISAC")
    # ----- Derived radio quantities -----
    @property
    def M(self) -> int:
        return self.n_delay_bins
    @property
    def N(self) -> int:
        return self.n_doppler_bins
    @property
    def bandwidth_hz(self) -> float:
        """Two-sided occupied bandwidth (Hz) under critical sampling."""
        return self.M * self.subcarrier_spacing_hz
    @property
    def sample_rate_hz(self) -> float:
        """Sampling rate (Hz). OTFS uses fs = M * Δf."""
        return self.bandwidth_hz
    @property
    def symbol_duration_s(self) -> float:
        """Useful OFDM/OTFS symbol duration T = 1/Δf (no CP)."""
        return 1.0 / self.subcarrier_spacing_hz
    @property
    def bits_per_symbol(self) -> int:
        order = self.qam_order
        if order <= 1 or (order & (order - 1)) != 0:
            raise ValueError(f"qam_order must be a power of two, got {order}.")
        return int(np.log2(order))
    @property
    def pilot_loc(self) -> tuple[int, int]:
        """Transmit Delay-Doppler pilot coordinates ``(ell, k)`` = (M/2, N/2)."""
        return (self.M // 2, self.N // 2)
    @property
    def pilot_amplitude(self) -> float:
        """Real pilot amplitude for a unit-average-power 16-QAM grid."""
        return float(10.0 ** (self.pilot_boost_db / 20.0))
    @property
    def target_velocity_mps(self) -> float:
        return self.target_velocity_kmh / 3.6
    @property
    def target_delay_s(self) -> float:
        """Two-way monostatic radar delay (s): τ = 2R/c (self-echo)."""
        return 2.0 * self.target_range_m / SPEED_OF_LIGHT
    @property
    def target_doppler_hz(self) -> float:
        """Two-way monostatic radar Doppler (Hz): ν = 2 v f_c / c."""
        return 2.0 * self.target_velocity_mps * self.carrier_freq_hz / SPEED_OF_LIGHT
    @property
    def one_way_delay_s(self) -> float:
        """One-way communication delay (s): τ = R/c (direct V2V path)."""
        return self.target_range_m / SPEED_OF_LIGHT
    @property
    def one_way_doppler_hz(self) -> float:
        """One-way communication Doppler (Hz): ν = v f_c / c."""
        return self.target_velocity_mps * self.carrier_freq_hz / SPEED_OF_LIGHT
    @property
    def delay_resolution_s(self) -> float:
        """Delay bin width Δτ = 1/B = 1/fs."""
        return 1.0 / self.sample_rate_hz
    @property
    def wavelength_m(self) -> float:
        return SPEED_OF_LIGHT / self.carrier_freq_hz
    @property
    def tx_gain_linear(self) -> float:
        return float(10.0 ** (self.tx_gain_dbi / 10.0))
    @property
    def rx_gain_linear(self) -> float:
        return float(10.0 ** (self.rx_gain_dbi / 10.0))
    @property
    def noise_figure_linear(self) -> float:
        return float(10.0 ** (self.noise_figure_db / 10.0))
    @property
    def noise_psd_w_hz(self) -> float:
        """One-sided noise PSD N_0 = k_B T F (W/Hz)."""
        return BOLTZMANN * self.T_kelvin * self.noise_figure_linear
    @property
    def thermal_noise_var(self) -> float:
        """Complex-baseband noise variance per sample: k_B T F f_s (W)."""
        return self.noise_psd_w_hz * self.sample_rate_hz
    def umi_los_path_loss_db(self, d_m: float | None = None) -> float:
        """3GPP TR 38.901 UMi LOS path loss (dB), f_c in GHz, d in meters."""
        dist = max(self.target_range_m if d_m is None else float(d_m), 1.0)
        fc_ghz = self.carrier_freq_hz / 1e9
        return float(32.4 + 21.0 * np.log10(dist) + 20.0 * np.log10(fc_ghz))
    def one_way_power_gain(
        self,
        d_m: float | None = None,
        rng: np.random.Generator | None = None,
        extra_loss_db: float = 0.0,
    ) -> float:
        """One-way comm power gain G_t G_r 10^(-(PL_UMi + shadow + extra)/10).
        ``tx_power_w_for_comm_snr`` must call this *without* ``rng`` so P_tx
        is set from the mean UMi gain and the SNR axis stays well-defined.
        Shadow fading and blockage are applied only in the channel draw.
        """
        pl_lin = 10.0 ** (-self.umi_los_path_loss_db(d_m) / 10.0)
        shadow_db = 0.0
        if rng is not None and self.shadow_fading_std_db > 0.0:
            shadow_db = float(rng.normal(0.0, self.shadow_fading_std_db))
        atten = 10.0 ** (-(shadow_db + extra_loss_db) / 10.0)
        return self.tx_gain_linear * self.rx_gain_linear * pl_lin * atten
    def radar_power_gain(
        self,
        d_m: float | None = None,
        extra_loss_db: float = 0.0,
    ) -> float:
        """Two-way monostatic radar power gain from the radar equation.
        Idealization: ego-vehicle full-duplex receiver after perfect
        self-interference cancellation, listening to its own pilot
        reflected off the partner vehicle (R^{-4}, RCS).
        """
        rng = max(self.target_range_m if d_m is None else float(d_m), 1.0)
        numerator = (
            self.tx_gain_linear
            * self.rx_gain_linear
            * (self.wavelength_m ** 2)
            * self.target_rcs_m2
        )
        denominator = ((4.0 * np.pi) ** 3) * (rng ** 4)
        atten = 10.0 ** (-extra_loss_db / 10.0)
        return float(numerator / denominator) * atten
    def tx_power_w_for_comm_snr(self, snr_db: float, range_m: float | None = None) -> float:
        """P_tx (W) such that one-way UMi LOS SNR equals ``snr_db``.
        Pass ``range_m`` to size power from a *forecast* or lag-1 range.
        The channel fade still uses the config's true ``target_range_m``.
        """
        snr_lin = 10.0 ** (float(snr_db) / 10.0)
        gain = self.one_way_power_gain(d_m=range_m)
        return float(snr_lin * self.thermal_noise_var / max(gain, 1e-30))
    def radar_snr_db_for_comm_snr(self, snr_db: float) -> float:
        """Radar SNR (dB) implied by the same P_tx that yields ``snr_db`` comm SNR."""
        p_tx = self.tx_power_w_for_comm_snr(snr_db)
        radar_lin = p_tx * self.radar_power_gain() / max(self.thermal_noise_var, 1e-30)
        return float(10.0 * np.log10(max(radar_lin, 1e-30)))
    @property
    def comm_max_excess_delay_s(self) -> float:
        """Longest one-way TDL-D delay on the communication link (s)."""
        max_norm = max(self.tdl_normalized_delay) if self.tdl_normalized_delay else 0.0
        return self.one_way_delay_s + max_norm * self.delay_spread_s
    @property
    def max_excess_delay_s(self) -> float:
        """CP must cover the slower of the two receivers (radar echo vs comm TDL-D)."""
        return max(self.target_delay_s, self.comm_max_excess_delay_s)
    @property
    def cp_len(self) -> int:
        """Cyclic prefix length in samples (>= maximum excess delay)."""
        if self.cp_len_override is not None:
            return int(self.cp_len_override)
        needed = int(np.ceil(self.max_excess_delay_s * self.sample_rate_hz))
        return max(16, needed + self.cp_margin_samples)
    @property
    def csi_delay_span(self) -> int:
        """Causal delay support (bins) for *communication* CSI (one-way + TDL-D)."""
        l_max = int(np.ceil(self.comm_max_excess_delay_s * self.sample_rate_hz))
        return min(self.delay_guard - 2, l_max + self.csi_delay_margin)
    @property
    def csi_doppler_span(self) -> int:
        """Two-sided Doppler support (bins) for *communication* CSI (one-way)."""
        k_max = abs(self.one_way_doppler_hz) / max(self.doppler_resolution_hz, 1e-18)
        span = int(np.ceil(1.25 * k_max)) + self.csi_doppler_margin
        return min(self.doppler_guard - 4, max(span, 4))
    @property
    def radar_delay_span(self) -> int:
        """Causal delay support (bins) for *radar* peak search (two-way echo)."""
        l_max = int(np.ceil(self.target_delay_s * self.sample_rate_hz))
        return min(self.delay_guard - 2, l_max + self.csi_delay_margin)
    @property
    def radar_doppler_span(self) -> int:
        """Two-sided Doppler support (bins) for *radar* peak search (two-way)."""
        k_max = abs(self.target_doppler_hz) / max(self.doppler_resolution_hz, 1e-18)
        span = int(np.ceil(1.25 * k_max)) + self.csi_doppler_margin
        return min(self.doppler_guard - 4, max(span, 4))
    @property
    def samples_per_timeslot(self) -> int:
        return self.M + self.cp_len
    @property
    def n_time_samples(self) -> int:
        return self.N * self.samples_per_timeslot
    @property
    def doppler_resolution_hz(self) -> float:
        """Doppler bin width after CP-OFDM OTFS: Δν = fs / (N (M + N_cp)).
        The SFFT sees a linear phase progression across the N time slots. With
        a cyclic prefix the slot stride is (M + N_cp) samples, not M.
        """
        return self.sample_rate_hz / (self.N * self.samples_per_timeslot)
    @property
    def range_resolution_m(self) -> float:
        """Two-way radar range corresponding to one delay bin: c / (2 B)."""
        return SPEED_OF_LIGHT * self.delay_resolution_s / 2.0
    @property
    def velocity_resolution_mps(self) -> float:
        """Two-way radar velocity corresponding to one Doppler bin."""
        return SPEED_OF_LIGHT * self.doppler_resolution_hz / (2.0 * self.carrier_freq_hz)
    @property
    def frame_duration_s(self) -> float:
        return self.n_time_samples / self.sample_rate_hz
    @property
    def prediction_horizon_s(self) -> float:
        return self.prediction_horizon_ms * 1e-3
    @property
    def snr_db_values(self) -> NDArray[np.float64]:
        stop = self.snr_db_max + 0.5 * self.snr_db_step
        return np.arange(self.snr_db_min, stop, self.snr_db_step, dtype=np.float64)
    @property
    def tdl_power_linear(self) -> NDArray[np.float64]:
        return np.asarray(10.0 ** (np.asarray(self.tdl_power_db) / 10.0), dtype=np.float64)
    def comm_path_delays_s(self) -> NDArray[np.float64]:
        """Absolute delays (s) of every TDL-D tap on the one-way comm link."""
        extra = np.asarray(self.tdl_normalized_delay, dtype=np.float64) * self.delay_spread_s
        return extra + self.one_way_delay_s
    def path_delays_s(self) -> NDArray[np.float64]:
        """Alias for :meth:`comm_path_delays_s` (TDL-D lives on the comm link)."""
        return self.comm_path_delays_s()
    def path_delays_samples(self) -> NDArray[np.float64]:
        return self.path_delays_s() * self.sample_rate_hz
    def summary(self) -> str:
        """Human-readable parameter dump for the console log."""
        radar_k = self.target_doppler_hz / self.doppler_resolution_hz
        radar_l = self.target_delay_s / self.delay_resolution_s
        comm_k = self.one_way_doppler_hz / self.doppler_resolution_hz
        comm_l = self.one_way_delay_s / self.delay_resolution_s
        lines = [
            f"Configuration: {self.name}",
            f"  Carrier          : {self.carrier_freq_hz / 1e9:.2f} GHz",
            f"  Bandwidth        : {self.bandwidth_hz / 1e6:.3f} MHz  (M={self.M}, df={self.subcarrier_spacing_hz/1e3:.1f} kHz)",
            f"  OTFS grid        : M={self.M} delay  x  N={self.N} Doppler",
            f"  CP length        : {self.cp_len} samples ({self.cp_len / self.sample_rate_hz * 1e6:.2f} us)",
            f"  Frame duration   : {self.frame_duration_s * 1e3:.3f} ms",
            f"  Target           : {self.target_range_m:.1f} m @ {self.target_velocity_kmh:.1f} km/h "
            f"({self.target_velocity_mps:.2f} m/s)",
            f"  COMM one-way     : delay {self.one_way_delay_s * 1e9:.2f} ns ({comm_l:.3f} bins), "
            f"Doppler {self.one_way_doppler_hz:.1f} Hz ({comm_k:.3f} bins)",
            f"  RADAR two-way    : delay {self.target_delay_s * 1e9:.2f} ns ({radar_l:.3f} bins), "
            f"Doppler {self.target_doppler_hz:.1f} Hz ({radar_k:.3f} bins)",
            f"  Range res.       : {self.range_resolution_m:.2f} m / bin  (sub-bin interpolation used)",
            f"  Velocity res.    : {self.velocity_resolution_mps:.3f} m/s / bin",
            f"  Delay spread DS  : {self.delay_spread_s * 1e9:.1f} ns  ({len(self.tdl_power_db)} TDL-D taps on COMM)",
            f"  UMi LOS PL       : {self.umi_los_path_loss_db():.1f} dB @ {self.target_range_m:.1f} m (one-way comm)",
            f"  Radar RCS        : {self.target_rcs_m2:.1f} m^2, Gt/Gr={self.tx_gain_dbi:.1f}/{self.rx_gain_dbi:.1f} dBi",
            f"  Shadow / block   : sigma_SF={self.shadow_fading_std_db:.1f} dB, "
            f"blockage={'ON' if self.blockage_enabled else 'OFF'} "
            f"(p={self.blockage_prob:.2f}, extra={self.nlos_extra_loss_db:.0f} dB)",
            f"  Noise            : NF={self.noise_figure_db:.1f} dB, T={self.T_kelvin:.0f} K, "
            f"N0*fs={self.thermal_noise_var:.3e} W",
            f"  P_tx @ 20 dB SNR : {self.tx_power_w_for_comm_snr(20.0):.3e} W, "
            f"radar SNR={self.radar_snr_db_for_comm_snr(20.0):.1f} dB",
            f"  Pilot            : loc={self.pilot_loc}, boost={self.pilot_boost_db:.1f} dB, "
            f"guard=+/-{self.delay_guard} delay / +/-{self.doppler_guard} Doppler",
            f"  CSI comm         : delay 0..{self.csi_delay_span} / Doppler +/-{self.csi_doppler_span}",
            f"  CSI radar        : delay 0..{self.radar_delay_span} / Doppler +/-{self.radar_doppler_span}",
            f"  Equalizer        : iterative={self.use_iterative_equalizer} "
            f"(N={self.equalizer_iterations}), ridge={self.mmse_ridge:.3f}, "
            f"adaptive_ridge={self.adaptive_ridge} ({self.adaptive_ridge_mode}), "
            f"Hamming FEC={self.use_hamming_fec}",
            f"  Sensing extras   : SI={self.si_cancellation_db} dB, "
            f"array_factor={self.use_array_factor} (N={self.n_array_elements}), "
            f"measured_pwr={self.use_measured_beam_power}",
            f"  Monte Carlo      : {self.n_monte_carlo} frames x SNR {self.snr_db_min:.0f} to {self.snr_db_max:.0f} dB",
        ]
        return "\n".join(lines)
# Default experiment used by main.py
CONFIG = SimConfig()
````

## File: src/data_generator.py
````python
"""Causal GPS sliding windows for supervised kinematic forecasting.
Each sample uses only past GPS (frames ``[i-W, i)``) to label a future
frame.  Features are ``[R, v_rel, sin(azimuth), cos(azimuth), Δv_rel]``.
Targets are ``[R, v_rel, sin(azimuth), cos(azimuth)]`` at the future frame.
CHANGE (performance fix, see technical-report discussion): azimuth is a
circular quantity.  Feeding/predicting it as a raw radian value forces the
network to implicitly learn the -pi/pi wraparound and destabilizes
extrapolation near the branch cut.  Both the *feature* and the *target* now
carry azimuth as (sin, cos) instead of the raw angle.  The raw angle is only
reconstructed at the very edge (inference / evaluation) via ``atan2``.
Multi-horizon training emits labels at 1x, 2x, and 3x the GPS period so the
network can learn horizon dependence.
"""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view
from numpy.typing import NDArray
from src.gps_predictor import wrap_angle_rad
# --- CHANGED: 5 input features (R, v, sin_az, cos_az, dv); 4 targets
#     (R, v, sin_az, cos_az).  Raw "azimuth_rad" columns are gone from both.
FEATURE_NAMES: tuple[str, ...] = (
    "range_m",
    "v_rel_mps",
    "sin_azimuth",
    "cos_azimuth",
    "dv_mps",
)
TARGET_NAMES: tuple[str, ...] = (
    "range_m",
    "v_rel_mps",
    "sin_azimuth",
    "cos_azimuth",
)
N_FEATURES = len(FEATURE_NAMES)  # 5
N_TARGETS = len(TARGET_NAMES)  # 4
DEFAULT_HORIZON_STEPS: tuple[int, ...] = (1, 2, 3)
def wrap_azimuth_series(azimuth_rad: NDArray[np.float64]) -> NDArray[np.float64]:
    """Wrap a 1-D azimuth array to (-pi, pi]."""
    az = np.asarray(azimuth_rad, dtype=np.float64)
    return np.arctan2(np.sin(az), np.cos(az)).astype(np.float64)
def azimuth_to_sincos(azimuth_rad: NDArray[np.float64]) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Decompose an azimuth array into (sin, cos) components.
    This is the encoding fix: sin/cos is continuous across the -pi/pi
    branch cut, so a network trained on it does not need to learn the
    wraparound discontinuity implicitly.
    """
    az = wrap_azimuth_series(azimuth_rad)
    return np.sin(az).astype(np.float64), np.cos(az).astype(np.float64)
def sincos_to_azimuth(sin_az: float, cos_az: float) -> float:
    """Reconstruct a wrapped azimuth (radians) from (sin, cos) components.
    Used only at the inference/evaluation boundary -- never as a training
    target itself, to avoid reintroducing the discontinuity into the loss.
    """
    return wrap_angle_rad(float(np.arctan2(float(sin_az), float(cos_az))))
def windows_from_arrays(
    ranges_m: NDArray[np.float64],
    velocities_mps: NDArray[np.float64],
    azimuths_rad: NDArray[np.float64],
    *,
    window: int = 30,
    horizon_steps: tuple[int, ...] = DEFAULT_HORIZON_STEPS,
    timestamps_s: NDArray[np.float64] | None = None,
    gps_rate_hz: float = 10.0,
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.int64], NDArray[np.float64]]:
    """Build causal (X, y, target_index, horizons_s) windows.
    ``X[k]`` uses samples ``[i-W, i)`` and ``y[k]`` is sample ``i + H - 1`` for
    each horizon step ``H`` in ``horizon_steps`` (``H=1`` is one-step ahead).
    ``X`` has shape ``(n, window, 5)``: ``[R, v, sin(az), cos(az), dv]``.
    ``y`` has shape ``(n, 4)``: ``[R, v, sin(az), cos(az)]``.
    """
    r = np.asarray(ranges_m, dtype=np.float64).reshape(-1)
    v = np.asarray(velocities_mps, dtype=np.float64).reshape(-1)
    sin_az, cos_az = azimuth_to_sincos(azimuths_rad)
    n = int(r.size)
    w = max(int(window), 2)
    steps = tuple(int(h) for h in horizon_steps if int(h) >= 1)
    if not steps:
        steps = (1,)
    max_h = max(steps)
    n_h = len(steps)
    dt_nom = 1.0 / max(float(gps_rate_hz), 1e-6)
    t = None if timestamps_s is None else np.asarray(timestamps_s, dtype=np.float64).reshape(-1)
    empty_x = np.zeros((0, w, N_FEATURES), dtype=np.float64)
    empty_y = np.zeros((0, N_TARGETS), dtype=np.float64)
    empty_i = np.zeros(0, dtype=np.int64)
    empty_h = np.zeros(0, dtype=np.float64)
    if n <= w + max_h - 1:
        return empty_x, empty_y, empty_i, empty_h
    # Vectorized causal windows.  Order matches the old Python loop:
    # for i in [w, n-max_h], for h in steps  ->  target index i+h-1.
    n_hist = n - w - max_h + 1
    r_win = sliding_window_view(r, w)[:n_hist]
    v_win = sliding_window_view(v, w)[:n_hist]
    sin_win = sliding_window_view(sin_az, w)[:n_hist]
    cos_win = sliding_window_view(cos_az, w)[:n_hist]
    dv = np.empty_like(v_win)
    dv[:, 0] = 0.0
    dv[:, 1:] = np.diff(v_win, axis=1)
    feat = np.stack([r_win, v_win, sin_win, cos_win, dv], axis=-1)
    xs = np.repeat(feat, n_h, axis=0)
    i_arr = np.arange(w, n - max_h + 1, dtype=np.int64)
    h_arr = np.asarray(steps, dtype=np.int64)
    i_rep = np.repeat(i_arr, n_h)
    h_rep = np.tile(h_arr, n_hist)
    j = i_rep + h_rep - 1
    ys = np.stack([r[j], v[j], sin_az[j], cos_az[j]], axis=1)
    nom = h_rep.astype(np.float64) * dt_nom
    if t is not None and t.size >= n:
        gap = t[j] - t[i_rep - 1]
        ok = (0.5 * nom <= gap) & (gap <= np.maximum(3.0 * nom, 1.0))
        horizons = np.where(ok, gap, nom)
    else:
        horizons = nom
    return xs, ys, j.astype(np.int64, copy=False), horizons.astype(np.float64, copy=False)
def windows_from_trajectory(
    frame: pd.DataFrame,
    *,
    window: int = 30,
    horizon_steps: tuple[int, ...] = DEFAULT_HORIZON_STEPS,
    gps_rate_hz: float = 10.0,
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.int64], NDArray[np.float64]]:
    """Windows from an aggregated GPS DataFrame."""
    sorted_frame = frame.sort_values("timestamp_s").reset_index(drop=True)
    r = sorted_frame["distance_m"].to_numpy(dtype=np.float64)
    v = sorted_frame["v_rel_mps"].to_numpy(dtype=np.float64)
    if "azimuth_rad" in sorted_frame.columns:
        az = sorted_frame["azimuth_rad"].to_numpy(dtype=np.float64)
    else:
        az = np.zeros_like(r)
    t = sorted_frame["timestamp_s"].to_numpy(dtype=np.float64)
    return windows_from_arrays(
        r,
        v,
        az,
        window=window,
        horizon_steps=horizon_steps,
        timestamps_s=t,
        gps_rate_hz=gps_rate_hz,
    )
def save_windows_npz(
    path: str | Path,
    features: NDArray[np.float64],
    targets: NDArray[np.float64],
    target_index: NDArray[np.int64],
    *,
    horizons_s: NDArray[np.float64] | None = None,
    scenario_name: str = "",
    window: int = 30,
) -> Path:
    """Persist a window dataset.  Never writes future labels into ``features``."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    if horizons_s is None:
        horizons_s = np.full(features.shape[0], 0.1, dtype=np.float64)
    np.savez_compressed(
        out,
        features=np.asarray(features, dtype=np.float64),
        targets=np.asarray(targets, dtype=np.float64),
        target_index=np.asarray(target_index, dtype=np.int64),
        horizons=np.asarray(horizons_s, dtype=np.float64),
        scenario_name=np.asarray(scenario_name),
        window=np.int64(window),
        feature_names=np.asarray(FEATURE_NAMES),
        target_names=np.asarray(TARGET_NAMES),
        azimuth_encoding=np.asarray("sincos"),
    )
    return out
def load_windows_npz(
    path: str | Path,
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.int64], NDArray[np.float64]]:
    """Load ``features``, ``targets``, ``target_index``, ``horizons`` from an ``.npz`` dump.
    NOTE: any ``.npz`` cache written by the *old* (raw-angle) generator has
    features of width 4 and targets of width 3.  Those caches are stale
    under the new encoding and must be rebuilt (delete ``data/ml/*.npz`` and
    rerun ``scripts.build_gps_windows`` / the training script, which will
    regenerate them from the trajectory HDF5 files).  A width mismatch is
    caught here rather than silently misfeeding the model.
    """
    with np.load(path, allow_pickle=False) as data:
        features = np.asarray(data["features"], dtype=np.float64)
        targets = np.asarray(data["targets"], dtype=np.float64)
        target_index = np.asarray(data["target_index"], dtype=np.int64)
        if "horizons" in data.files:
            horizons = np.asarray(data["horizons"], dtype=np.float64)
        else:
            horizons = np.full(features.shape[0], 0.1, dtype=np.float64)
    if features.ndim == 3 and features.shape[-1] != N_FEATURES:
        raise ValueError(
            f"{path}: cached features have width {features.shape[-1]}, "
            f"expected {N_FEATURES} (sin/cos azimuth encoding). "
            "Delete this .npz and rebuild with scripts.build_gps_windows."
        )
    if targets.ndim == 2 and targets.shape[-1] != N_TARGETS:
        raise ValueError(
            f"{path}: cached targets have width {targets.shape[-1]}, "
            f"expected {N_TARGETS} (sin/cos azimuth encoding). "
            "Delete this .npz and rebuild with scripts.build_gps_windows."
        )
    return features, targets, target_index, horizons
def assert_causal_windows(
    features: NDArray[np.float64],
    target_index: NDArray[np.int64],
    window: int,
) -> None:
    """Raise if any target index falls inside its own feature window."""
    w = int(window)
    if features.ndim < 2 or int(features.shape[1]) != w:
        raise AssertionError(f"Expected window length {w}, got {features.shape[1] if features.ndim >= 2 else features.shape}")
    too_early = np.asarray(target_index, dtype=np.int64) < w
    if np.any(too_early):
        k = int(np.flatnonzero(too_early)[0])
        raise AssertionError(f"Window {k}: target {int(target_index[k])} too early for window {w}")
def wrap_angle_rad_alias(angle_rad: float) -> float:
    """Re-export for callers that import wrap from this module."""
    return wrap_angle_rad(angle_rad)
````

## File: src/dataset_loader.py
````python
"""Load DeepSense 6G MAT kinematics (range, speed, optional beam power)."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import numpy as np
from numpy.typing import NDArray
from scipy.io import loadmat
from src.gps_aggregator import haversine_distance_m, relative_azimuth_rad
@dataclass
class DeepSenseKinematics:
    """Paired-unit kinematics extracted from a DeepSense scenario MAT file."""
    ranges_m: NDArray[np.float64]
    velocities_mps: NDArray[np.float64]
    timestamps_s: NDArray[np.float64]
    rx_power_lin: NDArray[np.float64] | None = None
    azimuth_rad: NDArray[np.float64] | None = None
def _parse_deepsense_timestamp(ts) -> float:
    """Parse a DeepSense clock string 'HH-MM-SS.ffffff' to seconds of the day."""
    if isinstance(ts, np.ndarray):
        ts = ts.item()
    if isinstance(ts, bytes):
        ts = ts.decode("utf-8")
    ts_str = str(ts).strip()
    try:
        h, m, s = ts_str.split("-")
        return float(h) * 3600.0 + float(m) * 60.0 + float(s)
    except ValueError:
        return 0.0
def _unwrap_midnight(t_sec: np.ndarray) -> np.ndarray:
    """Add 24 h after a midnight wrap so inter-frame dt stays positive."""
    wrap = np.cumsum(
        np.concatenate(([0.0], (np.diff(t_sec) < -12 * 3600).astype(np.float64)))
    )
    return t_sec + wrap * 86400.0
def _first_present(mat: dict, names: tuple[str, ...]) -> np.ndarray | None:
    for name in names:
        if name in mat:
            return np.asarray(mat[name]).reshape(-1)
    return None
def find_deepsense_mat(scenario_id: int, workspace_root: str | Path | None = None) -> Path | None:
    """Locate ``scenario{N}.mat`` in the repo, then under Downloads."""
    root = Path(workspace_root) if workspace_root is not None else Path(__file__).resolve().parent.parent
    downloads = Path.home() / "Downloads"
    n = int(scenario_id)
    candidates = [
        root / f"scenario {n}" / "part 1" / f"scenario{n}.mat",
        root / f"scenario {n}" / f"scenario{n}.mat",
        root / f"scenario{n}" / f"scenario{n}.mat",
        downloads / f"scenario {n}" / "part 1" / f"scenario{n}.mat",
        downloads / f"scenario {n}" / f"scenario{n}.mat",
    ]
    for path in candidates:
        if path.exists():
            return path
    return None
def get_deepsense_kinematics(mat_path: str | Path) -> DeepSenseKinematics:
    """Extract range, velocity, timestamps, and optional beam-sweep power."""
    mat_path = Path(mat_path)
    print(f"Loading DeepSense data from: {mat_path}")
    mat = loadmat(str(mat_path))
    lat1 = mat["unit1_gps1_lat"].flatten()
    lon1 = mat["unit1_gps1_lon"].flatten()
    lat2 = mat["unit2_gps1_lat"].flatten()
    lon2 = mat["unit2_gps1_lon"].flatten()
    raw_ts = mat["timestamp"].flatten()
    timestamps = np.array(
        [_parse_deepsense_timestamp(ts) for ts in raw_ts], dtype=np.float64
    )
    timestamps = _unwrap_midnight(timestamps)
    print(f"Loaded {len(timestamps)} real-world frames.")
    ranges = haversine_distance_m(lat1, lon1, lat2, lon2)
    azimuth = relative_azimuth_rad(lat1, lon1, lat2, lon2)
    dt = np.diff(timestamps)
    dt[dt <= 0] = 1e-3
    velocities = np.insert(np.diff(ranges) / dt, 0, 0.0)
    if velocities.size > 1:
        velocities[0] = velocities[1]
    pwr = _first_present(
        mat,
        (
            "unit1_pwr1_max-pwr",
            "unit1_pwr1_max-pwr_v2",
            "unit1_pwr1_best-beam",
        ),
    )
    valid_mask = (ranges > 5.0) & (np.abs(velocities) < 41.0)
    kin = DeepSenseKinematics(
        ranges_m=ranges[valid_mask],
        velocities_mps=velocities[valid_mask],
        timestamps_s=timestamps[valid_mask],
        rx_power_lin=None if pwr is None else pwr[valid_mask].astype(np.float64),
        azimuth_rad=azimuth[valid_mask].astype(np.float64),
    )
    print(f"Valid frames after filtering: {len(kin.ranges_m)}")
    return kin
if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    mat_file = find_deepsense_mat(38, root) or find_deepsense_mat(36, root)
    if mat_file is not None and mat_file.exists():
        kin = get_deepsense_kinematics(mat_file)
        print(f"Average Range: {np.mean(kin.ranges_m):.2f} m")
        print(f"Average Relative Speed: {np.mean(np.abs(kin.velocities_mps)):.2f} m/s")
        print(f"Range span: {np.min(kin.ranges_m):.2f} to {np.max(kin.ranges_m):.2f} m")
        if kin.rx_power_lin is not None:
            print(f"Beam power (linear) median: {np.median(kin.rx_power_lin):.4g}")
    else:
        print("MAT file not found. Place scenario36.mat / scenario38.mat in the repo.")
````

## File: src/fec.py
````python
"""Optional Hamming (7,4) FEC for coded-BER ablations.
The main Monte Carlo campaign stays uncoded (``SimConfig.use_hamming_fec=False``)
so Table 2 / Figure 2 remain comparable.  When the flag is on, information
bits are encoded before 16-QAM mapping and decoded after demapping.
"""
from __future__ import annotations
import numpy as np
from numpy.typing import NDArray
IntArray = NDArray[np.int_]
def n_info_bits(n_channel_bits: int) -> int:
    """Largest information length that fits in ``n_channel_bits`` Hamming blocks."""
    return (int(n_channel_bits) // 7) * 4
def _encode_block(d: np.ndarray) -> np.ndarray:
    """Even-parity Hamming(7,4): [p1, p2, d0, p4, d1, d2, d3]."""
    p1 = d[0] ^ d[1] ^ d[3]
    p2 = d[0] ^ d[2] ^ d[3]
    p4 = d[1] ^ d[2] ^ d[3]
    return np.array([p1, p2, d[0], p4, d[1], d[2], d[3]], dtype=np.int_)
def encode_hamming74(info_bits: IntArray, n_channel_bits: int) -> IntArray:
    """Encode info bits; pad unused channel bits with zeros."""
    info = np.asarray(info_bits, dtype=np.int_).ravel() % 2
    n_blocks = n_channel_bits // 7
    need = n_blocks * 4
    if info.size < need:
        info = np.concatenate([info, np.zeros(need - info.size, dtype=np.int_)])
    info = info[:need]
    coded = np.empty((n_blocks, 7), dtype=np.int_)
    blocks = info.reshape(n_blocks, 4)
    for i in range(n_blocks):
        coded[i] = _encode_block(blocks[i])
    payload = coded.reshape(-1)
    if payload.size < n_channel_bits:
        payload = np.concatenate(
            [payload, np.zeros(n_channel_bits - payload.size, dtype=np.int_)]
        )
    return payload.astype(np.int_)
def decode_hamming74(channel_bits: IntArray, n_info: int) -> IntArray:
    """Single-error-correcting Hamming decoder; return ``n_info`` information bits."""
    rx = np.asarray(channel_bits, dtype=np.int_).ravel() % 2
    n_blocks = rx.size // 7
    rx = rx[: n_blocks * 7].reshape(n_blocks, 7).copy()
    info_out = np.empty(n_blocks * 4, dtype=np.int_)
    for i in range(n_blocks):
        c = rx[i]
        s1 = c[0] ^ c[2] ^ c[4] ^ c[6]
        s2 = c[1] ^ c[2] ^ c[5] ^ c[6]
        s4 = c[3] ^ c[4] ^ c[5] ^ c[6]
        pos = int(s1 + 2 * s2 + 4 * s4)
        if 1 <= pos <= 7:
            c[pos - 1] ^= 1
        info_out[4 * i : 4 * i + 4] = (c[2], c[4], c[5], c[6])
    if info_out.size < n_info:
        info_out = np.concatenate(
            [info_out, np.zeros(n_info - info_out.size, dtype=np.int_)]
        )
    return info_out[:n_info].astype(np.int_)
````

## File: src/gps_aggregator.py
````python
"""Aggregate DeepSense GPS text logs into compact trajectory tables.
The raw scenario folders contain one GPS sample per text file.  Each file stores
latitude and longitude on two lines, while the filename encodes the sample index
and timestamp:
    gps_{index}_{HH-MM-SS.ffffff}.txt
This module converts the raw per-file logs into a tidy per-scenario table with
paired unit-1 / unit-2 kinematics suitable for predictive DFRC experiments.
"""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import re
import numpy as np
import pandas as pd
_GPS_NAME_RE = re.compile(
    r"gps_(?P<sample_idx>\d+)_(?P<hh>\d{2})-(?P<mm>\d{2})-(?P<ss>\d{2}\.\d+)\.txt$"
)
_EARTH_RADIUS_M = 6_371_000.0
def parse_gps_filename(path: Path) -> tuple[int, float]:
    """Return ``(sample_index, timestamp_seconds)`` parsed from a GPS filename."""
    match = _GPS_NAME_RE.match(path.name)
    if match is None:
        raise ValueError(f"Unexpected GPS filename format: {path.name}")
    sample_idx = int(match.group("sample_idx"))
    hh = float(match.group("hh"))
    mm = float(match.group("mm"))
    ss = float(match.group("ss"))
    return sample_idx, hh * 3600.0 + mm * 60.0 + ss
def unwrap_midnight(timestamps_s: np.ndarray) -> np.ndarray:
    """Add 24 hours after a midnight wrap so ``dt`` remains positive."""
    if timestamps_s.size == 0:
        return timestamps_s.astype(np.float64, copy=True)
    wraps = np.concatenate(([0.0], (np.diff(timestamps_s) < -12.0 * 3600.0).astype(np.float64)))
    return timestamps_s + np.cumsum(wraps) * 86400.0
def haversine_distance_m(
    lat1_deg: np.ndarray,
    lon1_deg: np.ndarray,
    lat2_deg: np.ndarray,
    lon2_deg: np.ndarray,
) -> np.ndarray:
    """Vectorized Haversine range between paired WGS-84 points."""
    phi1 = np.radians(lat1_deg)
    phi2 = np.radians(lat2_deg)
    dphi = np.radians(lat2_deg - lat1_deg)
    dlon = np.radians(lon2_deg - lon1_deg)
    a = np.sin(dphi / 2.0) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlon / 2.0) ** 2
    return 2.0 * _EARTH_RADIUS_M * np.arctan2(np.sqrt(a), np.sqrt(1.0 - a))
def relative_azimuth_rad(
    lat1_deg: np.ndarray,
    lon1_deg: np.ndarray,
    lat2_deg: np.ndarray,
    lon2_deg: np.ndarray,
) -> np.ndarray:
    """Approximate local azimuth from unit 1 to unit 2 in radians."""
    lat_mid = np.radians((lat1_deg + lat2_deg) / 2.0)
    dy = np.radians(lat2_deg - lat1_deg) * _EARTH_RADIUS_M
    dx = np.radians(lon2_deg - lon1_deg) * _EARTH_RADIUS_M * np.cos(lat_mid)
    return np.arctan2(dy, dx)
def compute_radial_velocity_mps(distance_m: np.ndarray, timestamp_s: np.ndarray) -> np.ndarray:
    """Estimate relative radial velocity from finite differences of range."""
    if distance_m.size == 0:
        return np.zeros(0, dtype=np.float64)
    if distance_m.size == 1:
        return np.zeros(1, dtype=np.float64)
    dt = np.diff(timestamp_s)
    dt[dt <= 0.0] = 1e-3
    dr = np.diff(distance_m)
    vel = dr / dt
    return np.insert(vel, 0, vel[0]).astype(np.float64, copy=False)
@dataclass(frozen=True)
class ScenarioAggregation:
    """Output of a raw GPS aggregation pass."""
    scenario_name: str
    frame: pd.DataFrame
class GPSAggregator:
    """Aggregate raw GPS text logs for a single DeepSense scenario."""
    def __init__(self, root: str | Path, tolerance_sec: float = 0.05) -> None:
        self.root = Path(root)
        self.tolerance_sec = float(tolerance_sec)
    def _read_unit_folder(self, folder: Path, unit_label: str) -> pd.DataFrame:
        rows: list[dict[str, float | int]] = []
        for path in sorted(folder.glob("gps_*.txt")):
            try:
                sample_idx, timestamp_s = parse_gps_filename(path)
                with path.open("r", encoding="utf-8") as handle:
                    values = [line.strip() for line in handle if line.strip()]
                if len(values) < 2:
                    continue
                rows.append(
                    {
                        "sample_idx": sample_idx,
                        "timestamp_s": timestamp_s,
                        f"lat_{unit_label}": float(values[0]),
                        f"lon_{unit_label}": float(values[1]),
                    }
                )
            except (OSError, ValueError):
                continue
        if not rows:
            raise FileNotFoundError(f"No valid GPS files found under {folder}")
        frame = pd.DataFrame(rows).sort_values(["sample_idx", "timestamp_s"]).reset_index(drop=True)
        frame["timestamp_s"] = unwrap_midnight(frame["timestamp_s"].to_numpy(dtype=np.float64))
        return frame
    def _pair_by_nearest_timestamp(self, unit1: pd.DataFrame, unit2: pd.DataFrame) -> pd.DataFrame:
        """Pair each unit-1 sample with the nearest unit-2 timestamp."""
        left = unit1.sort_values("timestamp_s").reset_index(drop=True)
        right = unit2.sort_values("timestamp_s").reset_index(drop=True)
        merged = pd.merge_asof(
            left,
            right,
            on="timestamp_s",
            direction="nearest",
            tolerance=self.tolerance_sec,
            suffixes=("_u1", "_u2"),
        )
        required = ["sample_idx_u2", "lat_u2", "lon_u2"]
        merged = merged.dropna(subset=required).reset_index(drop=True)
        if merged.empty:
            return merged
        merged["sample_idx_u2"] = merged["sample_idx_u2"].astype(np.int64)
        return merged
    def _pair_by_sample_order(self, unit1: pd.DataFrame, unit2: pd.DataFrame) -> pd.DataFrame:
        """Fallback pairing when timestamps drift too much for tolerant matching."""
        n = min(len(unit1), len(unit2))
        if n == 0:
            return pd.DataFrame()
        left = unit1.iloc[:n].reset_index(drop=True).rename(
            columns={"sample_idx": "sample_idx_u1", "timestamp_s": "timestamp_s_u1"}
        )
        right = unit2.iloc[:n].reset_index(drop=True).rename(
            columns={"sample_idx": "sample_idx_u2", "timestamp_s": "timestamp_s_u2"}
        )
        merged = pd.concat([left, right], axis=1)
        merged["timestamp_s"] = (
            merged["timestamp_s_u1"].to_numpy(dtype=np.float64)
            + merged["timestamp_s_u2"].to_numpy(dtype=np.float64)
        ) / 2.0
        return merged
    def _pair_units(self, unit1: pd.DataFrame, unit2: pd.DataFrame) -> pd.DataFrame:
        """Try tolerant timestamp pairing first, then sample-order fallback."""
        merged = self._pair_by_nearest_timestamp(unit1, unit2)
        if not merged.empty:
            return merged
        return self._pair_by_sample_order(unit1, unit2)
    def aggregate_scenario(self, scenario_dir: str | Path, scenario_name: str | None = None) -> ScenarioAggregation:
        """Aggregate unit-1 and unit-2 GPS text logs into one trajectory frame."""
        scenario_path = Path(scenario_dir)
        if not scenario_path.is_absolute():
            scenario_path = self.root / scenario_path
        if scenario_name is None:
            scenario_name = scenario_path.name
        unit1 = self._read_unit_folder(scenario_path / "unit1" / "gps1", "u1")
        unit2 = self._read_unit_folder(scenario_path / "unit2" / "gps1", "u2")
        merged = self._pair_units(unit1, unit2)
        if merged.empty:
            out = pd.DataFrame(
                columns=[
                    "sample_idx",
                    "timestamp_s",
                    "lat_u1",
                    "lon_u1",
                    "lat_u2",
                    "lon_u2",
                    "distance_m",
                    "v_rel_mps",
                    "azimuth_rad",
                ]
            )
            return ScenarioAggregation(scenario_name=scenario_name, frame=out)
        if "sample_idx_u1" in merged.columns:
            sample_idx = merged["sample_idx_u1"].to_numpy(dtype=np.int64)
        elif "sample_idx" in merged.columns:
            sample_idx = merged["sample_idx"].to_numpy(dtype=np.int64)
        else:
            sample_idx = np.arange(len(merged), dtype=np.int64)
        if "timestamp_s_u1" in merged.columns:
            timestamp_s = merged["timestamp_s"].to_numpy(dtype=np.float64)
        else:
            timestamp_s = merged["timestamp_s"].to_numpy(dtype=np.float64)
        distance_m = haversine_distance_m(
            merged["lat_u1"].to_numpy(dtype=np.float64),
            merged["lon_u1"].to_numpy(dtype=np.float64),
            merged["lat_u2"].to_numpy(dtype=np.float64),
            merged["lon_u2"].to_numpy(dtype=np.float64),
        )
        azimuth_rad = relative_azimuth_rad(
            merged["lat_u1"].to_numpy(dtype=np.float64),
            merged["lon_u1"].to_numpy(dtype=np.float64),
            merged["lat_u2"].to_numpy(dtype=np.float64),
            merged["lon_u2"].to_numpy(dtype=np.float64),
        )
        velocity_mps = compute_radial_velocity_mps(
            distance_m,
            merged["timestamp_s"].to_numpy(dtype=np.float64),
        )
        out = pd.DataFrame(
            {
                "sample_idx": sample_idx,
                "timestamp_s": timestamp_s,
                "lat_u1": merged["lat_u1"].astype(np.float64),
                "lon_u1": merged["lon_u1"].astype(np.float64),
                "lat_u2": merged["lat_u2"].astype(np.float64),
                "lon_u2": merged["lon_u2"].astype(np.float64),
                "distance_m": distance_m.astype(np.float64),
                "v_rel_mps": velocity_mps.astype(np.float64),
                "azimuth_rad": azimuth_rad.astype(np.float64),
            }
        )
        return ScenarioAggregation(scenario_name=scenario_name, frame=out)
    def save_hdf5(self, aggregation: ScenarioAggregation, output_path: str | Path) -> Path:
        """Persist an aggregated scenario as an HDF5 table."""
        out_path = Path(output_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        aggregation.frame.to_hdf(out_path, key="trajectory", mode="w")
        return out_path
def _looks_like_gps_root(path: Path) -> bool:
    """True when ``path`` already contains ``unit1/gps1`` and ``unit2/gps1``."""
    return (path / "unit1" / "gps1").is_dir() and (path / "unit2" / "gps1").is_dir()
def _find_gps_root_under(path: Path) -> Path | None:
    """Return ``path`` or a child that contains paired unit GPS folders."""
    if _looks_like_gps_root(path):
        return path
    if not path.is_dir():
        return None
    for child in sorted(path.iterdir()):
        if child.is_dir() and _looks_like_gps_root(child):
            return child
    return None
def _infer_workspace_root(start: Path) -> Path | None:
    probe = start.resolve()
    for _ in range(6):
        if (probe / "src").is_dir() and (probe / "main.py").is_file():
            return probe
        if probe.parent == probe:
            break
        probe = probe.parent
    return None
def _locate_gps_zip(mapped_path: Path) -> Path | None:
    """Find the ``*_gps.zip`` archive for a mapped scenario path."""
    # Mapped layout: ``.../scenarioXX_gps.zip/scenarioXX`` where the middle
    # component may be either an extracted folder or a real zip file.
    parent = mapped_path.parent
    if parent.is_file() and parent.suffix.lower() == ".zip":
        return parent
    if parent.name.lower().endswith(".zip"):
        as_file = parent.parent / parent.name
        if as_file.is_file():
            return as_file
        if parent.is_dir():
            return None  # already extracted as a folder
    for folder in (mapped_path.parent, mapped_path.parent.parent, mapped_path):
        if not folder.exists():
            continue
        for z in folder.glob("*_gps.zip"):
            if z.is_file():
                return z
    return None
def ensure_extracted_gps_dir(
    path: str | Path,
    *,
    workspace_root: str | Path | None = None,
) -> Path:
    """Resolve a scenario GPS root, extracting a zip archive once if needed.
    Extracted trees land under ``data/extracted/<scenario>/`` inside the repo.
    """
    import zipfile
    target = Path(path)
    found = _find_gps_root_under(target)
    if found is not None:
        return found
    # Already-extracted folder named like the zip (DeepSense 36/38 layout).
    if target.parent.is_dir() and target.parent.name.lower().endswith(".zip"):
        found = _find_gps_root_under(target.parent)
        if found is not None:
            return found
    zip_path = _locate_gps_zip(target)
    if zip_path is None:
        raise FileNotFoundError(f"GPS root not found and no extractable zip near {target}")
    ws = Path(workspace_root) if workspace_root is not None else _infer_workspace_root(zip_path)
    scenario_key = zip_path.stem.replace("_gps", "")
    out_root = (ws / "data" / "extracted" / scenario_key) if ws is not None else (
        zip_path.parent / "extracted" / scenario_key
    )
    if out_root.exists():
        found = _find_gps_root_under(out_root)
        if found is not None:
            return found
    out_root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(out_root)
    (out_root / ".extracted_from").write_text(str(zip_path.resolve()), encoding="utf-8")
    found = _find_gps_root_under(out_root)
    if found is not None:
        return found
    named = out_root / target.name
    found = _find_gps_root_under(named) if named.exists() else None
    if found is not None:
        return found
    raise FileNotFoundError(f"Extracted {zip_path} to {out_root} but unit1/gps1 was not found")
def build_default_scenario_map(root: str | Path) -> dict[str, Path]:
    """Return the known raw DeepSense GPS scenario paths under the workspace."""
    base = Path(root)
    return {
        "scenario36": base / "scenario 36" / "part 1" / "scenario36_gps.zip" / "scenario36",
        "scenario37": base / "scenario 37" / "scenario37_gps.zip" / "scenario37",
        "scenario38": base / "scenario 38" / "scenario38_gps.zip" / "scenario38",
        "scenario39": base / "scenario 39" / "scenario39_gps.zip" / "scenario39",
    }
````

## File: src/gps_predictor.py
````python
"""GPS-aided forward Doppler prediction and waveform pre-compensation."""
from __future__ import annotations
from collections import deque
from dataclasses import dataclass
import numpy as np
from numpy.typing import NDArray
from src.config import SPEED_OF_LIGHT
RealArray = NDArray[np.float64]
ComplexArray = NDArray[np.complex128]
@dataclass(frozen=True)
class PredictionResult:
    """One-step-ahead kinematic and Doppler prediction."""
    predicted_range_m: float
    predicted_velocity_mps: float
    predicted_comm_doppler_hz: float
    predicted_radar_doppler_hz: float
    horizon_s: float
    predicted_azimuth_rad: float = 0.0
    predicted_azimuth_std_rad: float = float("nan")
    predicted_range_std_m: float = float("nan")
def wrap_angle_rad(angle_rad: float) -> float:
    """Wrap an angle to (-pi, pi]."""
    return float(np.arctan2(np.sin(float(angle_rad)), np.cos(float(angle_rad))))
def prediction_from_state(
    carrier_hz: float,
    range_m: float,
    velocity_mps: float,
    horizon_s: float,
    azimuth_rad: float = 0.0,
    *,
    azimuth_std_rad: float = float("nan"),
    range_std_m: float = float("nan"),
) -> PredictionResult:
    """Pack a kinematic triple into the shared forecast dataclass."""
    v_hat = float(velocity_mps)
    comm = float(carrier_hz) * v_hat / SPEED_OF_LIGHT
    return PredictionResult(
        predicted_range_m=float(range_m),
        predicted_velocity_mps=v_hat,
        predicted_comm_doppler_hz=comm,
        predicted_radar_doppler_hz=2.0 * comm,
        horizon_s=float(horizon_s),
        predicted_azimuth_rad=wrap_angle_rad(azimuth_rad),
        predicted_azimuth_std_rad=float(azimuth_std_rad),
        predicted_range_std_m=float(range_std_m),
    )
class GPSVelocityPredictor:
    """Constant-velocity Kalman predictor specialized for relative range history."""
    def __init__(
        self,
        carrier_hz: float,
        process_accel_std_mps2: float = 2.5,
        meas_std_range_m: float = 1.5,
        meas_std_vel_mps: float = 1.5,
        history_len: int = 32,
    ) -> None:
        self.carrier_hz = float(carrier_hz)
        self.sigma_accel = float(process_accel_std_mps2)
        self.R = np.diag(
            [
                max(float(meas_std_range_m) ** 2, 1e-6),
                max(float(meas_std_vel_mps) ** 2, 1e-6),
            ]
        ).astype(np.float64)
        self.H = np.eye(2, dtype=np.float64)
        self.x = np.zeros(2, dtype=np.float64)
        self.P = np.diag([100.0, 100.0]).astype(np.float64)
        self.initialized = False
        self.last_azimuth_rad: float = 0.0
        self.history: deque[tuple[float, float, float]] = deque(maxlen=max(int(history_len), 2))
    def _process_noise(self, dt_s: float) -> RealArray:
        dt = max(float(dt_s), 1e-6)
        q = self.sigma_accel ** 2
        dt2 = dt * dt
        dt3 = dt2 * dt
        dt4 = dt2 * dt2
        return q * np.array(
            [[dt4 / 4.0, dt3 / 2.0], [dt3 / 2.0, dt2]],
            dtype=np.float64,
        )
    def predict_state(self, dt_s: float) -> tuple[RealArray, RealArray]:
        """Return the predicted state/covariance without mutating the filter."""
        dt = max(float(dt_s), 1e-6)
        f = np.array([[1.0, dt], [0.0, 1.0]], dtype=np.float64)
        x_pred = f @ self.x
        p_pred = f @ self.P @ f.T + self._process_noise(dt)
        return x_pred, p_pred
    def predict(self, dt_s: float) -> None:
        """Advance the internal state by ``dt_s`` seconds."""
        self.x, self.P = self.predict_state(dt_s)
    def update(self, range_m: float, velocity_mps: float) -> None:
        """Measurement update with observed relative range and radial velocity."""
        z = np.array([float(range_m), float(velocity_mps)], dtype=np.float64)
        if not self.initialized:
            self.x = z.copy()
            self.P = np.diag([self.R[0, 0] * 25.0, self.R[1, 1] * 25.0]).astype(np.float64)
            self.initialized = True
            return
        s = self.H @ self.P @ self.H.T + self.R
        k = self.P @ self.H.T @ np.linalg.inv(s)
        innovation = z - self.H @ self.x
        self.x = self.x + k @ innovation
        i_kh = np.eye(2, dtype=np.float64) - k @ self.H
        self.P = i_kh @ self.P @ i_kh.T + k @ self.R @ k.T
    def ingest(
        self,
        timestamp_s: float,
        range_m: float,
        velocity_mps: float,
        azimuth_rad: float | None = None,
    ) -> None:
        """Consume a measurement sequence one frame at a time."""
        ts = float(timestamp_s)
        if self.history:
            dt = ts - self.history[-1][0]
            if dt > 0.0:
                self.predict(dt)
        self.update(range_m, velocity_mps)
        if azimuth_rad is not None:
            self.last_azimuth_rad = wrap_angle_rad(azimuth_rad)
        self.history.append((ts, float(range_m), float(velocity_mps)))
    def predict_horizon(self, horizon_s: float) -> PredictionResult:
        """Forecast relative state and comm/radar Doppler over ``horizon_s``.
        Azimuth is a lag-1 copy (this filter is 2-state range/velocity only).
        """
        x_pred, _p_pred = self.predict_state(float(horizon_s))
        return prediction_from_state(
            self.carrier_hz,
            float(x_pred[0]),
            float(x_pred[1]),
            float(horizon_s),
            self.last_azimuth_rad,
        )
def phase_ramp(
    n_samples: int,
    sample_rate_hz: float,
    doppler_hz: float,
    *,
    sign: float = -1.0,
) -> ComplexArray:
    """Return a complex exponential used for Doppler pre/post compensation."""
    t = np.arange(int(n_samples), dtype=np.float64) / float(sample_rate_hz)
    ramp = np.exp(1j * sign * 2.0 * np.pi * float(doppler_hz) * t)
    return np.asarray(ramp, dtype=np.complex128)
def apply_doppler_precompensation(
    signal: ComplexArray,
    sample_rate_hz: float,
    predicted_doppler_hz: float,
) -> ComplexArray:
    """Pre-rotate a time-domain waveform to cancel the predicted Doppler."""
    ramp = phase_ramp(signal.size, sample_rate_hz, predicted_doppler_hz, sign=-1.0)
    return np.asarray(signal, dtype=np.complex128) * ramp
class LinearExtrapolationPredictor:
    """Constant-turn-rate / constant-acceleration linear baseline.
    Azimuth uses a wrap-aware finite-difference rate over the last ``rate_window``
    samples; range/velocity use the matching acceleration estimate.
    """
    def __init__(
        self,
        carrier_hz: float,
        *,
        rate_window: int = 5,
        history_len: int = 32,
    ) -> None:
        self.carrier_hz = float(carrier_hz)
        self.rate_window = max(int(rate_window), 2)
        self.history: deque[tuple[float, float, float, float]] = deque(
            maxlen=max(int(history_len), self.rate_window)
        )
    def ingest(
        self,
        timestamp_s: float,
        range_m: float,
        velocity_mps: float,
        azimuth_rad: float | None = None,
    ) -> None:
        az = wrap_angle_rad(0.0 if azimuth_rad is None else float(azimuth_rad))
        self.history.append((float(timestamp_s), float(range_m), float(velocity_mps), az))
    def _rates(self) -> tuple[float, float, float, float, float]:
        """Return (r, v, az, omega_rad_s, accel_mps2) from the recent window."""
        if not self.history:
            return 0.0, 0.0, 0.0, 0.0, 0.0
        rows = list(self.history)[-self.rate_window :]
        t = np.asarray([p[0] for p in rows], dtype=np.float64)
        r = np.asarray([p[1] for p in rows], dtype=np.float64)
        v = np.asarray([p[2] for p in rows], dtype=np.float64)
        az = np.asarray([p[3] for p in rows], dtype=np.float64)
        r_last, v_last, az_last = float(r[-1]), float(v[-1]), float(az[-1])
        if len(rows) < 2:
            return r_last, v_last, az_last, 0.0, 0.0
        dt = np.diff(t)
        dt = np.maximum(dt, 1e-6)
        daz = np.arctan2(np.sin(np.diff(az)), np.cos(np.diff(az)))
        omega = float(np.mean(daz / dt))
        accel = float(np.mean(np.diff(v) / dt))
        return r_last, v_last, az_last, omega, accel
    def predict_horizon(self, horizon_s: float) -> PredictionResult:
        h = float(horizon_s)
        r, v, az, omega, accel = self._rates()
        r_hat = r + v * h + 0.5 * accel * h * h
        v_hat = v + accel * h
        az_hat = wrap_angle_rad(az + omega * h)
        return prediction_from_state(self.carrier_hz, r_hat, v_hat, h, az_hat)
````

## File: src/hybrid_predictor.py
````python
"""Residual ("hybrid") GPS predictor: linear CTR baseline + learned GRU correction.
## Why this exists
On held-out Scenario 39 the standalone GRU (src/ml_predictor.py) still loses
to both lag-1 and the plain linear constant-turn-rate (CTR) baseline, even
after the sin/cos azimuth encoding fix (Phase 4 headline table: GRU C4 AF
-3.44 dB vs. linear CTR C4 AF -0.04 dB, essentially tied with lag-1's
-0.03 dB). The most likely remaining reason is *not* architecture capacity
-- it's that the GRU is asked to learn the entire R/v/azimuth extrapolation
mapping from just two trajectories (Scenarios 36+38), while a two-line
constant-turn-rate formula already captures most of that mapping's
structure for free (no data needed at all).
Standard fix for "a strong hand-built baseline exists and a small dataset
prevents a network from rediscovering it": don't ask the network to learn
the whole state, ask it to learn the *residual* on top of the baseline.
    linear_hat  = linear_CTR(history, horizon)          # closed form, no training
    residual    = GRU(history, horizon)                 # learned correction
    final_hat   = linear_hat + residual
This has two concrete advantages for this exact dataset:
  1. If the CTR model is already near-optimal (as the Phase 4 table
     suggests for most of Scenario 39), the network can simply learn to
     output ~0 and the hybrid trivially matches the linear baseline instead
     of the -3.44 dB collapse the from-scratch GRU currently produces.
  2. If there is a real nonlinear correction the CTR model is missing
     (e.g. accelerating turns the constant-turn-rate assumption
     under-models), the network only has to learn *that* residual --
     typically smaller-magnitude and more stationary across trajectories
     than the raw signal -- which is an easier target for 2-trajectory
     training data than the raw state.
This is additive: it does not replace src/ml_predictor.py or
src/gps_predictor.py, and does not touch Phase 1-3. It gives Phase 4 a
third controller option (alongside "gru" and "linear") to try before
concluding the negative result is final.
"""
from __future__ import annotations
from collections import deque
from pathlib import Path
from typing import Any
import numpy as np
from numpy.typing import NDArray
from src.data_generator import N_FEATURES, N_TARGETS
from src.gps_predictor import PredictionResult, prediction_from_state, wrap_angle_rad
from src.ml_predictor import (
    FEATURE_DIM,
    HORIZON_REF_S,
    MultiTaskGPSPredictor,
    apply_normalizer,
    feature_normalizer,
    _configure_torch_runtime,
    _torch,
)
RATE_WINDOW_DEFAULT = 5
def _torch_mod():
    return _torch()
def linear_ctr_baseline_batch(
    features: NDArray[np.float64],
    horizons_s: NDArray[np.float64],
    *,
    rate_window: int = RATE_WINDOW_DEFAULT,
    gps_dt_s: float = 1.0 / 10.0,
) -> NDArray[np.float64]:
    """Vectorized linear constant-turn-rate baseline over a batch of windows.
    ``features``: (N, W, 5) = [R, v, sin_az, cos_az, dv] (raw, NOT
    normalized -- pass the same arrays that go into ``windows_from_arrays``,
    before ``apply_normalizer``).
    ``horizons_s``: (N,) forecast horizon per sample.
    Returns baseline targets (N, 4) = [R_hat, v_hat, sin_az_hat, cos_az_hat],
    matching the ``TARGET_NAMES`` layout in ``src.data_generator`` so it can
    be subtracted from / added back to true targets directly.
    Mirrors ``src.gps_predictor.LinearExtrapolationPredictor`` (same
    ``rate_window``, same wrap-aware finite-difference rate), but vectorized
    over a whole training batch instead of run incrementally sample-by-
    sample, and assumes uniform nominal GPS spacing within each window
    (consistent with how the causal windows are built in
    ``src.data_generator.windows_from_arrays``).
    """
    x = np.asarray(features, dtype=np.float64)
    h = np.asarray(horizons_s, dtype=np.float64)
    rw = max(int(rate_window), 2)
    w = x.shape[1]
    rw = min(rw, w)
    r = x[:, :, 0]
    v = x[:, :, 1]
    sin_az = x[:, :, 2]
    cos_az = x[:, :, 3]
    az = np.arctan2(sin_az, cos_az)
    r_tail = r[:, -rw:]
    v_tail = v[:, -rw:]
    az_tail = az[:, -rw:]
    r_last = r_tail[:, -1]
    v_last = v_tail[:, -1]
    az_last = az_tail[:, -1]
    dt = float(gps_dt_s)
    if rw >= 2:
        d_az = np.arctan2(np.sin(np.diff(az_tail, axis=1)), np.cos(np.diff(az_tail, axis=1)))
        omega = np.mean(d_az / dt, axis=1)
        accel = np.mean(np.diff(v_tail, axis=1) / dt, axis=1)
    else:
        omega = np.zeros(x.shape[0], dtype=np.float64)
        accel = np.zeros(x.shape[0], dtype=np.float64)
    r_hat = r_last + v_last * h + 0.5 * accel * h * h
    v_hat = v_last + accel * h
    az_hat = np.arctan2(np.sin(az_last + omega * h), np.cos(az_last + omega * h))
    return np.stack([r_hat, v_hat, np.sin(az_hat), np.cos(az_hat)], axis=1)
def residual_loss(mean, target_residual):
    """Plain MSE on the residual (no unit-norm term: a residual is not
    itself required to sit on the unit circle, only ``baseline + residual``
    reconstructed post-hoc needs to make sense as sin/cos, and that's
    softly true because the residual is expected to be small when the
    linear baseline is already close).
    """
    torch = _torch_mod()
    mse_r = torch.mean((mean[:, 0] - target_residual[:, 0]) ** 2)
    mse_v = torch.mean((mean[:, 1] - target_residual[:, 1]) ** 2)
    mse_az = torch.mean(
        (mean[:, 2] - target_residual[:, 2]) ** 2 + (mean[:, 3] - target_residual[:, 3]) ** 2
    )
    total = mse_r + mse_v + mse_az
    return total, {
        "mse_range_resid": float(mse_r.item()),
        "mse_vel_resid": float(mse_v.item()),
        "mse_az_resid": float(mse_az.item()),
    }
def train_hybrid_residual_gru(
    features: NDArray[np.float64],
    targets: NDArray[np.float64],
    *,
    horizons_s: NDArray[np.float64] | None = None,
    val_features: NDArray[np.float64] | None = None,
    val_targets: NDArray[np.float64] | None = None,
    val_horizons_s: NDArray[np.float64] | None = None,
    epochs: int = 40,
    batch_size: int = 128,
    lr: float = 5e-4,
    hidden_size: int = 64,
    seed: int = 2026,
    device: str | None = None,
    horizon_ref_s: float = HORIZON_REF_S,
    rate_window: int = RATE_WINDOW_DEFAULT,
    gps_dt_s: float = 1.0 / 10.0,
) -> tuple[MultiTaskGPSPredictor, dict[str, Any]]:
    """Train a GRU to predict the residual on top of the linear CTR baseline.
    Same input/output shapes as ``train_multitask_gru`` in
    ``src.ml_predictor`` (features (N, W, 5), targets (N, 4)) so it is a
    drop-in alternative in ``scripts/train_gps_predictor.py`` -- only the
    training target changes (residual instead of raw state) and the loss
    (plain MSE, no unit-norm penalty).
    """
    if features.shape[-1] != FEATURE_DIM or features.shape[-1] != N_FEATURES:
        raise ValueError(f"Expected feature width {FEATURE_DIM}, got {features.shape[-1]}.")
    if targets.shape[-1] != N_TARGETS:
        raise ValueError(f"Expected target width {N_TARGETS}, got {targets.shape[-1]}.")
    torch = _torch_mod()
    torch.manual_seed(int(seed))
    np.random.seed(int(seed))
    if horizons_s is None:
        h = np.full(features.shape[0], horizon_ref_s, dtype=np.float64)
    else:
        h = np.asarray(horizons_s, dtype=np.float64)
    baseline = linear_ctr_baseline_batch(features, h, rate_window=rate_window, gps_dt_s=gps_dt_s)
    residual_target = np.asarray(targets, dtype=np.float64) - baseline
    mu, sd = feature_normalizer(features)
    x = apply_normalizer(features, mu, sd)
    y = residual_target
    finite = np.isfinite(x).all(axis=(1, 2)) & np.isfinite(y).all(axis=1) & np.isfinite(h)
    if not bool(finite.all()):
        x, y, h = x[finite], y[finite], h[finite]
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    _configure_torch_runtime(torch, device)
    x_t = torch.from_numpy(np.ascontiguousarray(x, dtype=np.float32)).to(device)
    y_t = torch.from_numpy(np.ascontiguousarray(y, dtype=np.float32)).to(device)
    h_t = torch.from_numpy(np.ascontiguousarray(h, dtype=np.float32)).to(device)
    model = MultiTaskGPSPredictor(hidden_size=hidden_size, horizon_ref_s=horizon_ref_s).to(device)
    model.train(True)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    n = int(x_t.shape[0])
    bs = max(int(batch_size), 1)
    history: list[dict[str, float]] = []
    xv = yv = hv = None
    if val_features is not None and val_targets is not None and val_features.size:
        vh = (
            np.full(val_features.shape[0], horizon_ref_s, dtype=np.float64)
            if val_horizons_s is None
            else np.asarray(val_horizons_s, dtype=np.float64)
        )
        val_baseline = linear_ctr_baseline_batch(
            val_features, vh, rate_window=rate_window, gps_dt_s=gps_dt_s
        )
        val_residual_target = np.asarray(val_targets, dtype=np.float64) - val_baseline
        n_val = min(int(val_features.shape[0]), 2048)
        xv = torch.from_numpy(
            np.ascontiguousarray(apply_normalizer(val_features[:n_val], mu, sd), dtype=np.float32)
        ).to(device)
        yv = torch.from_numpy(
            np.ascontiguousarray(val_residual_target[:n_val], dtype=np.float32)
        ).to(device)
        hv = torch.from_numpy(np.ascontiguousarray(vh[:n_val], dtype=np.float32)).to(device)
    for epoch in range(int(epochs)):
        perm_np = np.random.permutation(n)
        epoch_loss = 0.0
        n_batches = 0
        for start in range(0, n, bs):
            sl = perm_np[start : start + bs]
            mean, _logvar = model.forward(x_t[sl], h_t[sl])
            loss, _parts = residual_loss(mean, y_t[sl])
            if not torch.isfinite(loss):
                continue
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            epoch_loss += float(loss.item())
            n_batches += 1
        row = {"epoch": float(epoch + 1), "loss": epoch_loss / max(n_batches, 1)}
        if xv is not None and yv is not None and hv is not None:
            model.eval()
            with torch.inference_mode():
                mean_v, _lv = model.forward(xv, hv)
                vloss, _parts = residual_loss(mean_v, yv)
            row["val_loss"] = float(vloss.item())
            model.train(True)
        print(
            f"  [hybrid] epoch {int(epoch)+1}/{int(epochs)} loss={row['loss']:.5f}"
            + (f" val={row['val_loss']:.5f}" if "val_loss" in row else ""),
            flush=True,
        )
        history.append(row)
    meta = {
        "feature_mean": mu.tolist(),
        "feature_std": sd.tolist(),
        "hidden_size": hidden_size,
        "n_layers": 2,
        "input_dim": FEATURE_DIM,
        "target_dim": N_TARGETS,
        "epochs": epochs,
        "history": history,
        "n_train": int(n),
        "horizon_conditioned": True,
        "horizon_ref_s": float(horizon_ref_s),
        "azimuth_encoding": "sincos",
        # Distinguishes this checkpoint from a raw-target ml_predictor.py
        # checkpoint: the network output must be added to a linear CTR
        # baseline, not used directly as the state estimate.
        "predictor_kind": "hybrid_residual_ctr",
        "rate_window": int(rate_window),
        "gps_dt_s": float(gps_dt_s),
    }
    model.eval()
    return model, meta
def evaluate_hybrid_predictions(
    model: MultiTaskGPSPredictor,
    features: NDArray[np.float64],
    targets: NDArray[np.float64],
    meta: dict[str, Any],
    *,
    horizons_s: NDArray[np.float64] | None = None,
    device: str | None = None,
) -> dict[str, float]:
    """Same metric definitions as ``src.ml_predictor.evaluate_predictions``,
    but adds the linear baseline back to the network's residual output
    before scoring, and reports the linear-only baseline alongside for a
    direct apples-to-apples comparison in the same call.
    """
    torch = _torch_mod()
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    mu = np.asarray(meta["feature_mean"], dtype=np.float64)
    sd = np.asarray(meta["feature_std"], dtype=np.float64)
    href = float(meta.get("horizon_ref_s", HORIZON_REF_S))
    h = (
        np.full(features.shape[0], href, dtype=np.float64)
        if horizons_s is None
        else np.asarray(horizons_s, dtype=np.float64)
    )
    rate_window = int(meta.get("rate_window", RATE_WINDOW_DEFAULT))
    gps_dt_s = float(meta.get("gps_dt_s", 1.0 / 10.0))
    baseline = linear_ctr_baseline_batch(features, h, rate_window=rate_window, gps_dt_s=gps_dt_s)
    n = int(features.shape[0])
    chunks: list[Any] = []
    batch = 4096
    _configure_torch_runtime(torch, device)
    with torch.inference_mode():
        for start in range(0, n, batch):
            sl = slice(start, min(start + batch, n))
            xb = torch.from_numpy(
                np.ascontiguousarray(apply_normalizer(features[sl], mu, sd), dtype=np.float32)
            ).to(device)
            hb = torch.from_numpy(np.ascontiguousarray(h[sl], dtype=np.float32)).to(device)
            mean, _lv = model.forward(xb, hb)
            chunks.append(mean.detach().cpu().numpy())
    residual_hat = np.concatenate(chunks, axis=0) if chunks else np.zeros((0, N_TARGETS), dtype=np.float32)
    pred = baseline + residual_hat
    def _score(p: NDArray[np.float64]) -> dict[str, float]:
        r_rmse = float(np.sqrt(np.mean((p[:, 0] - targets[:, 0]) ** 2)))
        v_rmse = float(np.sqrt(np.mean((p[:, 1] - targets[:, 1]) ** 2)))
        az_pred = np.arctan2(p[:, 2], p[:, 3])
        az_true = np.arctan2(targets[:, 2], targets[:, 3])
        az_err = np.arctan2(np.sin(az_pred - az_true), np.cos(az_pred - az_true))
        az_rmse_deg = float(np.sqrt(np.mean(az_err**2)) * 180.0 / np.pi)
        return {"range_rmse_m": r_rmse, "velocity_rmse_mps": v_rmse, "azimuth_rmse_deg": az_rmse_deg}
    out = {f"hybrid_{k}": v for k, v in _score(pred).items()}
    out.update({f"linear_only_{k}": v for k, v in _score(baseline).items()})
    out["n"] = float(targets.shape[0])
    return out
class HybridKinematicPredictor:
    """Drop-in ``ingest``/``predict_horizon`` wrapper: linear CTR baseline
    plus a learned GRU residual correction, matching the
    :class:`~src.ml_predictor.MLKinematicPredictor` interface so it can be
    swapped into Phase 4 (``scripts/run_phase4_campaign.py``) as a third
    controller alongside ``"gru"`` and ``"linear"``.
    """
    def __init__(
        self,
        carrier_hz: float,
        model: MultiTaskGPSPredictor,
        meta: dict[str, Any],
        *,
        history_len: int = 30,
        rate_window: int = RATE_WINDOW_DEFAULT,
        device: str | None = None,
    ) -> None:
        torch = _torch_mod()
        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
        if meta.get("predictor_kind") != "hybrid_residual_ctr":
            raise ValueError(
                "This checkpoint was not trained with "
                "train_hybrid_residual_gru; its output is a raw state "
                "estimate, not a residual, and adding a linear baseline to "
                "it would double-count the kinematics."
            )
        self.carrier_hz = float(carrier_hz)
        self.model = model.to(device).eval()
        self.meta = meta
        self.device = device
        self.history_len = max(int(history_len), 2)
        self.rate_window = max(int(rate_window), 2)
        self.mu = np.asarray(meta["feature_mean"], dtype=np.float64)
        self.sd = np.asarray(meta["feature_std"], dtype=np.float64)
        self.gps_dt_s = float(meta.get("gps_dt_s", 1.0 / 10.0))
        self.history: deque[tuple[float, float, float, float]] = deque(maxlen=self.history_len)
    @classmethod
    def from_path(
        cls,
        carrier_hz: float,
        path: str | Path,
        *,
        history_len: int = 30,
        device: str | None = None,
    ) -> "HybridKinematicPredictor":
        from src.ml_predictor import load_checkpoint
        model, meta = load_checkpoint(path, device=device)
        return cls(
            carrier_hz,
            model,
            meta,
            history_len=history_len,
            rate_window=int(meta.get("rate_window", RATE_WINDOW_DEFAULT)),
            device=device,
        )
    def ingest(
        self,
        timestamp_s: float,
        range_m: float,
        velocity_mps: float,
        azimuth_rad: float | None = None,
    ) -> None:
        az = wrap_angle_rad(0.0 if azimuth_rad is None else azimuth_rad)
        self.history.append((float(timestamp_s), float(range_m), float(velocity_mps), az))
    def _fallback(self, horizon_s: float) -> PredictionResult:
        if not self.history:
            return prediction_from_state(self.carrier_hz, 0.0, 0.0, horizon_s, 0.0)
        _t, r, v, az = self.history[-1]
        return prediction_from_state(self.carrier_hz, r + v * float(horizon_s), v, horizon_s, az)
    def _window_and_baseline(self, horizon_s: float):
        if len(self.history) < self.history_len:
            return None, None
        rows = list(self.history)
        r = np.array([p[1] for p in rows], dtype=np.float64)
        v = np.array([p[2] for p in rows], dtype=np.float64)
        az = np.array([p[3] for p in rows], dtype=np.float64)
        dv = np.zeros(self.history_len, dtype=np.float64)
        dv[1:] = np.diff(v)
        sin_az, cos_az = np.sin(az), np.cos(az)
        feat = np.stack([r, v, sin_az, cos_az, dv], axis=1)[None, ...]
        baseline = linear_ctr_baseline_batch(
            feat, np.array([horizon_s], dtype=np.float64),
            rate_window=self.rate_window, gps_dt_s=self.gps_dt_s,
        )
        return feat, baseline
    def predict_horizon(self, horizon_s: float) -> PredictionResult:
        feat, baseline = self._window_and_baseline(horizon_s)
        if feat is None:
            return self._fallback(horizon_s)
        torch = _torch_mod()
        x = apply_normalizer(feat, self.mu, self.sd)
        xb = torch.tensor(x, dtype=torch.float32, device=self.device)
        hb = torch.tensor([float(horizon_s)], dtype=torch.float32, device=self.device)
        with torch.no_grad():
            mean, logvar = self.model.forward(xb, hb)
        residual = mean[0].cpu().numpy()
        pred = baseline[0] + residual
        r_hat, v_hat, sin_hat, cos_hat = (float(p) for p in pred)
        az_hat = wrap_angle_rad(float(np.arctan2(sin_hat, cos_hat)))
        stds = np.sqrt(np.exp(np.clip(logvar[0].cpu().numpy(), -10.0, 10.0)))
        return prediction_from_state(
            self.carrier_hz,
            r_hat,
            v_hat,
            float(horizon_s),
            az_hat,
            azimuth_std_rad=float(stds[2]),
            range_std_m=float(stds[0]),
        )
````

## File: src/isac_estimator.py
````python
"""Radar parameter estimation and communication MMSE equalization on the DD grid.
Radar
-----
Under rectangular-pulse OTFS the Delay-Doppler input-output relation is a
2-D circular convolution with a sparse spreading function h[ℓ, k].  A
high-energy impulse pilot at (ℓ_p, k_p) therefore images h around the
received coordinates (ℓ_p + ℓ_τ, k_p + k_ν).  Matched filtering with the
known pilot, 2-D peak search, and separable parabolic interpolation yield
fractional delay / Doppler indices which convert to
    R = c τ / 2 ,     v = c ν / (2 f_c) .
Communication
-------------
The same pilot image is used as a sparse DD-domain channel estimate.
The reconstructed pilot echo h ⊛ x_pilot is subtracted (SIC) so the
Wiener filter sees a zero-mean data grid.  Equalization is then
    X̂ = IFFT2{ H* Y_data  /  (|H|² + σ²/σ_x² + λ |H|²) }
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from numpy.typing import NDArray
from scipy.fft import fft2, ifft2
from src.channel import two_way_range_m, two_way_velocity_mps
from src.config import SPEED_OF_LIGHT, SimConfig
from src.otfs_modem import bits_to_qam16, qam16_to_bits
ComplexArray = NDArray[np.complex128]
RealArray = NDArray[np.float64]
BoolArray = NDArray[np.bool_]
IntArray = NDArray[np.int_]
def _wrap_half(index: float, size: int) -> float:
    """Wrap a (possibly fractional) index into ``(-size/2, size/2]``."""
    return float((index + size / 2.0) % size - size / 2.0)
def _parabolic_offset(left: float, center: float, right: float) -> float:
    """Sub-bin offset from a 3-point parabolic fit to a discrete peak.
    The interpolator is applied to |·|^2 samples.  The returned offset is
    clipped to [-0.5, 0.5] to reject pathological noise-only denominators.
    """
    denom = left - 2.0 * center + right
    if abs(denom) < 1e-18:
        return 0.0
    offset = 0.5 * (left - right) / denom
    return float(np.clip(offset, -0.5, 0.5))
def _quadratic_peak_offset(
    mag2: RealArray, ell0: int, k0: int
) -> tuple[float, float]:
    """Sub-bin (Δℓ, Δk) from a 3x3 least-squares quadratic surface fit."""
    m, n = mag2.shape
    xs: list[float] = []
    ys: list[float] = []
    zs: list[float] = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            xs.append(float(dx))
            ys.append(float(dy))
            zs.append(float(mag2[(ell0 + dx) % m, (k0 + dy) % n]))
    x = np.asarray(xs)
    y = np.asarray(ys)
    design = np.column_stack([np.ones(9), x, y, x**2, y**2, x * y])
    coef, *_ = np.linalg.lstsq(design, np.asarray(zs), rcond=None)
    _a, b, c, d, e, f = coef
    hess = np.array([[2.0 * d, f], [f, 2.0 * e]], dtype=np.float64)
    try:
        delta = np.linalg.solve(hess, np.array([-b, -c], dtype=np.float64))
    except np.linalg.LinAlgError:
        return 0.0, 0.0
    return float(np.clip(delta[0], -0.75, 0.75)), float(np.clip(delta[1], -0.75, 0.75))
def matched_filter_dd(
    y_dd: ComplexArray,
    pilot_loc: tuple[int, int],
    pilot_value: complex,
) -> ComplexArray:
    """Circular 2-D matched filter of the received DD grid against the known pilot.
    For an impulse pilot of amplitude P at (ℓ_p, k_p) this is a conjugated
    circular shift of Y, implemented via the convolution theorem:
        MF = IFFT2{ FFT2(Y) · conj(FFT2(template)) }
    """
    template = np.zeros_like(y_dd)
    ell_p, k_p = pilot_loc
    template[ell_p, k_p] = pilot_value
    y_f = fft2(y_dd)
    t_f = fft2(template)
    mf = ifft2(y_f * np.conjugate(t_f))
    energy = float(np.abs(pilot_value) ** 2)
    if energy > 0.0:
        mf = mf / energy
    return mf.astype(np.complex128, copy=False)
def estimate_dd_channel(
    y_dd: ComplexArray,
    pilot_loc: tuple[int, int],
    pilot_value: complex,
    delay_span: int,
    doppler_span: int,
    *,
    relative_threshold: float = 0.02,
) -> ComplexArray:
    """Least-squares DD spreading-function estimate from the protected pilot region.
    Because X is zero in a guard larger than the channel support, the received
    bins around the transmit pilot satisfy  Y[ℓ_p + ℓ, k_p + k] ≈ P · h[ℓ, k]
    for the *physical* support ℓ ∈ {0..L}, k ∈ {-K..K}.  Values outside that
    support are left at zero so Doppler-shifted data at the guard edge cannot
    pollute the CSI.      Taps more than ``relative_threshold`` below the peak
    (linear) are also zeroed.  Default 0.02 keeps weak TDL-D
    clutter that a 0.05 cutoff was discarding (that cutoff was
    the main BER-floor contributor).
    """
    m, n = y_dd.shape
    ell_p, k_p = pilot_loc
    h_est = np.zeros((m, n), dtype=np.complex128)
    if abs(pilot_value) < 1e-18:
        return h_est
    ell_off = np.arange(0, delay_span + 1, dtype=np.int_)
    k_off_signed = np.arange(-doppler_span, doppler_span + 1, dtype=np.int_)
    ell_rx = (ell_p + ell_off) % m
    k_rx = (k_p + k_off_signed) % n
    window = y_dd[np.ix_(ell_rx, k_rx)] / pilot_value
    h_est[np.ix_(ell_off % m, k_off_signed % n)] = window
    peak = float(np.max(np.abs(h_est)))
    if peak > 0.0 and relative_threshold > 0.0:
        h_est[np.abs(h_est) < relative_threshold * peak] = 0.0
    return h_est
def find_interpolated_peak(
    z: ComplexArray,
    search_ell: NDArray[np.int_],
    search_k: NDArray[np.int_],
) -> tuple[float, float, float]:
    """Argmax of |z|^2 over a (wrapped) search window, with parabolic refinement.
    Returns
    -------
    ell_hat, k_hat, peak_mag
        Fractional peak coordinates in the *global* DD index system, and the
        interpolated |z| magnitude at the discrete argmax.
    """
    m, n = z.shape
    mag2_full = np.abs(z) ** 2
    mag2 = mag2_full[np.ix_(search_ell, search_k)]
    loc = np.unravel_index(int(np.argmax(mag2)), mag2.shape)
    i_loc, j_loc = int(loc[0]), int(loc[1])
    ell0 = int(search_ell[i_loc])
    k0 = int(search_k[j_loc])
    left_e = mag2_full[(ell0 - 1) % m, k0]
    mid_e = mag2_full[ell0, k0]
    right_e = mag2_full[(ell0 + 1) % m, k0]
    left_k = mag2_full[ell0, (k0 - 1) % n]
    right_k = mag2_full[ell0, (k0 + 1) % n]
    ell_hat = ell0 + _parabolic_offset(left_e, mid_e, right_e)
    k_hat = k0 + _parabolic_offset(left_k, mid_e, right_k)
    d_ell, d_k = _quadratic_peak_offset(mag2_full, ell0, k0)
    if np.isfinite(d_ell) and np.isfinite(d_k):
        ell_hat = ell0 + d_ell
        k_hat = k0 + d_k
    return float(ell_hat), float(k_hat), float(np.sqrt(mid_e))
@dataclass
class RadarEstimate:
    """Physical radar output extracted from one received OTFS frame."""
    range_m: float
    velocity_mps: float
    delay_s: float
    doppler_hz: float
    delay_bins: float
    doppler_bins: float
    peak_magnitude: float
def estimate_radar_parameters(
    rx_dd_grid: ComplexArray,
    tx_pilot_loc: tuple[int, int],
    *,
    config: SimConfig,
    pilot_value: complex | None = None,
    doppler_offset_hz: float = 0.0,
) -> RadarEstimate:
    """Estimate two-way range (m) and relative velocity (m/s) from the DD grid.
    Parameters
    ----------
    rx_dd_grid:
        Received Delay-Doppler matrix Y of shape ``(M, N)``.
    tx_pilot_loc:
        Transmit pilot coordinates ``(ℓ_p, k_p)``.
    config:
        Simulation configuration (resolutions, guards, carrier).
    pilot_value:
        Known complex pilot amplitude.  Defaults to ``config.pilot_amplitude``.
    doppler_offset_hz:
        Known Doppler pre-rotation that was applied before the radar
        receiver, added back *before* converting the residual peak to
        velocity.  Leave at ``0.0`` for the reactive baseline
        (:func:`src.simulation.run_single_trial`).
        Shared one-way ramp (:meth:`HighMobilityChannel.apply_with_precomp`):
        the radar self-echo carries two-way kinematics while the transmitter
        only pre-rotates by the one-way predicted Doppler ``f̂_D``, so the
        measured residual is (report Eq. 19)
            ν_meas = 2 f_D − f̂_D
        rather than the true two-way Doppler ``2 f_D``.  Pass
        ``doppler_offset_hz = f̂_D`` so that
            ν_meas + f̂_D = (2 f_D − f̂_D) + f̂_D = 2 f_D.
        Split branch-matched ramps
        (:meth:`HighMobilityChannel.apply_with_split_precomp`): the radar
        branch is pre-rotated by the full two-way ``2 f̂_D``, so the residual
        is ``2 f_D − 2 f̂_D``.  Pass ``doppler_offset_hz = 2 f̂_D`` or a
        perfect forecast silently zeros the radar's velocity sensitivity.
    """
    if pilot_value is None:
        pilot_value = complex(config.pilot_amplitude, 0.0)
    mf = matched_filter_dd(rx_dd_grid, tx_pilot_loc, pilot_value)
    # Impulse-pilot matched filter peaks at the delay–Doppler *offset*
    # (ℓ_τ, k_ν) near the origin.  Search the TWO-WAY radar support, not
    # the one-way communication CSI window.
    ell_axis = np.arange(0, config.radar_delay_span + 1, dtype=np.int_)
    k_axis = (np.arange(-config.radar_doppler_span, config.radar_doppler_span + 1) % config.N).astype(
        np.int_
    )
    delay_bins, doppler_bins, peak_mag = find_interpolated_peak(mf, ell_axis, k_axis)
    delay_bins = _wrap_half(delay_bins, config.M)
    doppler_bins = _wrap_half(doppler_bins, config.N)
    delay_s = delay_bins * config.delay_resolution_s
    doppler_hz = doppler_bins * config.doppler_resolution_hz + float(doppler_offset_hz)
    return RadarEstimate(
        range_m=two_way_range_m(delay_s),
        velocity_mps=two_way_velocity_mps(doppler_hz, config.carrier_freq_hz),
        delay_s=delay_s,
        doppler_hz=doppler_hz,
        delay_bins=delay_bins,
        doppler_bins=doppler_bins,
        peak_magnitude=peak_mag,
    )
def cancel_pilot_echo(
    y_dd: ComplexArray,
    h_est: ComplexArray,
    pilot_loc: tuple[int, int],
    pilot_value: complex,
) -> ComplexArray:
    """Subtract the reconstructed pilot echo ``h_est ⊛ x_pilot`` from Y.
    The 2-D circular convolution is evaluated with the convolution theorem
    so that the subsequent MMSE equalizer sees an approximately zero-mean
    data-only grid (the boosted radar impulse is removed).
    """
    x_pilot = np.zeros_like(y_dd)
    ell_p, k_p = pilot_loc
    x_pilot[ell_p, k_p] = pilot_value
    y_pilot = ifft2(fft2(h_est) * fft2(x_pilot))
    return (y_dd - y_pilot).astype(np.complex128, copy=False)
def mmse_equalize_2d(
    y_dd: ComplexArray,
    h_est: ComplexArray,
    noise_var: float,
    signal_var: float = 1.0,
    ridge: float = 0.10,
) -> ComplexArray:
    """Localized 2-D MMSE (Wiener) deconvolution of Y = h ⊛ X + W.
    ``H`` is the unnormalized 2-D DFT of the sparse DD spreading estimate.
    The ridge is scaled by mean(|H|^2) so the regularizer is invariant to
    absolute path-loss (physical-watt) amplitude.
    """
    h_f = fft2(h_est)
    y_f = fft2(y_dd)
    h_pow = float(np.mean(np.abs(h_f) ** 2))
    nsr = noise_var / max(signal_var, 1e-18) + max(ridge, 0.0) * max(h_pow, 1e-30)
    x_hat = ifft2(np.conjugate(h_f) / (np.abs(h_f) ** 2 + nsr) * y_f)
    return np.asarray(x_hat, dtype=np.complex128)
def iterative_dd_equalize(
    y_dd: ComplexArray,
    h_est: ComplexArray,
    data_mask: BoolArray,
    noise_var: float,
    config: SimConfig,
    n_iterations: int | None = None,
    signal_var: float = 1.0,
    ridge: float | None = None,
    pilot_loc: tuple[int, int] | None = None,
    pilot_value: complex | None = None,
) -> ComplexArray:
    """Residual-MMSE interference cancellation in the Delay-Doppler domain.
    A cheap turbo-style approximation to message passing:
    1. SIC the known pilot echo (same as the linear equalizer).
    2. Initial 2-D Wiener estimate.
    3. Damped parallel IC: reconstruct ``h ⊛ X_sliced``, cancel a
       fraction ``μ=0.15`` of it, re-equalize, and add the cancelled
       component back.  Full hard-decision IC diverges at ``f_d T ≈ 0.1``.
    4. Shrink the ridge by 0.7 each round, floored at 0.05.
    5. Keep the iterate with the lowest reconstruction residual so the
       loop cannot finish worse than the linear MMSE start.
    """
    n_iter = int(config.equalizer_iterations if n_iterations is None else n_iterations)
    ridge_use = float(config.mmse_ridge if ridge is None else ridge)
    y_eq = y_dd
    if pilot_loc is not None and pilot_value is not None:
        y_eq = cancel_pilot_echo(y_dd, h_est, pilot_loc, pilot_value)
    x_hat = mmse_equalize_2d(
        y_eq, h_est, noise_var, signal_var=signal_var, ridge=ridge_use
    )
    best = x_hat
    mu = 0.15  # partial parallel IC; full cancellation diverges at this Doppler
    def _recon_energy(x_grid: ComplexArray) -> float:
        sliced = np.zeros_like(x_grid)
        sliced[data_mask] = bits_to_qam16(qam16_to_bits(x_grid[data_mask]))
        y_recon = ifft2(fft2(h_est) * fft2(sliced))
        return float(np.mean(np.abs(y_eq - y_recon) ** 2))
    best_e = _recon_energy(x_hat)
    for _ in range(max(n_iter, 0)):
        sliced = np.zeros_like(x_hat)
        sliced[data_mask] = bits_to_qam16(qam16_to_bits(x_hat[data_mask]))
        y_recon = ifft2(fft2(h_est) * fft2(sliced))
        energy = float(np.mean(np.abs(y_eq - y_recon) ** 2))
        if energy < best_e:
            best = x_hat
            best_e = energy
        y_pic = (y_eq - mu * y_recon).astype(np.complex128, copy=False)
        ridge_use = max(ridge_use * 0.7, 0.05)
        x_pic = mmse_equalize_2d(
            y_pic, h_est, noise_var, signal_var=signal_var, ridge=ridge_use
        )
        updated = x_hat.copy()
        updated[data_mask] = x_pic[data_mask] + mu * sliced[data_mask]
        x_hat = updated
    if _recon_energy(x_hat) < best_e:
        best = x_hat
    return np.asarray(best, dtype=np.complex128)
def equalize_and_demodulate(
    rx_dd_grid: ComplexArray,
    h_est: ComplexArray,
    data_mask: BoolArray,
    noise_var: float,
    *,
    config: SimConfig,
    signal_var: float = 1.0,
    rx_tf_grid: ComplexArray | None = None,
    pilot_loc: tuple[int, int] | None = None,
    pilot_value: complex | None = None,
    ridge: float | None = None,
) -> tuple[IntArray, ComplexArray]:
    """Cancel the known pilot echo, then 2-D MMSE-equalize and demap 16-QAM.
    Branches on ``config.use_iterative_equalizer``.  ``ridge`` overrides
    ``config.mmse_ridge`` (used by the adaptive-ridge selector).
    """
    del rx_tf_grid  # equalization is performed in the DD domain
    ridge_use = float(config.mmse_ridge if ridge is None else ridge)
    if config.use_iterative_equalizer:
        x_hat = iterative_dd_equalize(
            rx_dd_grid,
            h_est,
            data_mask,
            noise_var,
            config,
            n_iterations=config.equalizer_iterations,
            signal_var=signal_var,
            ridge=ridge_use,
            pilot_loc=pilot_loc,
            pilot_value=pilot_value,
        )
    else:
        y_eq = rx_dd_grid
        if pilot_loc is not None and pilot_value is not None:
            y_eq = cancel_pilot_echo(rx_dd_grid, h_est, pilot_loc, pilot_value)
        x_hat = mmse_equalize_2d(
            y_eq,
            h_est,
            noise_var,
            signal_var=signal_var,
            ridge=ridge_use,
        )
    bits_hat = qam16_to_bits(x_hat[data_mask])
    return bits_hat, x_hat
def crlb_range_velocity(
    config: SimConfig,
    snr_linear: float,
) -> tuple[float, float]:
    """Cramér-Rao lower bound on range (m) and velocity (m/s) RMSE.
    Single-tone delay / Doppler CRLB (Kay, *Fundamentals of Statistical
    Signal Processing, Vol. I*, Ch. 3), adapted to the OTFS occupied
    bandwidth ``B`` and frame duration ``T``:
        CRLB(delay)   = 6 / ((2π)² SNR B² N)     [s²]
        CRLB(Doppler) = 6 / ((2π)² SNR T² N)     [Hz²]
    Converted to two-way range / velocity with ``R = c τ / 2`` and
    ``v = c ν / (2 f_c)``.  ``snr_linear`` must be the *radar* SNR.
    Returns the square-root bounds (RMSE units) for overlay on Figure 3.
    """
    snr = max(float(snr_linear), 1e-18)
    two_pi_sq = (2.0 * np.pi) ** 2
    n_sym = float(config.N)
    bandwidth = float(config.bandwidth_hz)
    frame_t = float(config.frame_duration_s)
    crlb_delay_s2 = 6.0 / (two_pi_sq * snr * bandwidth ** 2 * n_sym)
    crlb_doppler_hz2 = 6.0 / (two_pi_sq * snr * frame_t ** 2 * n_sym)
    crlb_range_m = (SPEED_OF_LIGHT / 2.0) * np.sqrt(crlb_delay_s2)
    crlb_vel_mps = (
        SPEED_OF_LIGHT / (2.0 * config.carrier_freq_hz)
    ) * np.sqrt(crlb_doppler_hz2)
    return float(crlb_range_m), float(crlb_vel_mps)
````

## File: src/ml_predictor.py
````python
"""Multi-task GRU GPS forecaster and drop-in ``ingest`` / ``predict_horizon`` wrapper.
The network maps a causal history of ``[R, v, sin(azimuth), cos(azimuth), Δv]``
plus an explicit horizon scalar to ``(R, v, sin(azimuth), cos(azimuth))``.
Channel physics is never trained here; the wrapper only emits a
:class:`~src.gps_predictor.PredictionResult`.
CHANGE (performance fix): azimuth used to be a single raw-radian regression
target with a wrapped-Huber loss (``head_az`` -> 1 scalar).  That forces the
network to represent a circular quantity as an unbounded linear output and
implicitly learn the -pi/pi wraparound, which is a well-known failure mode
for periodic regression and is the most likely cause of the large azimuth
error / array-factor collapse seen in the Phase 4 GRU ablation.  Azimuth is
now represented as a 2-D (sin, cos) point on the unit circle in both the
input features and the two output heads (``head_az_sin``, ``head_az_cos``),
trained with plain MSE.  The wrapped angle is reconstructed via ``atan2``
only at the point of use (prediction / evaluation), never inside the loss.
"""
from __future__ import annotations
import json
import os
from collections import deque
from pathlib import Path
from typing import Any
import numpy as np
from numpy.typing import NDArray
from src.gps_predictor import PredictionResult, prediction_from_state, wrap_angle_rad
# --- CHANGED: 5 input features (R, v, sin_az, cos_az, dv).
FEATURE_DIM = 5
# --- CHANGED: 4 regression outputs (R, v, sin_az, cos_az); azimuth itself
#     is reconstructed post-hoc, not learned directly.
TARGET_DIM = 4
HORIZON_REF_S = 0.1
def _torch():
    import torch
    return torch
def _configure_torch_runtime(torch_mod: Any, device: str) -> None:
    """CPU thread caps / matmul settings.  Safe to call more than once."""
    try:
        torch_mod.set_float32_matmul_precision("high")
    except (AttributeError, RuntimeError):
        pass
    if not str(device).startswith("cuda"):
        n_cpu = min(os.cpu_count() or 4, 8)
        # Intra-op threads for the GRU.  Cap at 8: using every logical core
        # oversubscribed the 2x64 network and the previous run was killed mid-epoch.
        try:
            torch_mod.set_num_threads(max(1, n_cpu))
        except RuntimeError:
            pass
def checkpoint_is_sincos(path: str | Path) -> bool:
    """True if ``path`` is a saved horizon-conditioned sin/cos-azimuth checkpoint."""
    ckpt = Path(path)
    meta_path = ckpt.with_suffix(".json")
    if not ckpt.exists() or not meta_path.exists():
        return False
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return bool(meta.get("horizon_conditioned")) and meta.get("azimuth_encoding") == "sincos"
class MultiTaskGPSPredictor:
    """2-layer GRU (hidden 64) with horizon-conditioned range / vel / sin-az / cos-az heads."""
    def __init__(
        self,
        input_dim: int = FEATURE_DIM,
        hidden_size: int = 64,
        n_layers: int = 2,
        *,
        horizon_ref_s: float = HORIZON_REF_S,
    ) -> None:
        torch = _torch()
        import torch.nn as nn
        self.input_dim = int(input_dim)
        self.hidden_size = int(hidden_size)
        self.n_layers = int(n_layers)
        self.horizon_ref_s = float(horizon_ref_s)
        self.head_in = self.hidden_size + 1
        self.gru = nn.GRU(
            self.input_dim,
            self.hidden_size,
            num_layers=self.n_layers,
            batch_first=True,
        )
        self.head_range = nn.Linear(self.head_in, 1)
        self.head_vel = nn.Linear(self.head_in, 1)
        # --- CHANGED: two linear heads for the unit-circle azimuth encoding
        #     instead of one raw-angle head.
        self.head_az_sin = nn.Linear(self.head_in, 1)
        self.head_az_cos = nn.Linear(self.head_in, 1)
        # Aleatoric log-variance heads: range, velocity, and a single shared
        # azimuth uncertainty (on the circle, not per sin/cos component).
        self.head_logvar = nn.Linear(self.head_in, 3)
        self._module = nn.ModuleDict(
            {
                "gru": self.gru,
                "head_range": self.head_range,
                "head_vel": self.head_vel,
                "head_az_sin": self.head_az_sin,
                "head_az_cos": self.head_az_cos,
                "head_logvar": self.head_logvar,
            }
        )
    def to(self, device: Any) -> "MultiTaskGPSPredictor":
        self._module.to(device)
        return self
    def train(self, mode: bool = True) -> "MultiTaskGPSPredictor":
        self._module.train(mode)
        return self
    def eval(self) -> "MultiTaskGPSPredictor":
        self._module.eval()
        return self
    def parameters(self):
        return self._module.parameters()
    def state_dict(self) -> dict[str, Any]:
        return self._module.state_dict()
    def load_state_dict(self, state: dict[str, Any]) -> None:
        self._module.load_state_dict(state)
    def forward(self, x, horizon_s):
        """``x``: (B, T, 5), ``horizon_s``: (B,) -> means (B, 4), logvars (B, 3).
        ``mean`` columns are ``[range, velocity, sin_az, cos_az]``.
        ``logvar`` columns are ``[range, velocity, azimuth]``.
        """
        torch = _torch()
        out, _h = self.gru(x)
        h_last = out[:, -1, :]
        if not torch.is_tensor(horizon_s):
            horizon_s = torch.as_tensor(horizon_s, dtype=h_last.dtype, device=h_last.device)
        horizon_s = horizon_s.reshape(-1, 1).to(dtype=h_last.dtype, device=h_last.device)
        horizon_s = torch.clamp(horizon_s, min=1e-3, max=1.0)
        h_cond = torch.cat([h_last, horizon_s / self.horizon_ref_s], dim=1)
        mean = torch.cat(
            [
                self.head_range(h_cond),
                self.head_vel(h_cond),
                self.head_az_sin(h_cond),
                self.head_az_cos(h_cond),
            ],
            dim=1,
        )
        logvar = self.head_logvar(h_cond)
        return mean, logvar
def multitask_loss(
    mean,
    logvar,
    target,
    *,
    range_w: float = 1.0,
    vel_w: float = 1.0,
    az_w: float = 1.0,
    unit_norm_w: float = 0.05,
):
    """CHANGED: azimuth loss is now plain MSE on (sin, cos) components instead
    of a wrapped-Huber loss on a raw-angle scalar.  A small unit-norm penalty
    keeps (sin_hat, cos_hat) close to the unit circle so ``atan2`` reconstruction
    stays well-conditioned (a network is not otherwise constrained to output
    sin^2 + cos^2 == 1).
    """
    torch = _torch()
    logvar = torch.clamp(logvar, -8.0, 8.0)
    mse_r = torch.mean((mean[:, 0] - target[:, 0]) ** 2)
    mse_v = torch.mean((mean[:, 1] - target[:, 1]) ** 2)
    sin_hat, cos_hat = mean[:, 2], mean[:, 3]
    sin_t, cos_t = target[:, 2], target[:, 3]
    mse_az = torch.mean((sin_hat - sin_t) ** 2 + (cos_hat - cos_t) ** 2)
    unit_norm_penalty = torch.mean((sin_hat**2 + cos_hat**2 - 1.0) ** 2)
    nll = 0.5 * (
        ((mean[:, 0] - target[:, 0]) ** 2) * torch.exp(-logvar[:, 0])
        + logvar[:, 0]
        + ((mean[:, 1] - target[:, 1]) ** 2) * torch.exp(-logvar[:, 1])
        + logvar[:, 1]
    ).mean()
    nll = torch.nan_to_num(nll, nan=0.0, posinf=0.0, neginf=0.0)
    total = (
        range_w * mse_r
        + vel_w * mse_v
        + az_w * mse_az
        + unit_norm_w * unit_norm_penalty
        + 0.05 * nll
    )
    return total, {
        "mse_range": float(mse_r.item()),
        "mse_vel": float(mse_v.item()),
        "mse_az_sincos": float(mse_az.item()),
        "unit_norm_penalty": float(unit_norm_penalty.item()),
    }
def feature_normalizer(features: NDArray[np.float64]) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Per-channel mean/std over (batch, time).
    NOTE: sin/cos feature columns are already bounded to [-1, 1] and roughly
    zero-mean over a full loop, so normalizing them is harmless but not very
    impactful; range/velocity/dv are the columns that actually need it.
    """
    mu = features.reshape(-1, features.shape[-1]).mean(axis=0)
    sd = features.reshape(-1, features.shape[-1]).std(axis=0)
    sd = np.maximum(sd, 1e-6)
    return mu.astype(np.float64), sd.astype(np.float64)
def apply_normalizer(
    features: NDArray[np.float64],
    mu: NDArray[np.float64],
    sd: NDArray[np.float64],
) -> NDArray[np.float64]:
    return (features - mu) / sd
def train_multitask_gru(
    features: NDArray[np.float64],
    targets: NDArray[np.float64],
    *,
    horizons_s: NDArray[np.float64] | None = None,
    val_features: NDArray[np.float64] | None = None,
    val_targets: NDArray[np.float64] | None = None,
    val_horizons_s: NDArray[np.float64] | None = None,
    epochs: int = 40,
    batch_size: int = 128,
    lr: float = 5e-4,
    hidden_size: int = 64,
    seed: int = 2026,
    device: str | None = None,
    horizon_ref_s: float = HORIZON_REF_S,
    val_max_samples: int = 2048,
) -> tuple[MultiTaskGPSPredictor, dict[str, Any]]:
    """Fit the horizon-conditioned GRU.  Returns model + training meta.
    ``features`` must have last-dim ``FEATURE_DIM`` (5) and ``targets`` must
    have last-dim ``TARGET_DIM`` (4) under the sin/cos azimuth encoding.
    """
    if features.shape[-1] != FEATURE_DIM:
        raise ValueError(
            f"Expected feature width {FEATURE_DIM} (R,v,sin_az,cos_az,dv), "
            f"got {features.shape[-1]}. Rebuild windows with the updated "
            "src.data_generator."
        )
    if targets.shape[-1] != TARGET_DIM:
        raise ValueError(
            f"Expected target width {TARGET_DIM} (R,v,sin_az,cos_az), "
            f"got {targets.shape[-1]}. Rebuild windows with the updated "
            "src.data_generator."
        )
    torch = _torch()
    torch.manual_seed(int(seed))
    np.random.seed(int(seed))
    mu, sd = feature_normalizer(features)
    x = apply_normalizer(features, mu, sd)
    y = np.asarray(targets, dtype=np.float64)
    if horizons_s is None:
        h = np.full(x.shape[0], horizon_ref_s, dtype=np.float64)
    else:
        h = np.asarray(horizons_s, dtype=np.float64)
    finite = np.isfinite(x).all(axis=(1, 2)) & np.isfinite(y).all(axis=1) & np.isfinite(h)
    if not bool(finite.all()):
        x, y, h = x[finite], y[finite], h[finite]
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    _configure_torch_runtime(torch, device)
    # One host->device copy for the whole set; per-batch ``torch.tensor(...)``
    # was the dominant overhead on CPU (previous 25-epoch runs took hours).
    x_t = torch.from_numpy(np.ascontiguousarray(x, dtype=np.float32)).to(device)
    y_t = torch.from_numpy(np.ascontiguousarray(y, dtype=np.float32)).to(device)
    h_t = torch.from_numpy(np.ascontiguousarray(h, dtype=np.float32)).to(device)
    model = MultiTaskGPSPredictor(hidden_size=hidden_size, horizon_ref_s=horizon_ref_s).to(device)
    model.train(True)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    n = int(x_t.shape[0])
    bs = max(int(batch_size), 1)
    history: list[dict[str, float]] = []
    xv = yv = hv = None
    if val_features is not None and val_targets is not None and val_features.size:
        n_val = min(int(val_features.shape[0]), max(int(val_max_samples), 1))
        xv = torch.from_numpy(
            np.ascontiguousarray(apply_normalizer(val_features[:n_val], mu, sd), dtype=np.float32)
        ).to(device)
        yv = torch.from_numpy(np.ascontiguousarray(val_targets[:n_val], dtype=np.float32)).to(device)
        if val_horizons_s is None:
            hv = torch.full((xv.shape[0],), horizon_ref_s, dtype=torch.float32, device=device)
        else:
            hv = torch.from_numpy(
                np.ascontiguousarray(val_horizons_s[:n_val], dtype=np.float32)
            ).to(device)
    for epoch in range(int(epochs)):
        perm_np = np.random.permutation(n)
        epoch_loss = 0.0
        n_batches = 0
        for start in range(0, n, bs):
            sl = perm_np[start : start + bs]
            mean, logvar = model.forward(x_t[sl], h_t[sl])
            loss, _parts = multitask_loss(mean, logvar, y_t[sl])
            if not torch.isfinite(loss):
                continue
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            epoch_loss += float(loss.item())
            n_batches += 1
        row = {"epoch": float(epoch + 1), "loss": epoch_loss / max(n_batches, 1)}
        if xv is not None and yv is not None and hv is not None:
            model.eval()
            with torch.inference_mode():
                mean_v, logvar_v = model.forward(xv, hv)
                vloss, parts = multitask_loss(mean_v, logvar_v, yv)
            row["val_loss"] = float(vloss.item())
            row.update({f"val_{k}": v for k, v in parts.items()})
            model.train(True)
        print(
            f"  epoch {int(epoch)+1}/{int(epochs)} loss={row['loss']:.4f}"
            + (f" val={row['val_loss']:.4f}" if "val_loss" in row else ""),
            flush=True,
        )
        history.append(row)
    meta = {
        "feature_mean": mu.tolist(),
        "feature_std": sd.tolist(),
        "hidden_size": hidden_size,
        "n_layers": 2,
        "input_dim": FEATURE_DIM,
        "target_dim": TARGET_DIM,
        "epochs": epochs,
        "history": history,
        "n_train": int(n),
        "horizon_conditioned": True,
        "horizon_ref_s": float(horizon_ref_s),
        # CHANGED: marks checkpoints trained with the new encoding so stale
        # raw-angle checkpoints cannot be silently loaded and misinterpreted.
        "azimuth_encoding": "sincos",
    }
    model.eval()
    return model, meta
def save_checkpoint(
    path: str | Path,
    model: MultiTaskGPSPredictor,
    meta: dict[str, Any],
) -> Path:
    torch = _torch()
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "state_dict": model.state_dict(),
        "meta": meta,
    }
    torch.save(payload, out)
    json_path = out.with_suffix(".json")
    slim = {k: v for k, v in meta.items() if k != "history"}
    slim["final_history"] = meta.get("history", [])[-1:]
    json_path.write_text(json.dumps(slim, indent=2), encoding="utf-8")
    return out
def load_checkpoint(
    path: str | Path,
    *,
    device: str | None = None,
) -> tuple[MultiTaskGPSPredictor, dict[str, Any]]:
    torch = _torch()
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    try:
        payload = torch.load(path, map_location=device, weights_only=False)
    except TypeError:
        payload = torch.load(path, map_location=device)
    meta = payload["meta"]
    if not meta.get("horizon_conditioned", False):
        raise ValueError(
            f"Checkpoint {path} is not horizon-conditioned; retrain with "
            "scripts.train_gps_predictor after the horizon fix."
        )
    # --- CHANGED: refuse to silently load a pre-sincos-fix checkpoint into
    #     the new two-head azimuth architecture (shapes would mismatch on
    #     load_state_dict anyway, but this gives an actionable error).
    if meta.get("azimuth_encoding") != "sincos":
        raise ValueError(
            f"Checkpoint {path} was trained with the old raw-angle azimuth "
            "encoding. Retrain with the updated src.ml_predictor / "
            "src.data_generator (sin/cos azimuth fix) via "
            "scripts.train_gps_predictor."
        )
    model = MultiTaskGPSPredictor(
        input_dim=int(meta.get("input_dim", FEATURE_DIM)),
        hidden_size=int(meta.get("hidden_size", 64)),
        n_layers=int(meta.get("n_layers", 2)),
        horizon_ref_s=float(meta.get("horizon_ref_s", HORIZON_REF_S)),
    ).to(device)
    model.load_state_dict(payload["state_dict"])
    model.eval()
    return model, meta
def evaluate_predictions(
    model: MultiTaskGPSPredictor,
    features: NDArray[np.float64],
    targets: NDArray[np.float64],
    meta: dict[str, Any],
    *,
    horizons_s: NDArray[np.float64] | None = None,
    device: str | None = None,
) -> dict[str, float]:
    torch = _torch()
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    mu = np.asarray(meta["feature_mean"], dtype=np.float64)
    sd = np.asarray(meta["feature_std"], dtype=np.float64)
    href = float(meta.get("horizon_ref_s", HORIZON_REF_S))
    n = int(features.shape[0])
    chunks: list[Any] = []
    batch = 4096
    _configure_torch_runtime(torch, device)
    with torch.inference_mode():
        for start in range(0, n, batch):
            sl = slice(start, min(start + batch, n))
            xb = torch.from_numpy(
                np.ascontiguousarray(apply_normalizer(features[sl], mu, sd), dtype=np.float32)
            ).to(device)
            if horizons_s is None:
                hb = torch.full((xb.shape[0],), href, dtype=torch.float32, device=device)
            else:
                hb = torch.from_numpy(
                    np.ascontiguousarray(horizons_s[sl], dtype=np.float32)
                ).to(device)
            mean, _lv = model.forward(xb, hb)
            chunks.append(mean.detach().cpu().numpy())
    pred = np.concatenate(chunks, axis=0) if chunks else np.zeros((0, TARGET_DIM), dtype=np.float32)
    r_rmse = float(np.sqrt(np.mean((pred[:, 0] - targets[:, 0]) ** 2)))
    v_rmse = float(np.sqrt(np.mean((pred[:, 1] - targets[:, 1]) ** 2)))
    # --- CHANGED: reconstruct wrapped azimuth from predicted/target (sin, cos)
    #     via atan2 before computing the circular RMSE, instead of comparing
    #     raw-angle regression outputs directly.
    az_pred = np.arctan2(pred[:, 2], pred[:, 3])
    az_true = np.arctan2(targets[:, 2], targets[:, 3])
    az_err = np.arctan2(np.sin(az_pred - az_true), np.cos(az_pred - az_true))
    az_rmse_deg = float(np.sqrt(np.mean(az_err**2)) * 180.0 / np.pi)
    return {
        "range_rmse_m": r_rmse,
        "velocity_rmse_mps": v_rmse,
        "azimuth_rmse_deg": az_rmse_deg,
        "n": float(targets.shape[0]),
    }
class MLKinematicPredictor:
    """Drop-in for :class:`~src.gps_predictor.GPSVelocityPredictor` using a trained GRU."""
    def __init__(
        self,
        carrier_hz: float,
        model: MultiTaskGPSPredictor,
        meta: dict[str, Any],
        *,
        history_len: int = 30,
        device: str | None = None,
    ) -> None:
        torch = _torch()
        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
        self.carrier_hz = float(carrier_hz)
        self.model = model.to(device).eval()
        self.meta = meta
        self.device = device
        self.history_len = max(int(history_len), 2)
        self.mu = np.asarray(meta["feature_mean"], dtype=np.float64)
        self.sd = np.asarray(meta["feature_std"], dtype=np.float64)
        self._mu_t = torch.as_tensor(self.mu, dtype=torch.float32, device=device)
        self._sd_t = torch.as_tensor(self.sd, dtype=torch.float32, device=device)
        # --- CHANGED: history tuples now (t, r, v, az) as before -- azimuth is
        #     still stored *raw* here for convenience (fallback/debugging);
        #     it is converted to sin/cos only when building the feature
        #     window fed to the network.
        self.history: deque[tuple[float, float, float, float]] = deque(maxlen=self.history_len)
    @classmethod
    def from_path(
        cls,
        carrier_hz: float,
        path: str | Path,
        *,
        history_len: int = 30,
        device: str | None = None,
    ) -> "MLKinematicPredictor":
        model, meta = load_checkpoint(path, device=device)
        return cls(carrier_hz, model, meta, history_len=history_len, device=device)
    def ingest(
        self,
        timestamp_s: float,
        range_m: float,
        velocity_mps: float,
        azimuth_rad: float | None = None,
    ) -> None:
        az = wrap_angle_rad(0.0 if azimuth_rad is None else azimuth_rad)
        self.history.append((float(timestamp_s), float(range_m), float(velocity_mps), az))
    def _fallback(self, horizon_s: float) -> PredictionResult:
        if not self.history:
            return prediction_from_state(self.carrier_hz, 0.0, 0.0, horizon_s, 0.0)
        _t, r, v, az = self.history[-1]
        return prediction_from_state(
            self.carrier_hz,
            r + v * float(horizon_s),
            v,
            horizon_s,
            az,
        )
    def _window_features(self) -> NDArray[np.float64] | None:
        if len(self.history) < self.history_len:
            return None
        rows = np.asarray(self.history, dtype=np.float64)
        r = rows[:, 1]
        v = rows[:, 2]
        az = rows[:, 3]
        dv = np.empty(self.history_len, dtype=np.float64)
        dv[0] = 0.0
        dv[1:] = np.diff(v)
        # --- CHANGED: azimuth column split into sin/cos to match the
        #     FEATURE_DIM=5 layout the network was trained on.
        return np.stack([r, v, np.sin(az), np.cos(az), dv], axis=1)
    def predict_horizon(self, horizon_s: float) -> PredictionResult:
        feat = self._window_features()
        if feat is None:
            return self._fallback(horizon_s)
        torch = _torch()
        xb = torch.as_tensor(feat, dtype=torch.float32, device=self.device).unsqueeze(0)
        xb = (xb - self._mu_t) / self._sd_t
        hb = torch.as_tensor([float(horizon_s)], dtype=torch.float32, device=self.device)
        with torch.inference_mode():
            mean, logvar = self.model.forward(xb, hb)
        r_hat = float(mean[0, 0].item())
        v_hat = float(mean[0, 1].item())
        sin_hat = float(mean[0, 2].item())
        cos_hat = float(mean[0, 3].item())
        # --- CHANGED: reconstruct the wrapped azimuth from the two learned
        #     unit-circle components instead of reading a raw-angle head.
        az_hat = wrap_angle_rad(float(np.arctan2(sin_hat, cos_hat)))
        lv = logvar[0].detach().cpu().numpy()
        stds = np.sqrt(np.exp(np.clip(lv, -10.0, 10.0)))
        return prediction_from_state(
            self.carrier_hz,
            r_hat,
            v_hat,
            float(horizon_s),
            az_hat,
            azimuth_std_rad=float(stds[2]),
            range_std_m=float(stds[0]),
        )
````

## File: src/ofdm_baseline.py
````python
"""Conventional CP-OFDM communications baseline (no ICI cancellation).
Same M, N, CP, Gray 16-QAM, TDL-D communication link, P_tx, and thermal
noise as the OTFS chain.  Data live on the time-frequency grid directly
(no ISFFT / SFFT).  Comb-type pilots occupy every 4th subcarrier so the
reserved-bin count (~M/4 * N = 4096) matches the OTFS guard region
(~3969 bins).  The receiver is a per-subcarrier one-tap MMSE equalizer
with linear frequency-domain interpolation — deliberately *without* ICI
cancellation, so residual Doppler leakage is the intended impairment.
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from numpy.typing import NDArray
from src.config import SimConfig
from src.otfs_modem import (
    ComplexArray,
    BoolArray,
    IntArray,
    bits_to_qam16,
    heisenberg,
    qam16_to_bits,
    wigner,
)
# Comb stride chosen so M/4 * N ≈ OTFS pilot+guard occupancy.
COMB_STRIDE: int = 4
@dataclass
class OFDMTransmitFrame:
    """One CP-OFDM frame plus the bookkeeping needed at the receiver."""
    bits: IntArray
    tf_grid: ComplexArray
    time_signal: ComplexArray
    data_mask: BoolArray
    pilot_mask: BoolArray
    pilot_subcarriers: NDArray[np.int_]
    n_data_symbols: int
class OFDMModulator:
    """Map 16-QAM onto a TF grid with a comb pilot pattern and emit CP-OFDM."""
    def __init__(self, config: SimConfig) -> None:
        self.cfg = config
        self.pilot_subcarriers = np.arange(0, config.M, COMB_STRIDE, dtype=np.int_)
        self.pilot_mask, self.data_mask = self._build_masks()
    def _build_masks(self) -> tuple[BoolArray, BoolArray]:
        cfg = self.cfg
        pilot_mask = np.zeros((cfg.M, cfg.N), dtype=bool)
        pilot_mask[self.pilot_subcarriers, :] = True
        data_mask = ~pilot_mask
        return pilot_mask, data_mask
    @property
    def n_data_symbols(self) -> int:
        return int(np.count_nonzero(self.data_mask))
    @property
    def n_data_bits(self) -> int:
        return self.n_data_symbols * self.cfg.bits_per_symbol
    def modulate(self, rng: np.random.Generator) -> OFDMTransmitFrame:
        cfg = self.cfg
        bits = rng.integers(0, 2, size=self.n_data_bits, dtype=np.int_)
        data_symbols = bits_to_qam16(bits)
        tf_grid = np.zeros((cfg.M, cfg.N), dtype=np.complex128)
        tf_grid[self.data_mask] = data_symbols
        # Unit-amplitude comb pilots (same average energy as 16-QAM).
        tf_grid[self.pilot_mask] = 1.0 + 0.0j
        time_signal = heisenberg(tf_grid, cfg.cp_len)
        return OFDMTransmitFrame(
            bits=bits,
            tf_grid=tf_grid,
            time_signal=time_signal,
            data_mask=self.data_mask,
            pilot_mask=self.pilot_mask,
            pilot_subcarriers=self.pilot_subcarriers,
            n_data_symbols=self.n_data_symbols,
        )
class OFDMDemodulator:
    def __init__(self, config: SimConfig) -> None:
        self.cfg = config
    def demodulate(self, r: ComplexArray) -> ComplexArray:
        cfg = self.cfg
        return wigner(r, cfg.M, cfg.N, cfg.cp_len)
def equalize_ofdm(
    y_tf: ComplexArray,
    tx: OFDMTransmitFrame,
    noise_var: float,
    ridge: float = 0.05,
) -> IntArray:
    """Per-subcarrier one-tap MMSE with linear interpolation of comb CSI.
    No ICI cancellation: each OFDM symbol is equalized independently.
    """
    m, n = y_tf.shape
    sc_idx = np.arange(m, dtype=np.float64)
    pilots = tx.pilot_subcarriers.astype(np.float64)
    x_hat = np.zeros_like(y_tf)
    nsr = float(noise_var) + max(ridge, 0.0)
    for slot in range(n):
        y_p = y_tf[tx.pilot_subcarriers, slot]
        h_p = y_p  # known pilot = 1
        # Unwrap circular-ish interpolation along frequency: linear in bin index.
        real_i = np.interp(sc_idx, pilots, np.real(h_p))
        imag_i = np.interp(sc_idx, pilots, np.imag(h_p))
        h = real_i + 1j * imag_i
        denom = np.abs(h) ** 2 + nsr
        x_hat[:, slot] = np.conjugate(h) / denom * y_tf[:, slot]
    return qam16_to_bits(x_hat[tx.data_mask])
````

## File: src/otfs_modem.py
````python
"""OTFS modulator and demodulator with embedded ISAC radar pilots.
Mathematical chain (rectangular pulses, reduced-CP OTFS as OFDM in the
time-frequency domain):
    Delay-Doppler X[ℓ, k]
          -- ISFFT -->  Time-Frequency X_tf[m, n]
          -- Heisenberg / OFDM+CP -->  s[q]
          -- Wigner / CP-strip+FFT -->  Y_tf[m, n]
          -- SFFT -->  Delay-Doppler Y[ℓ, k]
Array convention throughout
---------------------------
All DD and TF matrices are shaped ``(M, N)`` =
``(delay or subcarrier, Doppler or time slot)``.
Transforms (unitary / ``norm='ortho'`` FFTs)
--------------------------------------------
Following Hadani / Raviteja, with X_dd[ℓ, k] (delay × Doppler) and
X_tf[m, n] (subcarrier × time slot),
    ISFFT:  X_tf[m, n] = 1/√(MN) Σ_{k,ℓ} X_dd[ℓ, k] exp(j 2π (n k / N − m ℓ / M))
           = IFFT_n { FFT_ℓ { X_dd } }     (FFT along delay, IFFT along Doppler)
    SFFT:   inverse of the ISFFT              (IFFT along frequency, FFT along time)
Heisenberg (rectangular pulse) is one OFDM IFFT per time slot plus a cyclic
prefix of length ``N_cp``.  With this convention the delay-axis FFT of the
ISFFT and the OFDM IFFT cancel, so the time-domain frame is an IFFT of the
DD grid along Doppler — the standard Zak-transform realization of OTFS.
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from numpy.typing import NDArray
from src.config import SimConfig
from src.fec import encode_hamming74, n_info_bits
ComplexArray = NDArray[np.complex128]
RealArray = NDArray[np.float64]
BoolArray = NDArray[np.bool_]
IntArray = NDArray[np.int_]
# Gray-coded 16-QAM PAM-4 alphabets on each quadrature (unit-energy QAM
# after dividing by sqrt(10)). Bit pairs: 00, 01, 11, 10 -> -3, -1, +1, +3.
_PAM4_LEVELS: NDArray[np.float64] = np.array([-3.0, -1.0, 1.0, 3.0], dtype=np.float64)
_PAM4_GRAY_BITS: NDArray[np.int_] = np.array([[0, 0], [0, 1], [1, 1], [1, 0]], dtype=np.int_)
_QAM16_NORM: float = float(np.sqrt(10.0))
def _bits_to_pam4(bits: IntArray) -> RealArray:
    """Map Gray-coded bit pairs of shape (..., 2) onto PAM-4 levels."""
    b0 = bits[..., 0]
    b1 = bits[..., 1]
    idx = (
        (1 - b0) * b1 * 1
        + b0 * b1 * 2
        + b0 * (1 - b1) * 3
    ).astype(np.int_)
    return _PAM4_LEVELS[idx]
def bits_to_qam16(bits: IntArray) -> ComplexArray:
    """Gray-map a length-4K bit vector onto K unit-average-power 16-QAM symbols."""
    if bits.size % 4 != 0:
        raise ValueError("16-QAM mapping requires a bit length that is a multiple of 4.")
    packed = bits.reshape(-1, 4)
    i_comp = _bits_to_pam4(packed[:, 0:2])
    q_comp = _bits_to_pam4(packed[:, 2:4])
    return ((i_comp + 1j * q_comp) / _QAM16_NORM).astype(np.complex128)
def qam16_to_bits(symbols: ComplexArray) -> IntArray:
    """Hard-decision Gray demapper for unit-average-power 16-QAM."""
    i_comp = np.real(symbols) * _QAM16_NORM
    q_comp = np.imag(symbols) * _QAM16_NORM
    def _pam4_to_idx(x: RealArray) -> IntArray:
        idx = np.zeros(x.shape, dtype=np.int_)
        idx[x >= -2.0] = 1
        idx[x >= 0.0] = 2
        idx[x >= 2.0] = 3
        return idx
    i_bits = _PAM4_GRAY_BITS[_pam4_to_idx(i_comp)]
    q_bits = _PAM4_GRAY_BITS[_pam4_to_idx(q_comp)]
    return np.concatenate([i_bits, q_bits], axis=1).reshape(-1)
def isfft(x_dd: ComplexArray) -> ComplexArray:
    """Inverse symplectic finite Fourier transform: DD -> TF.
    Parameters
    ----------
    x_dd:
        Delay-Doppler grid of shape ``(M, N)``.
    Returns
    -------
    x_tf:
        Time-frequency grid of shape ``(M, N)``.
    """
    # FFT over delay (axis 0), IFFT over Doppler (axis 1).
    return np.fft.ifft(np.fft.fft(x_dd, axis=0, norm="ortho"), axis=1, norm="ortho")
def sfft(x_tf: ComplexArray) -> ComplexArray:
    """Symplectic finite Fourier transform: TF -> DD.
    Parameters
    ----------
    x_tf:
        Time-frequency grid of shape ``(M, N)``.
    Returns
    -------
    x_dd:
        Delay-Doppler grid of shape ``(M, N)``.
    """
    # IFFT over frequency (axis 0), FFT over time (axis 1).
    return np.fft.fft(np.fft.ifft(x_tf, axis=0, norm="ortho"), axis=1, norm="ortho")
def heisenberg(x_tf: ComplexArray, cp_len: int) -> ComplexArray:
    """Heisenberg transform (rectangular pulse): TF grid -> time-domain waveform.
    Each of the N columns is OFDM-modulated (unitary IFFT) and a cyclic prefix
    of ``cp_len`` samples is prepended.
    Parameters
    ----------
    x_tf:
        Time-frequency grid of shape ``(M, N)``.
    cp_len:
        Cyclic prefix length in samples.
    Returns
    -------
    s:
        Concatenated time-domain frame of length ``N * (M + cp_len)``.
    """
    m, n_slots = x_tf.shape
    time_frame = np.fft.ifft(x_tf, axis=0, norm="ortho")  # (M, N)
    if cp_len < 0:
        raise ValueError("cp_len must be non-negative.")
    if cp_len == 0:
        return np.ascontiguousarray(time_frame.reshape(m * n_slots, order="F"))
    cp = time_frame[-cp_len:, :]
    ofdm_with_cp = np.vstack([cp, time_frame])  # (M + cp_len, N)
    return np.ascontiguousarray(ofdm_with_cp.reshape((m + cp_len) * n_slots, order="F"))
def wigner(r: ComplexArray, n_delay: int, n_doppler: int, cp_len: int) -> ComplexArray:
    """Wigner transform (rectangular pulse): time-domain waveform -> TF grid.
    Parameters
    ----------
    r:
        Received time-domain frame of length ``N * (M + cp_len)``.
    n_delay, n_doppler:
        OTFS grid dimensions M, N.
    cp_len:
        Cyclic prefix length that was prepended at the transmitter.
    Returns
    -------
    y_tf:
        Time-frequency grid of shape ``(M, N)``.
    """
    samples_per_slot = n_delay + cp_len
    expected = n_doppler * samples_per_slot
    if r.size != expected:
        raise ValueError(f"Received vector length {r.size} != N*(M+CP) = {expected}.")
    frame = r.reshape((samples_per_slot, n_doppler), order="F")
    useful = frame[cp_len:, :] if cp_len > 0 else frame
    return np.fft.fft(useful, axis=0, norm="ortho")
@dataclass
class TransmitFrame:
    """One OTFS ISAC frame and the bookkeeping needed at the receiver."""
    bits: IntArray
    data_symbols: ComplexArray
    dd_grid: ComplexArray
    time_signal: ComplexArray
    data_mask: BoolArray
    pilot_mask: BoolArray
    guard_mask: BoolArray
    pilot_loc: tuple[int, int]
    pilot_value: complex
class OTFSModulator:
    """Build a Delay-Doppler ISAC grid and emit a time-domain OTFS waveform."""
    def __init__(self, config: SimConfig) -> None:
        self.cfg = config
        self.data_mask, self.pilot_mask, self.guard_mask = self._build_masks()
    def _build_masks(self) -> tuple[BoolArray, BoolArray, BoolArray]:
        """Allocate pilot, zero guard, and data regions on the M x N DD grid."""
        cfg = self.cfg
        m, n = cfg.M, cfg.N
        ell_p, k_p = cfg.pilot_loc
        gd, gk = cfg.delay_guard, cfg.doppler_guard
        delay_idx = np.arange(m)[:, None]
        doppler_idx = np.arange(n)[None, :]
        d_delay = np.minimum(np.abs(delay_idx - ell_p), m - np.abs(delay_idx - ell_p))
        d_doppler = np.minimum(np.abs(doppler_idx - k_p), n - np.abs(doppler_idx - k_p))
        pilot_mask = np.zeros((m, n), dtype=bool)
        pilot_mask[ell_p, k_p] = True
        guard_mask = (d_delay <= gd) & (d_doppler <= gk) & (~pilot_mask)
        data_mask = ~(pilot_mask | guard_mask)
        return data_mask, pilot_mask, guard_mask
    @property
    def n_data_symbols(self) -> int:
        return int(np.count_nonzero(self.data_mask))
    @property
    def n_data_bits(self) -> int:
        return self.n_data_symbols * self.cfg.bits_per_symbol
    def modulate(self, rng: np.random.Generator) -> TransmitFrame:
        """Generate a random 16-QAM OTFS frame with an embedded radar pilot.
        The DD grid is filled as
        * a high-energy impulse at ``(M/2, N/2)``,
        * a surrounding zero-power guard (to protect radar / CSI),
        * independent 16-QAM data on every remaining bin.
        """
        cfg = self.cfg
        n_channel = self.n_data_bits
        if cfg.use_hamming_fec:
            n_info = n_info_bits(n_channel)
            info = rng.integers(0, 2, size=n_info, dtype=np.int_)
            bits_on_air = encode_hamming74(info, n_channel)
            bits_for_ber = info
        else:
            bits_on_air = rng.integers(0, 2, size=n_channel, dtype=np.int_)
            bits_for_ber = bits_on_air
        data_symbols = bits_to_qam16(bits_on_air)
        m, n = cfg.M, cfg.N
        dd_grid = np.zeros((m, n), dtype=np.complex128)
        dd_grid[self.data_mask] = data_symbols
        pilot_value = complex(cfg.pilot_amplitude, 0.0)
        ell_p, k_p = cfg.pilot_loc
        dd_grid[ell_p, k_p] = pilot_value
        x_tf = isfft(dd_grid)
        s = heisenberg(x_tf, cfg.cp_len)
        return TransmitFrame(
            bits=bits_for_ber,
            data_symbols=data_symbols,
            dd_grid=dd_grid,
            time_signal=s,
            data_mask=self.data_mask,
            pilot_mask=self.pilot_mask,
            guard_mask=self.guard_mask,
            pilot_loc=cfg.pilot_loc,
            pilot_value=pilot_value,
        )
class OTFSDemodulator:
    """Recover the Delay-Doppler grid from a time-domain OTFS waveform."""
    def __init__(self, config: SimConfig) -> None:
        self.cfg = config
    def demodulate_pair(self, r: ComplexArray) -> tuple[ComplexArray, ComplexArray]:
        """Return ``(y_dd, y_tf)`` from a received time-domain frame."""
        cfg = self.cfg
        y_tf = wigner(r, cfg.M, cfg.N, cfg.cp_len)
        return sfft(y_tf), y_tf
    def demodulate(self, r: ComplexArray) -> ComplexArray:
        """Wigner transform followed by the symplectic FFT.
        Parameters
        ----------
        r:
            Received time-domain samples of one OTFS frame.
        Returns
        -------
        y_dd:
            Received Delay-Doppler grid of shape ``(M, N)``.
        """
        y_dd, _y_tf = self.demodulate_pair(r)
        return y_dd
def otfs_roundtrip_mse(config: SimConfig, rng: np.random.Generator) -> float:
    """Modulate/demodulate without a channel; return Frobenius MSE of the DD grid."""
    tx = OTFSModulator(config).modulate(rng)
    y_dd = OTFSDemodulator(config).demodulate(tx.time_signal)
    return float(np.mean(np.abs(y_dd - tx.dd_grid) ** 2))
````

## File: src/predictive_simulation.py
````python
"""GPS-predictive DFRC experiments built on top of the existing OTFS simulator."""
from __future__ import annotations
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Literal
import numpy as np
import pandas as pd
from numpy.typing import NDArray
from src.array_factor import ula_power_gain
from src.channel import HighMobilityChannel
from src.config import SimConfig
from src.gps_aggregator import GPSAggregator, build_default_scenario_map, ensure_extracted_gps_dir
from src.gps_predictor import GPSVelocityPredictor, LinearExtrapolationPredictor
from src.otfs_modem import OTFSDemodulator, OTFSModulator
from src.regime_predictor import IMMVelocityPredictor, to_gated_prediction
from src.simulation import run_predictive_trial, run_single_trial
PredictorType = Literal["kalman", "imm", "ml", "linear", "hybrid"]
ControlMode = Literal[
    "reactive_nobeam",
    "reactive_beam_power",
    "pred_doppler",
    "pred_beam_power",
    "unified",
]
CONTROL_MODES: tuple[ControlMode, ...] = (
    "reactive_nobeam",
    "reactive_beam_power",
    "pred_doppler",
    "pred_beam_power",
    "unified",
)
@dataclass
class PredictiveScenarioResult:
    """Per-frame baseline vs proposed metrics over one GPS trajectory."""
    scenario_name: str
    timestamps_s: NDArray[np.float64]
    true_ranges_m: NDArray[np.float64]
    true_velocities_mps: NDArray[np.float64]
    predicted_velocities_mps: NDArray[np.float64]
    predicted_comm_doppler_hz: NDArray[np.float64]
    residual_comm_doppler_hz: NDArray[np.float64]
    baseline_range_rmse_m: float
    proposed_range_rmse_m: float
    baseline_velocity_rmse_mps: float
    proposed_velocity_rmse_mps: float
    prediction_rmse_mps: float
    baseline_comm_snr_db: NDArray[np.float64]
    proposed_comm_snr_db: NDArray[np.float64]
    baseline_radar_snr_db: NDArray[np.float64]
    proposed_radar_snr_db: NDArray[np.float64]
    baseline_range_error_m: NDArray[np.float64]
    proposed_range_error_m: NDArray[np.float64]
    baseline_velocity_error_mps: NDArray[np.float64]
    proposed_velocity_error_mps: NDArray[np.float64]
    blend_weight: NDArray[np.float64] | None = None
@dataclass
class PredictiveSweepResult:
    """BER comparison between baseline and predictive DFRC across SNR."""
    snr_db: NDArray[np.float64]
    baseline_ber: NDArray[np.float64]
    proposed_ber: NDArray[np.float64]
    prediction_rmse_mps: NDArray[np.float64]
    residual_comm_doppler_hz: NDArray[np.float64]
def load_or_build_trajectory(workspace_root: str | Path, scenario_name: str) -> pd.DataFrame:
    """Load an aggregated HDF5 trajectory, or build it from raw GPS text logs."""
    root = Path(workspace_root)
    out_path = root / "data" / f"{scenario_name}_trajectory.h5"
    if out_path.exists():
        return pd.read_hdf(out_path, key="trajectory")
    paths = build_default_scenario_map(root)
    if scenario_name not in paths:
        raise FileNotFoundError(f"Unknown scenario {scenario_name}")
    gps_dir = ensure_extracted_gps_dir(paths[scenario_name], workspace_root=root)
    aggregator = GPSAggregator(root)
    aggregation = aggregator.aggregate_scenario(gps_dir, scenario_name=scenario_name)
    aggregator.save_hdf5(aggregation, out_path)
    return aggregation.frame
def _azimuth_series(frame: pd.DataFrame) -> NDArray[np.float64]:
    if "azimuth_rad" not in frame.columns:
        return np.zeros(len(frame), dtype=np.float64)
    return np.asarray(frame["azimuth_rad"].to_numpy(dtype=np.float64))
def _azimuth_kwargs(frame: pd.DataFrame, i: int) -> dict[str, float]:
    az = _azimuth_series(frame)
    true = float(az[i])
    steer = float(az[max(i - 1, 0)])
    return {"azimuth_true_rad": true, "azimuth_steer_rad": steer}
def _predictor_from_config(config: SimConfig) -> GPSVelocityPredictor:
    return GPSVelocityPredictor(
        carrier_hz=config.carrier_freq_hz,
        process_accel_std_mps2=2.5,
        meas_std_range_m=max(config.range_resolution_m, 1.0),
        meas_std_vel_mps=max(config.velocity_resolution_mps, 0.5),
    )
def _make_predictor(
    config: SimConfig,
    predictor_type: PredictorType,
    *,
    ml_model_path: str | Path | None = None,
):
    if predictor_type == "kalman":
        return _predictor_from_config(config)
    if predictor_type == "imm":
        return IMMVelocityPredictor(carrier_hz=config.carrier_freq_hz)
    if predictor_type == "linear":
        return LinearExtrapolationPredictor(carrier_hz=config.carrier_freq_hz)
    if predictor_type == "ml":
        from src.ml_predictor import MLKinematicPredictor
        path = Path(ml_model_path or config.ml_model_path)
        if not path.is_file():
            alt = Path(__file__).resolve().parent.parent / path
            if alt.is_file():
                path = alt
        return MLKinematicPredictor.from_path(
            config.carrier_freq_hz,
            path,
            history_len=config.history_window_samples,
        )
    if predictor_type == "hybrid":
        from src.hybrid_predictor import HybridKinematicPredictor
        path = Path(ml_model_path or "models/gps_gru_hybrid.pth")
        if not path.is_file():
            alt = Path(__file__).resolve().parent.parent / path
            if alt.is_file():
                path = alt
        return HybridKinematicPredictor.from_path(
            config.carrier_freq_hz,
            path,
            history_len=config.history_window_samples,
        )
    raise ValueError(f"Unknown predictor_type: {predictor_type!r}")
def _ingest_predictor(predictor, timestamp_s: float, range_m: float, velocity_mps: float, azimuth_rad: float) -> None:
    predictor.ingest(timestamp_s, range_m, velocity_mps, azimuth_rad=float(azimuth_rad))
def _pack_forecast(predictor, horizon_s: float, config: SimConfig):
    raw = predictor.predict_horizon(horizon_s)
    if hasattr(raw, "predicted_comm_doppler_std_hz"):
        return to_gated_prediction(raw, doppler_resolution_hz=config.doppler_resolution_hz), raw
    return raw, raw
def _control_policy(
    mode: ControlMode,
    i: int,
    ranges: NDArray[np.float64],
    azimuths: NDArray[np.float64],
    forecast,
    cfg: SimConfig,
    snr_db: float,
) -> tuple[float, float, bool]:
    """Return (steer_rad, p_tx_w, use_doppler_precomp)."""
    lag = max(i - 1, 0)
    r_lag = float(ranges[lag])
    az_lag = float(azimuths[lag])
    r_hat = float(getattr(forecast, "predicted_range_m", r_lag))
    az_hat = float(getattr(forecast, "predicted_azimuth_rad", az_lag))
    if mode == "reactive_nobeam":
        return 0.0, cfg.tx_power_w_for_comm_snr(snr_db, range_m=r_lag), False
    if mode == "reactive_beam_power":
        return az_lag, cfg.tx_power_w_for_comm_snr(snr_db, range_m=r_lag), False
    if mode == "pred_doppler":
        return az_lag, cfg.tx_power_w_for_comm_snr(snr_db, range_m=r_lag), True
    if mode == "pred_beam_power":
        return az_hat, cfg.tx_power_w_for_comm_snr(snr_db, range_m=r_hat), False
    if mode == "unified":
        return az_hat, cfg.tx_power_w_for_comm_snr(snr_db, range_m=r_hat), True
    raise ValueError(f"Unknown control_mode: {mode!r}")
def run_predictive_replay(
    config: SimConfig,
    trajectory: pd.DataFrame,
    *,
    snr_db: float = 20.0,
    max_frames: int = 300,
    precomp_mode: str = "split",
) -> PredictiveScenarioResult:
    """Replay one scenario and compare baseline vs predictive pre-compensation.
    ``precomp_mode`` is forwarded to :func:`src.simulation.run_predictive_trial`
    (``"split"`` -- branch-matched ramps, recommended default after the Eq. 19
    correction; ``"shared"`` -- original single-ramp architecture with the
    analytic radar-side offset correction).
    """
    frame = trajectory.sort_values("timestamp_s").reset_index(drop=True)
    if frame.empty:
        raise ValueError("Trajectory is empty.")
    n_frames = min(int(max_frames), len(frame))
    frame = frame.iloc[:n_frames].reset_index(drop=True)
    timestamps = frame["timestamp_s"].to_numpy(dtype=np.float64)
    true_ranges = frame["distance_m"].to_numpy(dtype=np.float64)
    true_vel = frame["v_rel_mps"].to_numpy(dtype=np.float64)
    az_all = _azimuth_series(frame)
    dt = np.ones(n_frames, dtype=np.float64)
    if n_frames > 1:
        dt[1:] = np.diff(timestamps)
        dt[dt <= 0.0] = max(config.prediction_horizon_s, 1e-3)
    warmup = min(3, n_frames)
    n_eval = n_frames - warmup
    if n_eval <= 0:
        raise ValueError("Trajectory shorter than the causal warmup.")
    baseline_range_error = np.zeros(n_eval, dtype=np.float64)
    proposed_range_error = np.zeros(n_eval, dtype=np.float64)
    baseline_vel_error = np.zeros(n_eval, dtype=np.float64)
    proposed_vel_error = np.zeros(n_eval, dtype=np.float64)
    baseline_comm_snr = np.zeros(n_eval, dtype=np.float64)
    proposed_comm_snr = np.zeros(n_eval, dtype=np.float64)
    baseline_radar_snr = np.zeros(n_eval, dtype=np.float64)
    proposed_radar_snr = np.zeros(n_eval, dtype=np.float64)
    pred_vel = np.zeros(n_eval, dtype=np.float64)
    pred_fd = np.zeros(n_eval, dtype=np.float64)
    residual_fd = np.zeros(n_eval, dtype=np.float64)
    predictor = _predictor_from_config(config)
    modulator = OTFSModulator(config)
    demodulator = OTFSDemodulator(config)
    rng = np.random.default_rng(config.rng_seed)
    for i in range(warmup):
        _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])
    eval_ts = timestamps[warmup:]
    eval_r = true_ranges[warmup:]
    eval_v = true_vel[warmup:]
    for j, i in enumerate(range(warmup, n_frames)):
        cfg_f = replace(
            config,
            target_range_m=float(true_ranges[i]),
            target_velocity_kmh=float(true_vel[i] * 3.6),
        )
        channel = HighMobilityChannel(cfg_f)
        az = _azimuth_kwargs(frame, i)
        base_rec, _tx_b, _y_b = run_single_trial(
            modulator,
            demodulator,
            channel,
            snr_db,
            rng,
            config=cfg_f,
            **az,
        )
        baseline_range_error[j] = base_rec.range_error_m
        baseline_vel_error[j] = base_rec.velocity_error_mps
        baseline_comm_snr[j] = base_rec.comm_snr_db
        baseline_radar_snr[j] = base_rec.radar_snr_db
        horizon_s = max(dt[i], config.prediction_horizon_s)
        prediction = predictor.predict_horizon(horizon_s)
        prop_rec, _tx_p, _y_p = run_predictive_trial(
            modulator,
            demodulator,
            channel,
            snr_db,
            rng,
            prediction,
            config=cfg_f,
            precomp_mode=precomp_mode,
            **az,
        )
        proposed_range_error[j] = prop_rec.range_error_m
        proposed_vel_error[j] = prop_rec.velocity_error_mps
        proposed_comm_snr[j] = prop_rec.comm_snr_db
        proposed_radar_snr[j] = prop_rec.radar_snr_db
        pred_vel[j] = prediction.predicted_velocity_mps
        pred_fd[j] = prediction.predicted_comm_doppler_hz
        residual_fd[j] = prop_rec.residual_comm_doppler_hz
        _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])
    return PredictiveScenarioResult(
        scenario_name=str(frame.attrs.get("scenario_name", "trajectory")),
        timestamps_s=eval_ts,
        true_ranges_m=eval_r,
        true_velocities_mps=eval_v,
        predicted_velocities_mps=pred_vel,
        predicted_comm_doppler_hz=pred_fd,
        residual_comm_doppler_hz=residual_fd,
        baseline_range_rmse_m=float(np.sqrt(np.mean(baseline_range_error ** 2))),
        proposed_range_rmse_m=float(np.sqrt(np.mean(proposed_range_error ** 2))),
        baseline_velocity_rmse_mps=float(np.sqrt(np.mean(baseline_vel_error ** 2))),
        proposed_velocity_rmse_mps=float(np.sqrt(np.mean(proposed_vel_error ** 2))),
        prediction_rmse_mps=float(np.sqrt(np.mean((pred_vel - eval_v) ** 2))),
        baseline_comm_snr_db=baseline_comm_snr,
        proposed_comm_snr_db=proposed_comm_snr,
        baseline_radar_snr_db=baseline_radar_snr,
        proposed_radar_snr_db=proposed_radar_snr,
        baseline_range_error_m=baseline_range_error,
        proposed_range_error_m=proposed_range_error,
        baseline_velocity_error_mps=baseline_vel_error,
        proposed_velocity_error_mps=proposed_vel_error,
    )
def run_predictive_replay_regime_aware(
    config: SimConfig,
    trajectory: pd.DataFrame,
    *,
    snr_db: float = 20.0,
    max_frames: int = 300,
    precomp_mode: str = "split",
) -> PredictiveScenarioResult:
    """Same as :func:`run_predictive_replay`, but the predictor is the
    regime-aware IMM (:class:`src.regime_predictor.IMMVelocityPredictor`)
    with uncertainty-gated blending, instead of the plain constant-velocity
    Kalman filter.
    Returns the same :class:`PredictiveScenarioResult` shape as
    :func:`run_predictive_replay` so downstream plotting code (Figs. 13-15)
    needs no changes.  Per-frame ``blend_weight`` is populated for the
    compensation-confidence diagnostic.
    """
    frame = trajectory.sort_values("timestamp_s").reset_index(drop=True)
    if frame.empty:
        raise ValueError("Trajectory is empty.")
    n_frames = min(int(max_frames), len(frame))
    frame = frame.iloc[:n_frames].reset_index(drop=True)
    timestamps = frame["timestamp_s"].to_numpy(dtype=np.float64)
    true_ranges = frame["distance_m"].to_numpy(dtype=np.float64)
    true_vel = frame["v_rel_mps"].to_numpy(dtype=np.float64)
    az_all = _azimuth_series(frame)
    dt = np.ones(n_frames, dtype=np.float64)
    if n_frames > 1:
        dt[1:] = np.diff(timestamps)
        dt[dt <= 0.0] = max(config.prediction_horizon_s, 1e-3)
    warmup = min(3, n_frames)
    n_eval = n_frames - warmup
    if n_eval <= 0:
        raise ValueError("Trajectory shorter than the causal warmup.")
    baseline_range_error = np.zeros(n_eval, dtype=np.float64)
    proposed_range_error = np.zeros(n_eval, dtype=np.float64)
    baseline_vel_error = np.zeros(n_eval, dtype=np.float64)
    proposed_vel_error = np.zeros(n_eval, dtype=np.float64)
    baseline_comm_snr = np.zeros(n_eval, dtype=np.float64)
    proposed_comm_snr = np.zeros(n_eval, dtype=np.float64)
    baseline_radar_snr = np.zeros(n_eval, dtype=np.float64)
    proposed_radar_snr = np.zeros(n_eval, dtype=np.float64)
    pred_vel = np.zeros(n_eval, dtype=np.float64)
    pred_fd = np.zeros(n_eval, dtype=np.float64)
    residual_fd = np.zeros(n_eval, dtype=np.float64)
    blend_weight = np.zeros(n_eval, dtype=np.float64)
    predictor = IMMVelocityPredictor(carrier_hz=config.carrier_freq_hz)
    modulator = OTFSModulator(config)
    demodulator = OTFSDemodulator(config)
    rng = np.random.default_rng(config.rng_seed)
    for i in range(warmup):
        _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])
    eval_ts = timestamps[warmup:]
    eval_r = true_ranges[warmup:]
    eval_v = true_vel[warmup:]
    for j, i in enumerate(range(warmup, n_frames)):
        cfg_f = replace(
            config,
            target_range_m=float(true_ranges[i]),
            target_velocity_kmh=float(true_vel[i] * 3.6),
        )
        channel = HighMobilityChannel(cfg_f)
        az = _azimuth_kwargs(frame, i)
        base_rec, _tx_b, _y_b = run_single_trial(
            modulator, demodulator, channel, snr_db, rng, config=cfg_f, **az
        )
        baseline_range_error[j] = base_rec.range_error_m
        baseline_vel_error[j] = base_rec.velocity_error_mps
        baseline_comm_snr[j] = base_rec.comm_snr_db
        baseline_radar_snr[j] = base_rec.radar_snr_db
        horizon_s = max(dt[i], config.prediction_horizon_s)
        imm_result = predictor.predict_horizon(horizon_s)
        gated = to_gated_prediction(
            imm_result, doppler_resolution_hz=cfg_f.doppler_resolution_hz
        )
        prop_rec, _tx_p, _y_p = run_predictive_trial(
            modulator,
            demodulator,
            channel,
            snr_db,
            rng,
            gated,
            config=cfg_f,
            precomp_mode=precomp_mode,
            **az,
        )
        proposed_range_error[j] = prop_rec.range_error_m
        proposed_vel_error[j] = prop_rec.velocity_error_mps
        proposed_comm_snr[j] = prop_rec.comm_snr_db
        proposed_radar_snr[j] = prop_rec.radar_snr_db
        pred_vel[j] = imm_result.predicted_velocity_mps
        pred_fd[j] = gated.predicted_comm_doppler_hz
        residual_fd[j] = prop_rec.residual_comm_doppler_hz
        blend_weight[j] = gated.blend_weight
        _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])
    return PredictiveScenarioResult(
        scenario_name=str(frame.attrs.get("scenario_name", "trajectory")) + "_regime_aware",
        timestamps_s=eval_ts,
        true_ranges_m=eval_r,
        true_velocities_mps=eval_v,
        predicted_velocities_mps=pred_vel,
        predicted_comm_doppler_hz=pred_fd,
        residual_comm_doppler_hz=residual_fd,
        baseline_range_rmse_m=float(np.sqrt(np.mean(baseline_range_error ** 2))),
        proposed_range_rmse_m=float(np.sqrt(np.mean(proposed_range_error ** 2))),
        baseline_velocity_rmse_mps=float(np.sqrt(np.mean(baseline_vel_error ** 2))),
        proposed_velocity_rmse_mps=float(np.sqrt(np.mean(proposed_vel_error ** 2))),
        prediction_rmse_mps=float(np.sqrt(np.mean((pred_vel - eval_v) ** 2))),
        baseline_comm_snr_db=baseline_comm_snr,
        proposed_comm_snr_db=proposed_comm_snr,
        baseline_radar_snr_db=baseline_radar_snr,
        proposed_radar_snr_db=proposed_radar_snr,
        baseline_range_error_m=baseline_range_error,
        proposed_range_error_m=proposed_range_error,
        baseline_velocity_error_mps=baseline_vel_error,
        proposed_velocity_error_mps=proposed_vel_error,
        blend_weight=blend_weight,
    )
def run_predictive_ber_sweep(
    config: SimConfig,
    trajectory: pd.DataFrame,
    *,
    max_frames: int = 120,
    precomp_mode: str = "split",
) -> PredictiveSweepResult:
    """Compare baseline and proposed BER using a trajectory-driven velocity prior.
    ``precomp_mode`` is forwarded to :func:`src.simulation.run_predictive_trial`.
    """
    frame = trajectory.sort_values("timestamp_s").reset_index(drop=True)
    if frame.empty:
        raise ValueError("Trajectory is empty.")
    n_frames = min(int(max_frames), len(frame))
    frame = frame.iloc[:n_frames].reset_index(drop=True)
    timestamps = frame["timestamp_s"].to_numpy(dtype=np.float64)
    true_ranges = frame["distance_m"].to_numpy(dtype=np.float64)
    true_vel = frame["v_rel_mps"].to_numpy(dtype=np.float64)
    az_all = _azimuth_series(frame)
    dt = np.ones(n_frames, dtype=np.float64)
    if n_frames > 1:
        dt[1:] = np.diff(timestamps)
        dt[dt <= 0.0] = max(config.prediction_horizon_s, 1e-3)
    warmup = min(3, n_frames)
    n_eval = max(n_frames - warmup, 1)
    snr_values = config.snr_db_values
    baseline_ber = np.zeros_like(snr_values, dtype=np.float64)
    proposed_ber = np.zeros_like(snr_values, dtype=np.float64)
    prediction_rmse = np.zeros_like(snr_values, dtype=np.float64)
    residual_fd = np.zeros_like(snr_values, dtype=np.float64)
    modulator = OTFSModulator(config)
    demodulator = OTFSDemodulator(config)
    for i_snr, snr_db in enumerate(snr_values):
        rng = np.random.default_rng(config.rng_seed + i_snr)
        predictor = _predictor_from_config(config)
        for i in range(warmup):
            _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])
        n_err_base = 0
        n_err_prop = 0
        n_bits = 0
        pred_err_acc = 0.0
        resid_acc = 0.0
        for i in range(warmup, n_frames):
            cfg_f = replace(
                config,
                target_range_m=float(true_ranges[i]),
                target_velocity_kmh=float(true_vel[i] * 3.6),
            )
            channel = HighMobilityChannel(cfg_f)
            az = _azimuth_kwargs(frame, i)
            rec_base, _tx_b, _ = run_single_trial(
                modulator,
                demodulator,
                channel,
                float(snr_db),
                rng,
                config=cfg_f,
                **az,
            )
            prediction = predictor.predict_horizon(max(dt[i], config.prediction_horizon_s))
            rec_prop, _tx_p, _ = run_predictive_trial(
                modulator,
                demodulator,
                channel,
                float(snr_db),
                rng,
                prediction,
                config=cfg_f,
                precomp_mode=precomp_mode,
                **az,
            )
            n_err_base += rec_base.n_bit_errors
            n_err_prop += rec_prop.n_bit_errors
            n_bits += rec_base.n_bits
            pred_err_acc += (prediction.predicted_velocity_mps - true_vel[i]) ** 2
            resid_acc += rec_prop.residual_comm_doppler_hz ** 2
            _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])
        baseline_ber[i_snr] = n_err_base / max(n_bits, 1)
        proposed_ber[i_snr] = n_err_prop / max(n_bits, 1)
        prediction_rmse[i_snr] = float(np.sqrt(pred_err_acc / n_eval))
        residual_fd[i_snr] = float(np.sqrt(resid_acc / n_eval))
    return PredictiveSweepResult(
        snr_db=snr_values,
        baseline_ber=baseline_ber,
        proposed_ber=proposed_ber,
        prediction_rmse_mps=prediction_rmse,
        residual_comm_doppler_hz=residual_fd,
    )
@dataclass
class ControlReplayResult:
    """One control-mode replay (Phase 4 ablation)."""
    control_mode: str
    predictor_type: str
    scenario_name: str
    timestamps_s: NDArray[np.float64]
    true_ranges_m: NDArray[np.float64]
    true_velocities_mps: NDArray[np.float64]
    true_azimuth_rad: NDArray[np.float64]
    predicted_ranges_m: NDArray[np.float64]
    predicted_velocities_mps: NDArray[np.float64]
    predicted_azimuth_rad: NDArray[np.float64]
    steer_azimuth_rad: NDArray[np.float64]
    lag1_azimuth_rad: NDArray[np.float64]
    ula_power_one_way: NDArray[np.float64]
    ula_power_lag1: NDArray[np.float64]
    comm_snr_db: NDArray[np.float64]
    radar_snr_db: NDArray[np.float64]
    range_error_m: NDArray[np.float64]
    velocity_error_mps: NDArray[np.float64]
    n_bit_errors: int
    n_bits: int
    ber: float
    range_rmse_m: float
    velocity_rmse_mps: float
    azimuth_rmse_deg: float
    mean_af_db: float
    frame_bit_errors: NDArray[np.int64] | None = None
    frame_n_bits: NDArray[np.int64] | None = None
def bootstrap_metric_ci(
    values: NDArray[np.float64],
    *,
    n_boot: int = 2000,
    seed: int = 2026,
    alpha: float = 0.05,
    reducer: str = "rmse",
) -> tuple[float, float, float]:
    """Bootstrap 95% CI for RMSE / mean of a 1-D error array.
    Returns ``(point, lo, hi)``.
    """
    x = np.asarray(values, dtype=np.float64).reshape(-1)
    if x.size == 0:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    def _reduce(sample: NDArray[np.float64]) -> float:
        if reducer == "mean":
            return float(np.mean(sample))
        if reducer == "mean_db":
            return float(np.mean(10.0 * np.log10(np.maximum(sample, 1e-12))))
        return float(np.sqrt(np.mean(sample ** 2)))
    point = _reduce(x)
    boots = np.empty(int(n_boot), dtype=np.float64)
    n = x.size
    for i in range(int(n_boot)):
        sample = x[rng.integers(0, n, size=n)]
        boots[i] = _reduce(sample)
    lo = float(np.quantile(boots, alpha / 2.0))
    hi = float(np.quantile(boots, 1.0 - alpha / 2.0))
    return point, lo, hi
def bootstrap_control_cis(
    rec: ControlReplayResult,
    *,
    n_boot: int = 2000,
    seed: int = 2026,
) -> dict[str, tuple[float, float, float]]:
    """Bootstrap CIs for range RMSE, azimuth RMSE, mean AF, and frame BER."""
    az_err = np.arctan2(
        np.sin(rec.predicted_azimuth_rad - rec.true_azimuth_rad),
        np.cos(rec.predicted_azimuth_rad - rec.true_azimuth_rad),
    )
    out = {
        "range_rmse_m": bootstrap_metric_ci(rec.range_error_m, n_boot=n_boot, seed=seed, reducer="rmse"),
        "azimuth_rmse_deg": bootstrap_metric_ci(
            az_err * 180.0 / np.pi, n_boot=n_boot, seed=seed + 1, reducer="rmse"
        ),
        "mean_af_db": bootstrap_metric_ci(
            rec.ula_power_one_way, n_boot=n_boot, seed=seed + 2, reducer="mean_db"
        ),
    }
    if rec.frame_bit_errors is not None and rec.frame_n_bits is not None:
        fe = np.asarray(rec.frame_bit_errors, dtype=np.float64)
        fb = np.asarray(rec.frame_n_bits, dtype=np.float64)
        frame_ber = fe / np.maximum(fb, 1.0)
        out["ber"] = bootstrap_metric_ci(frame_ber, n_boot=n_boot, seed=seed + 3, reducer="mean")
    else:
        out["ber"] = (rec.ber, float("nan"), float("nan"))
    return out
@dataclass
class ControlSweepResult:
    """BER vs SNR for one control mode."""
    control_mode: str
    snr_db: NDArray[np.float64]
    ber: NDArray[np.float64]
    range_rmse_m: NDArray[np.float64]
def run_control_replay(
    config: SimConfig,
    trajectory: pd.DataFrame,
    *,
    control_mode: ControlMode,
    predictor_type: PredictorType = "ml",
    snr_db: float = 20.0,
    max_frames: int = 220,
    precomp_mode: str = "split",
    ml_model_path: str | Path | None = None,
) -> ControlReplayResult:
    """Causal replay of one TX-control policy. Channel geometry is always truth."""
    frame = trajectory.sort_values("timestamp_s").reset_index(drop=True)
    if frame.empty:
        raise ValueError("Trajectory is empty.")
    n_frames = min(int(max_frames), len(frame))
    frame = frame.iloc[:n_frames].reset_index(drop=True)
    timestamps = frame["timestamp_s"].to_numpy(dtype=np.float64)
    true_ranges = frame["distance_m"].to_numpy(dtype=np.float64)
    true_vel = frame["v_rel_mps"].to_numpy(dtype=np.float64)
    az_all = _azimuth_series(frame)
    dt = np.ones(n_frames, dtype=np.float64)
    if n_frames > 1:
        dt[1:] = np.diff(timestamps)
        dt[dt <= 0.0] = max(config.prediction_horizon_s, 1e-3)
    if predictor_type in ("ml", "hybrid"):
        warmup = min(max(int(config.history_window_samples), 3), n_frames - 1)
    else:
        warmup = min(3, n_frames - 1)
    n_eval = n_frames - warmup
    if n_eval <= 0:
        raise ValueError("Trajectory shorter than the causal warmup.")
    predictor = _make_predictor(config, predictor_type, ml_model_path=ml_model_path)
    modulator = OTFSModulator(config)
    demodulator = OTFSDemodulator(config)
    rng = np.random.default_rng(config.rng_seed)
    for i in range(warmup):
        _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])
    pred_r = np.zeros(n_eval, dtype=np.float64)
    pred_v = np.zeros(n_eval, dtype=np.float64)
    pred_az = np.zeros(n_eval, dtype=np.float64)
    steer_az = np.zeros(n_eval, dtype=np.float64)
    lag1_az = np.zeros(n_eval, dtype=np.float64)
    af_used = np.zeros(n_eval, dtype=np.float64)
    af_lag1 = np.zeros(n_eval, dtype=np.float64)
    comm_snr = np.zeros(n_eval, dtype=np.float64)
    radar_snr = np.zeros(n_eval, dtype=np.float64)
    range_err = np.zeros(n_eval, dtype=np.float64)
    vel_err = np.zeros(n_eval, dtype=np.float64)
    frame_errs = np.zeros(n_eval, dtype=np.int64)
    frame_bits = np.zeros(n_eval, dtype=np.int64)
    n_err = 0
    n_bits = 0
    for j, i in enumerate(range(warmup, n_frames)):
        cfg_f = replace(
            config,
            target_range_m=float(true_ranges[i]),
            target_velocity_kmh=float(true_vel[i] * 3.6),
        )
        channel = HighMobilityChannel(cfg_f)
        horizon_s = max(dt[i], config.prediction_horizon_s)
        forecast, raw = _pack_forecast(predictor, horizon_s, cfg_f)
        steer, p_tx, use_doppler = _control_policy(
            control_mode, i, true_ranges, az_all, forecast, cfg_f, snr_db
        )
        az_true = float(az_all[i])
        if use_doppler:
            rec, _tx, _y = run_predictive_trial(
                modulator,
                demodulator,
                channel,
                snr_db,
                rng,
                forecast,
                config=cfg_f,
                p_tx_w=p_tx,
                precomp_mode=precomp_mode,
                azimuth_true_rad=az_true,
                azimuth_steer_rad=steer,
            )
        else:
            rec, _tx, _y = run_single_trial(
                modulator,
                demodulator,
                channel,
                snr_db,
                rng,
                config=cfg_f,
                p_tx_w=p_tx,
                azimuth_true_rad=az_true,
                azimuth_steer_rad=steer,
            )
        pred_r[j] = float(getattr(raw, "predicted_range_m", getattr(forecast, "predicted_range_m", 0.0)))
        pred_v[j] = float(getattr(raw, "predicted_velocity_mps", forecast.predicted_velocity_mps))
        pred_az[j] = float(getattr(forecast, "predicted_azimuth_rad", 0.0))
        steer_az[j] = steer
        lag1_az[j] = float(az_all[max(i - 1, 0)])
        af_used[j] = ula_power_gain(
            az_true, steer, n_elements=cfg_f.n_array_elements, d_over_lambda=cfg_f.element_spacing_lambda
        )
        af_lag1[j] = ula_power_gain(
            az_true,
            lag1_az[j],
            n_elements=cfg_f.n_array_elements,
            d_over_lambda=cfg_f.element_spacing_lambda,
        )
        comm_snr[j] = rec.comm_snr_db
        radar_snr[j] = rec.radar_snr_db
        range_err[j] = rec.range_error_m
        vel_err[j] = rec.velocity_error_mps
        frame_errs[j] = int(rec.n_bit_errors)
        frame_bits[j] = int(rec.n_bits)
        n_err += rec.n_bit_errors
        n_bits += rec.n_bits
        _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])
    az_err = np.arctan2(
        np.sin(pred_az - az_all[warmup:]),
        np.cos(pred_az - az_all[warmup:]),
    )
    af_db = 10.0 * np.log10(np.maximum(af_used, 1e-12))
    return ControlReplayResult(
        control_mode=control_mode,
        predictor_type=predictor_type,
        scenario_name=str(frame.attrs.get("scenario_name", "trajectory")),
        timestamps_s=timestamps[warmup:],
        true_ranges_m=true_ranges[warmup:],
        true_velocities_mps=true_vel[warmup:],
        true_azimuth_rad=az_all[warmup:],
        predicted_ranges_m=pred_r,
        predicted_velocities_mps=pred_v,
        predicted_azimuth_rad=pred_az,
        steer_azimuth_rad=steer_az,
        lag1_azimuth_rad=lag1_az,
        ula_power_one_way=af_used,
        ula_power_lag1=af_lag1,
        comm_snr_db=comm_snr,
        radar_snr_db=radar_snr,
        range_error_m=range_err,
        velocity_error_mps=vel_err,
        n_bit_errors=int(n_err),
        n_bits=int(n_bits),
        ber=float(n_err / max(n_bits, 1)),
        range_rmse_m=float(np.sqrt(np.mean(range_err ** 2))),
        velocity_rmse_mps=float(np.sqrt(np.mean(vel_err ** 2))),
        azimuth_rmse_deg=float(np.sqrt(np.mean(az_err ** 2)) * 180.0 / np.pi),
        mean_af_db=float(np.mean(af_db)),
        frame_bit_errors=frame_errs,
        frame_n_bits=frame_bits,
    )
def run_control_ber_sweep(
    config: SimConfig,
    trajectory: pd.DataFrame,
    *,
    control_mode: ControlMode,
    predictor_type: PredictorType = "ml",
    max_frames: int = 80,
    precomp_mode: str = "split",
    ml_model_path: str | Path | None = None,
) -> ControlSweepResult:
    """SNR sweep for one control mode on a GPS trajectory."""
    snr_values = config.snr_db_values
    ber = np.zeros_like(snr_values, dtype=np.float64)
    rmse = np.zeros_like(snr_values, dtype=np.float64)
    for i_snr, snr_db in enumerate(snr_values):
        rec = run_control_replay(
            config,
            trajectory,
            control_mode=control_mode,
            predictor_type=predictor_type,
            snr_db=float(snr_db),
            max_frames=max_frames,
            precomp_mode=precomp_mode,
            ml_model_path=ml_model_path,
        )
        ber[i_snr] = rec.ber
        rmse[i_snr] = rec.range_rmse_m
    return ControlSweepResult(control_mode=control_mode, snr_db=snr_values, ber=ber, range_rmse_m=rmse)
````

## File: src/regime_predictor.py
````python
"""Regime-aware, uncertainty-gated GPS-predictive Doppler compensation.
This module is the "basic ML, no deep learning" novelty layer discussed for
the paper. It replaces the single constant-velocity (CV) Kalman predictor in
``src/gps_predictor.py`` with two additions, both classical estimation /
classical ML:
1. :class:`MobilityRegimeClassifier` -- a Gaussian Mixture Model over short-
   horizon GPS kinematic features (acceleration, jerk, heading-rate) that
   softly classifies the current driving regime (cruise / accelerate-or-
   brake / turning). This directly targets the limitation the technical
   report names for Fig. 15 ("excursions coincide with acceleration changes
   the constant-velocity model cannot see").
2. :class:`IMMVelocityPredictor` -- a two-model Interacting Multiple Model
   filter (constant-velocity + constant-acceleration, both expressed in a
   shared [range, velocity, acceleration] state so their estimates can be
   properly mixed) that forecasts v_rel with an explicit posterior
   uncertainty, instead of the single point estimate the original
   ``GPSVelocityPredictor`` provides.
3. :func:`uncertainty_gated_doppler` -- blends the IMM's predicted Doppler
   with the *reactive* fallback (zero pre-compensation) in proportion to
   the forecast's confidence, so that a low-confidence prediction backs off
   toward the reactive baseline instead of applying a potentially wrong
   full-strength pre-compensation ramp. This gives the system a defensible
   "no worse than baseline in the low-confidence limit" property.
Nothing here requires a neural network; both the GMM and the IMM are
textbook classical estimation / classical ML tools.
"""
from __future__ import annotations
from collections import deque
from dataclasses import dataclass
import numpy as np
from numpy.typing import NDArray
from src.config import SPEED_OF_LIGHT
RealArray = NDArray[np.float64]
REGIME_NAMES: tuple[str, ...] = ("cruise", "accel_or_brake", "turning")
# --------------------------------------------------------------------------
# 1. Mobility-regime classifier (Gaussian Mixture Model)
# --------------------------------------------------------------------------
@dataclass
class RegimeFeatures:
    """Short-horizon kinematic features derived from a GPS history window."""
    acceleration_mps2: float
    jerk_mps3: float
    heading_rate_radps: float
def features_from_history(
    timestamps_s: RealArray,
    velocities_mps: RealArray,
    headings_rad: RealArray | None = None,
) -> RegimeFeatures:
    """Finite-difference (accel, jerk, heading-rate) from a short GPS window.
    Expects >=3 samples (>=4 for a well-conditioned jerk estimate); shorter
    windows fall back to zero for the higher-order terms rather than raising,
    since the classifier only needs a soft regime estimate, not an exact one.
    """
    t = np.asarray(timestamps_s, dtype=np.float64)
    v = np.asarray(velocities_mps, dtype=np.float64)
    if t.size < 2:
        return RegimeFeatures(0.0, 0.0, 0.0)
    dt = np.diff(t)
    dt[dt <= 0.0] = 1e-3
    accel = np.diff(v) / dt
    a_now = float(accel[-1]) if accel.size else 0.0
    jerk_now = 0.0
    if accel.size >= 2:
        dt_a = dt[1:] if dt.size == accel.size else dt[-accel.size + 1 :]
        jerk = np.diff(accel) / dt[-accel.size + 1 :] if accel.size >= 2 else np.array([0.0])
        jerk_now = float(jerk[-1]) if jerk.size else 0.0
    heading_rate = 0.0
    if headings_rad is not None:
        h = np.asarray(headings_rad, dtype=np.float64)
        if h.size >= 2:
            dh = np.diff(np.unwrap(h))
            heading_rate = float(dh[-1] / dt[-1])
    return RegimeFeatures(acceleration_mps2=a_now, jerk_mps3=jerk_now, heading_rate_radps=heading_rate)
class MobilityRegimeClassifier:
    """Soft {cruise, accelerate/brake, turning} classifier via a 3-component GMM.
    Unsupervised: fit once on a pool of (acceleration, jerk, heading-rate)
    triples pooled across the available GPS traces (e.g. both DeepSense
    scenarios), then used online per-frame via :meth:`predict_proba`.
    Components are sorted at fit time so index 0 is always the
    lowest-|acceleration| cluster ("cruise"), making the resulting labels
    stable and interpretable without needing ground-truth regime labels.
    """
    def __init__(self, n_regimes: int = 3, random_state: int = 2026) -> None:
        self.n_regimes = int(n_regimes)
        self.random_state = int(random_state)
        self._gmm = None
        self._order: np.ndarray | None = None  # maps sorted index -> raw component index
        self._mean: RealArray | None = None
        self._std: RealArray | None = None
    def fit(self, features: list[RegimeFeatures]) -> "MobilityRegimeClassifier":
        from sklearn.mixture import GaussianMixture
        x = np.array(
            [[f.acceleration_mps2, f.jerk_mps3, f.heading_rate_radps] for f in features],
            dtype=np.float64,
        )
        self._mean = x.mean(axis=0)
        self._std = x.std(axis=0)
        self._std[self._std < 1e-6] = 1.0
        x_norm = (x - self._mean) / self._std
        gmm = GaussianMixture(
            n_components=self.n_regimes, covariance_type="full", random_state=self.random_state, n_init=4
        )
        gmm.fit(x_norm)
        # Order components by mean |acceleration| (normalized units) ascending,
        # so component 0 is always the calmest ("cruise") regardless of the
        # arbitrary label GaussianMixture assigned during fitting.
        accel_energy = np.abs(gmm.means_[:, 0])
        order = np.argsort(accel_energy)
        self._gmm = gmm
        self._order = order
        return self
    def predict_proba(self, features: RegimeFeatures) -> RealArray:
        """Soft regime membership, ordered [cruise, accel_or_brake, turning].
        Returns a uniform distribution (maximum uncertainty) if unfit, so
        callers never crash on a missing calibration step -- they simply get
        no regime information yet.
        """
        if self._gmm is None or self._order is None or self._mean is None or self._std is None:
            return np.full(self.n_regimes, 1.0 / self.n_regimes, dtype=np.float64)
        x = np.array(
            [[features.acceleration_mps2, features.jerk_mps3, features.heading_rate_radps]],
            dtype=np.float64,
        )
        x_norm = (x - self._mean) / self._std
        proba_raw = self._gmm.predict_proba(x_norm)[0]
        return proba_raw[self._order]
    def predict_regime(self, features: RegimeFeatures) -> str:
        proba = self.predict_proba(features)
        idx = int(np.argmax(proba))
        return REGIME_NAMES[min(idx, len(REGIME_NAMES) - 1)]
# --------------------------------------------------------------------------
# 2. Two-model Interacting Multiple Model (IMM) velocity predictor
# --------------------------------------------------------------------------
def _cv_transition(dt: float) -> RealArray:
    return np.array([[1.0, dt, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 0.0]], dtype=np.float64)
def _ca_transition(dt: float) -> RealArray:
    return np.array(
        [[1.0, dt, 0.5 * dt * dt], [0.0, 1.0, dt], [0.0, 0.0, 1.0]], dtype=np.float64
    )
class IMMVelocityPredictor:
    """Two-model (CV, CA) Interacting Multiple Model filter over [R, v, a].
    Both sub-models share the same 3-D state ``[range, velocity,
    acceleration]`` so mixing between them (the step that distinguishes a
    real IMM from just running two independent filters and picking one) is
    a plain linear combination, no state-space projection needed.
    * Model 0 ("CV"): acceleration held at (noisy) zero -- matches the
      original ``GPSVelocityPredictor``.
    * Model 1 ("CA"): acceleration free-running with its own process noise
      -- tracks braking/accelerating events the CV model cannot see.
    The mode-transition matrix ``Pi`` controls how "sticky" each regime is;
    defaults favor staying in the current mode (0.92 self-transition), which
    is the standard choice absent scenario-specific tuning data.
    """
    def __init__(
        self,
        carrier_hz: float,
        *,
        meas_std_range_m: float = 1.5,
        meas_std_vel_mps: float = 1.5,
        process_accel_std_cv_mps2: float = 0.5,
        process_accel_std_ca_mps2: float = 3.5,
        process_jerk_std_ca_mps3: float = 4.0,
        mode_transition: RealArray | None = None,
    ) -> None:
        self.carrier_hz = float(carrier_hz)
        self.meas_std_range_m = float(meas_std_range_m)
        self.meas_std_vel_mps = float(meas_std_vel_mps)
        self.sigma_a_cv = float(process_accel_std_cv_mps2)
        self.sigma_a_ca = float(process_accel_std_ca_mps2)
        self.sigma_j_ca = float(process_jerk_std_ca_mps3)
        self.Pi = (
            np.array([[0.92, 0.08], [0.08, 0.92]], dtype=np.float64)
            if mode_transition is None
            else np.asarray(mode_transition, dtype=np.float64)
        )
        self.H = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]], dtype=np.float64)
        self.R = np.diag([meas_std_range_m**2, meas_std_vel_mps**2]).astype(np.float64)
        self.x = [np.zeros(3, dtype=np.float64), np.zeros(3, dtype=np.float64)]
        self.P = [np.diag([100.0, 100.0, 25.0]).astype(np.float64) for _ in range(2)]
        self.mu = np.array([0.5, 0.5], dtype=np.float64)
        self.initialized = False
        self.last_azimuth_rad: float = 0.0
    # -- process noise -----------------------------------------------------
    def _process_noise(self, dt: float, model: int) -> RealArray:
        dt = max(dt, 1e-6)
        if model == 0:  # CV: small acceleration noise only, standard CV Q
            q = self.sigma_a_cv**2
            dt2, dt3, dt4 = dt * dt, dt**3, dt**4
            Q = np.zeros((3, 3), dtype=np.float64)
            Q[:2, :2] = q * np.array([[dt4 / 4.0, dt3 / 2.0], [dt3 / 2.0, dt2]])
            Q[2, 2] = 1e-4  # acceleration state pinned near zero
            return Q
        # CA: jerk-driven process noise on acceleration, standard CA Q
        q = self.sigma_j_ca**2
        dt2, dt3, dt4, dt5 = dt * dt, dt**3, dt**4, dt**5
        return q * np.array(
            [
                [dt5 / 20.0, dt4 / 8.0, dt3 / 6.0],
                [dt4 / 8.0, dt3 / 3.0, dt2 / 2.0],
                [dt3 / 6.0, dt2 / 2.0, dt],
            ],
            dtype=np.float64,
        )
    def _transition(self, dt: float, model: int) -> RealArray:
        return _cv_transition(dt) if model == 0 else _ca_transition(dt)
    def _kf_predict(self, x: RealArray, P: RealArray, dt: float, model: int) -> tuple[RealArray, RealArray]:
        F = self._transition(dt, model)
        Q = self._process_noise(dt, model)
        return F @ x, F @ P @ F.T + Q
    def _kf_update(
        self, x_pred: RealArray, P_pred: RealArray, z: RealArray
    ) -> tuple[RealArray, RealArray, float]:
        y = z - self.H @ x_pred
        S = self.H @ P_pred @ self.H.T + self.R
        K = P_pred @ self.H.T @ np.linalg.inv(S)
        x_upd = x_pred + K @ y
        I = np.eye(3, dtype=np.float64)
        P_upd = (I - K @ self.H) @ P_pred @ (I - K @ self.H).T + K @ self.R @ K.T
        # Gaussian innovation likelihood, for the IMM mode-probability update.
        sign, logdet = np.linalg.slogdet(2.0 * np.pi * S)
        likelihood = float(np.exp(-0.5 * (y @ np.linalg.inv(S) @ y + logdet))) if sign > 0 else 1e-300
        return x_upd, P_upd, max(likelihood, 1e-300)
    def ingest(
        self,
        timestamp_s: float,
        range_m: float,
        velocity_mps: float,
        dt_hint: float | None = None,
        azimuth_rad: float | None = None,
    ) -> None:
        """Standard IMM cycle: mix -> predict+update each model -> reweight."""
        if azimuth_rad is not None:
            from src.gps_predictor import wrap_angle_rad
            self.last_azimuth_rad = wrap_angle_rad(azimuth_rad)
        z = np.array([float(range_m), float(velocity_mps)], dtype=np.float64)
        if not self.initialized:
            self.x = [z[0], z[1], 0.0], [z[0], z[1], 0.0]
            self.x = [np.array(s, dtype=np.float64) for s in self.x]
            self.P = [
                np.diag([self.meas_std_range_m**2 * 25.0, self.meas_std_vel_mps**2 * 25.0, 25.0]).astype(np.float64)
                for _ in range(2)
            ]
            self.mu = np.array([0.5, 0.5], dtype=np.float64)
            self._last_t = float(timestamp_s)
            self.initialized = True
            return
        dt = float(dt_hint) if dt_hint is not None else float(timestamp_s) - self._last_t
        dt = max(dt, 1e-6)
        self._last_t = float(timestamp_s)
        # --- Mixing (the step a "poor man's IMM" skips) -------------------
        c_bar = self.Pi.T @ self.mu  # normalizing constants per model j
        c_bar = np.clip(c_bar, 1e-300, None)
        mix_weights = (self.Pi * self.mu[:, None]) / c_bar[None, :]  # mix_weights[i, j] = P(model i | model j)
        x_mixed = [np.zeros(3, dtype=np.float64) for _ in range(2)]
        for j in range(2):
            for i in range(2):
                x_mixed[j] += mix_weights[i, j] * self.x[i]
        P_mixed = [np.zeros((3, 3), dtype=np.float64) for _ in range(2)]
        for j in range(2):
            for i in range(2):
                diff = self.x[i] - x_mixed[j]
                P_mixed[j] += mix_weights[i, j] * (self.P[i] + np.outer(diff, diff))
        # --- Mode-matched predict + update ---------------------------------
        x_upd, P_upd, likelihoods = [], [], np.zeros(2, dtype=np.float64)
        for j in range(2):
            x_pred, P_pred = self._kf_predict(x_mixed[j], P_mixed[j], dt, j)
            x_j, P_j, lik = self._kf_update(x_pred, P_pred, z)
            x_upd.append(x_j)
            P_upd.append(P_j)
            likelihoods[j] = lik
        # --- Mode probability update ---------------------------------------
        mu_unnorm = c_bar * likelihoods
        total = float(np.sum(mu_unnorm))
        self.mu = mu_unnorm / total if total > 1e-300 else np.array([0.5, 0.5])
        self.x = x_upd
        self.P = P_upd
    def combined_state(self) -> tuple[RealArray, RealArray]:
        """Probability-weighted combined [R, v, a] estimate and covariance."""
        if not self.initialized:
            return np.zeros(3), np.diag([1e6, 1e6, 1e6])
        x_comb = self.mu[0] * self.x[0] + self.mu[1] * self.x[1]
        P_comb = np.zeros((3, 3), dtype=np.float64)
        for j in range(2):
            diff = self.x[j] - x_comb
            P_comb += self.mu[j] * (self.P[j] + np.outer(diff, diff))
        return x_comb, P_comb
    def predict_horizon(self, horizon_s: float) -> "IMMPredictionResult":
        """Forecast the combined state forward by ``horizon_s`` (no measurement update).
        Each mode is propagated independently with its own transition model,
        then re-combined with the *current* mode probabilities -- an
        open-loop forecast, matching how ``GPSVelocityPredictor.predict_horizon``
        is used by ``run_predictive_trial`` (predict-only, never mutates state).
        """
        h = max(float(horizon_s), 1e-6)
        x_fcst, P_fcst = [], []
        for j in range(2):
            xf, Pf = self._kf_predict(self.x[j], self.P[j], h, j)
            x_fcst.append(xf)
            P_fcst.append(Pf)
        x_comb = self.mu[0] * x_fcst[0] + self.mu[1] * x_fcst[1]
        P_comb = np.zeros((3, 3), dtype=np.float64)
        for j in range(2):
            diff = x_fcst[j] - x_comb
            P_comb += self.mu[j] * (P_fcst[j] + np.outer(diff, diff))
        v_hat = float(x_comb[1])
        v_std = float(np.sqrt(max(P_comb[1, 1], 0.0)))
        comm_doppler = self.carrier_hz * v_hat / SPEED_OF_LIGHT
        comm_doppler_std = self.carrier_hz * v_std / SPEED_OF_LIGHT
        return IMMPredictionResult(
            predicted_range_m=float(x_comb[0]),
            predicted_velocity_mps=v_hat,
            predicted_velocity_std_mps=v_std,
            predicted_comm_doppler_hz=comm_doppler,
            predicted_comm_doppler_std_hz=comm_doppler_std,
            predicted_radar_doppler_hz=2.0 * comm_doppler,
            horizon_s=h,
            mode_probabilities=tuple(float(m) for m in self.mu),
            predicted_azimuth_rad=self.last_azimuth_rad,
        )
@dataclass(frozen=True)
class IMMPredictionResult:
    """Like ``gps_predictor.PredictionResult`` but carrying forecast uncertainty
    and the {CV, CA} mode probabilities (interpretable regime confidence)."""
    predicted_range_m: float
    predicted_velocity_mps: float
    predicted_velocity_std_mps: float
    predicted_comm_doppler_hz: float
    predicted_comm_doppler_std_hz: float
    predicted_radar_doppler_hz: float
    horizon_s: float
    mode_probabilities: tuple[float, float]  # (P[CV], P[CA])
    predicted_azimuth_rad: float = 0.0
# --------------------------------------------------------------------------
# 3. Uncertainty-gated blending
# --------------------------------------------------------------------------
def confidence_weight(
    predicted_doppler_std_hz: float,
    *,
    doppler_resolution_hz: float,
    steepness: float = 2.0,
) -> float:
    """Map forecast uncertainty to a blend weight in [0, 1].
    Weight -> 1 (trust the prediction fully) when the forecast std is much
    smaller than one OTFS Doppler bin; weight -> 0 (fall back to the
    reactive baseline, i.e. no pre-compensation) when the forecast std
    approaches or exceeds a bin. A logistic saturating function keeps the
    transition smooth rather than a hard threshold, and bounds the output
    to [0, 1] by construction so the blended ramp can never overshoot a
    pure prediction or undershoot pure reactive.
    """
    ratio = predicted_doppler_std_hz / max(doppler_resolution_hz, 1e-9)
    return float(1.0 / (1.0 + (ratio**steepness)))
@dataclass(frozen=True)
class GatedPrediction:
    """Drop-in replacement for ``gps_predictor.PredictionResult`` carrying the
    *uncertainty-gated* (blended) Doppler that should actually be applied,
    while keeping the raw IMM point estimate and confidence around for
    logging/plots. Exposes exactly the two attributes
    ``run_predictive_trial``/``HighMobilityChannel.apply_with_precomp``
    consume (``predicted_comm_doppler_hz``, ``predicted_velocity_mps``), so
    it can be passed anywhere a ``PredictionResult`` is expected without
    touching ``src/simulation.py`` or ``src/channel.py`` again.
    """
    predicted_comm_doppler_hz: float  # BLENDED value actually applied to the ramp
    predicted_velocity_mps: float  # raw IMM point estimate, for bookkeeping/plots
    raw_predicted_comm_doppler_hz: float
    blend_weight: float
    predicted_velocity_std_mps: float
    mode_probabilities: tuple[float, float]
    predicted_range_m: float = 0.0
    predicted_azimuth_rad: float = 0.0
def to_gated_prediction(
    imm_result: IMMPredictionResult, *, doppler_resolution_hz: float
) -> GatedPrediction:
    """Apply :func:`uncertainty_gated_doppler` and package the result."""
    blended, weight = uncertainty_gated_doppler(
        imm_result, doppler_resolution_hz=doppler_resolution_hz
    )
    return GatedPrediction(
        predicted_comm_doppler_hz=blended,
        predicted_velocity_mps=imm_result.predicted_velocity_mps,
        raw_predicted_comm_doppler_hz=imm_result.predicted_comm_doppler_hz,
        blend_weight=weight,
        predicted_velocity_std_mps=imm_result.predicted_velocity_std_mps,
        mode_probabilities=imm_result.mode_probabilities,
        predicted_range_m=imm_result.predicted_range_m,
        predicted_azimuth_rad=imm_result.predicted_azimuth_rad,
    )
def uncertainty_gated_doppler(
    prediction: IMMPredictionResult, *, doppler_resolution_hz: float
) -> tuple[float, float]:
    """Blend the IMM's predicted one-way Doppler with the reactive baseline (0 Hz).
    Returns ``(blended_comm_doppler_hz, weight)``. ``weight`` is exposed so
    callers can log/plot confidence alongside the applied compensation --
    useful as a diagnostic figure ("compensation strength vs. GPS trace")
    that a fixed constant-velocity Kalman filter cannot produce, since it
    has no notion of its own uncertainty.
    """
    w = confidence_weight(
        prediction.predicted_comm_doppler_std_hz, doppler_resolution_hz=doppler_resolution_hz
    )
    blended = w * prediction.predicted_comm_doppler_hz
    return blended, w
````

## File: src/simulation.py
````python
"""Monte Carlo driver: BER and radar RMSE versus SNR for OTFS-ISAC."""
from __future__ import annotations
import time
from dataclasses import dataclass, field, replace
from typing import Literal
import numpy as np
from numpy.typing import NDArray
from src.adaptive import estimate_doppler_spread, ridge_from_doppler_spread, ridge_from_features
from src.channel import HighMobilityChannel
from src.config import SimConfig
from src.dataset_loader import get_deepsense_kinematics
from src.fec import decode_hamming74
from src.gps_predictor import PredictionResult
from src.isac_estimator import (
    RadarEstimate,
    crlb_range_velocity,
    equalize_and_demodulate,
    estimate_dd_channel,
    estimate_radar_parameters,
)
from src.ofdm_baseline import OFDMDemodulator, OFDMModulator, equalize_ofdm
from src.otfs_modem import ComplexArray, OTFSDemodulator, OTFSModulator, TransmitFrame
from src.tracker import ConstantVelocityKalmanFilter
_bias_calibrator_cache: dict[str, object] = {}
@dataclass
class TrialRecord:
    """Metrics from a single transmitted OTFS frame."""
    ber: float
    n_bit_errors: int
    n_bits: int
    range_error_m: float
    velocity_error_mps: float
    radar: RadarEstimate
    comm_snr_db: float = 0.0
    radar_snr_db: float = 0.0
    blocked: bool = False
    doppler_spread_hz: float = 0.0
    ridge_used: float = 0.0
@dataclass
class SimulationResults:
    """Aggregated Monte Carlo curves plus a representative DD snapshot."""
    snr_db: NDArray[np.float64]
    ber: NDArray[np.float64]
    range_rmse_m: NDArray[np.float64]
    velocity_rmse_mps: NDArray[np.float64]
    n_bits_per_snr: NDArray[np.int_]
    n_trials: int
    snapshot_dd: ComplexArray | None = None
    snapshot_tx: TransmitFrame | None = None
    elapsed_s: float = 0.0
    extra: dict[str, NDArray[np.float64]] = field(default_factory=dict)
    range_mae_m: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(0, dtype=np.float64)
    )
    velocity_mae_mps: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(0, dtype=np.float64)
    )
    range_iqr_m: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(0, dtype=np.float64)
    )
    velocity_iqr_mps: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(0, dtype=np.float64)
    )
    ber_ci_low: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(0, dtype=np.float64)
    )
    ber_ci_high: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(0, dtype=np.float64)
    )
    fraction_blocked: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(0, dtype=np.float64)
    )
@dataclass
class EmpiricalResult:
    """Phase-2 DeepSense replay: raw radar, Kalman track, and per-frame SNRs."""
    true_ranges_m: NDArray[np.float64]
    estimated_ranges_m: NDArray[np.float64]
    tracked_ranges_m: NDArray[np.float64]
    true_velocities_mps: NDArray[np.float64]
    estimated_velocities_mps: NDArray[np.float64]
    tracked_velocities_mps: NDArray[np.float64]
    timestamps_s: NDArray[np.float64]
    comm_snr_db: NDArray[np.float64]
    radar_snr_db: NDArray[np.float64]
    dt_s: NDArray[np.float64]
@dataclass
class PredictiveTrialRecord(TrialRecord):
    """Trial metrics augmented with predictive-Doppler bookkeeping."""
    predicted_comm_doppler_hz: float = 0.0
    true_comm_doppler_hz: float = 0.0
    residual_comm_doppler_hz: float = 0.0
    predicted_velocity_mps: float = 0.0
    true_velocity_mps: float = 0.0
    prediction_error_mps: float = 0.0
def wilson_interval(
    n_errors: float,
    n_bits: float,
    z: float = 1.96,
) -> tuple[float, float]:
    """Wilson score 95% confidence interval for a binomial proportion (BER)."""
    n = max(float(n_bits), 1.0)
    p = float(n_errors) / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = z * np.sqrt((p * (1.0 - p) / n) + z2 / (4.0 * n * n)) / denom
    return float(max(0.0, center - half)), float(min(1.0, center + half))
def _error_stats(errors: NDArray[np.float64]) -> tuple[float, float, float]:
    """Return (RMSE, median abs error, IQR) of a signed error vector."""
    if errors.size == 0:
        return 0.0, 0.0, 0.0
    rmse = float(np.sqrt(np.mean(errors ** 2)))
    mae = float(np.median(np.abs(errors)))
    q75, q25 = np.percentile(errors, [75.0, 25.0])
    return rmse, mae, float(q75 - q25)
def _select_ridge(cfg: SimConfig, fd_rms_hz: float, snr_db: float) -> float:
    """Dispatch to the fixed, polynomial, or learned adaptive-ridge rule."""
    if not cfg.adaptive_ridge:
        return float(cfg.mmse_ridge)
    mode = getattr(cfg, "adaptive_ridge_mode", "polynomial")
    if mode == "learned":
        return ridge_from_features(fd_rms_hz, snr_db, cfg.target_velocity_kmh)
    return ridge_from_doppler_spread(fd_rms_hz)
def _maybe_correct_radar(radar: RadarEstimate, cfg: SimConfig, snr_db: float) -> RadarEstimate:
    """Apply an optional fitted RadarBiasCalibrator if a model path is set."""
    path = getattr(cfg, "radar_bias_model_path", None)
    if not path:
        return radar
    from src.bias_calibration import RadarBiasCalibrator
    cal = _bias_calibrator_cache.get(path)
    if cal is None:
        cal = RadarBiasCalibrator.load(path)
        _bias_calibrator_cache[path] = cal
    if not getattr(cal, "_fitted", False):
        return radar
    return cal.correct(radar, snr_db=float(snr_db))
def run_single_trial(
    modulator: OTFSModulator,
    demodulator: OTFSDemodulator,
    channel: HighMobilityChannel,
    snr_db: float,
    rng: np.random.Generator,
    config: SimConfig | None = None,
    p_tx_w: float | None = None,
    extra_loss_db: float = 0.0,
    azimuth_true_rad: float | None = None,
    azimuth_steer_rad: float | None = None,
) -> tuple[TrialRecord, TransmitFrame, ComplexArray]:
    """One full PHY cycle: modulate, fade both links, estimate, decode.
    Radar processing uses the monostatic self-echo waveform; communication
    CSI / equalization uses the one-way TDL-D waveform.  Both share P_tx.
    """
    cfg = config if config is not None else modulator.cfg
    tx = modulator.modulate(rng)
    r_comm, r_radar, noise_var, realiz = channel.apply(
        tx.time_signal,
        snr_db,
        rng,
        p_tx_w=p_tx_w,
        extra_loss_db=extra_loss_db,
        azimuth_true_rad=azimuth_true_rad,
        azimuth_steer_rad=azimuth_steer_rad,
    )
    y_radar, _ = demodulator.demodulate_pair(r_radar)
    y_comm, y_tf = demodulator.demodulate_pair(r_comm)
    radar = estimate_radar_parameters(
        y_radar,
        tx.pilot_loc,
        config=cfg,
        pilot_value=tx.pilot_value,
    )
    radar = _maybe_correct_radar(radar, cfg, realiz.radar_snr_db)
    h_est = estimate_dd_channel(
        y_comm,
        tx.pilot_loc,
        tx.pilot_value,
        cfg.csi_delay_span,
        cfg.csi_doppler_span,
    )
    fd_rms = estimate_doppler_spread(h_est, cfg)
    ridge = _select_ridge(cfg, fd_rms, snr_db)
    bits_hat, _x_hat = equalize_and_demodulate(
        y_comm,
        h_est,
        tx.data_mask,
        noise_var,
        config=cfg,
        signal_var=1.0,
        rx_tf_grid=y_tf,
        pilot_loc=tx.pilot_loc,
        pilot_value=tx.pilot_value,
        ridge=ridge,
    )
    if cfg.use_hamming_fec:
        bits_hat = decode_hamming74(bits_hat, int(tx.bits.size))
    n_bits = int(tx.bits.size)
    n_err = int(np.count_nonzero(bits_hat != tx.bits))
    true_r, true_v = cfg.target_range_m, cfg.target_velocity_mps
    record = TrialRecord(
        ber=n_err / max(n_bits, 1),
        n_bit_errors=n_err,
        n_bits=n_bits,
        range_error_m=radar.range_m - true_r,
        velocity_error_mps=radar.velocity_mps - true_v,
        radar=radar,
        comm_snr_db=realiz.comm_snr_db,
        radar_snr_db=realiz.radar_snr_db,
        blocked=realiz.blocked,
        doppler_spread_hz=fd_rms,
        ridge_used=ridge,
    )
    return record, tx, y_radar
def run_predictive_trial(
    modulator: OTFSModulator,
    demodulator: OTFSDemodulator,
    channel: HighMobilityChannel,
    snr_db: float,
    rng: np.random.Generator,
    prediction: PredictionResult,
    config: SimConfig | None = None,
    p_tx_w: float | None = None,
    precomp_mode: Literal["shared", "split", "none"] = "split",
    extra_loss_db: float = 0.0,
    azimuth_true_rad: float | None = None,
    azimuth_steer_rad: float | None = None,
) -> tuple[PredictiveTrialRecord, TransmitFrame, ComplexArray]:
    """One PHY cycle with GPS-based Doppler pre-compensation enabled.
    Parameters
    ----------
    precomp_mode:
        ``"split"`` (default, recommended) pre-rotates the comm and radar
        branches by their own true-Doppler multiple (``f̂_D`` and ``2 f̂_D``
        respectively) via :meth:`HighMobilityChannel.apply_with_split_precomp`,
        which nulls both residuals directly when the forecast is accurate.
        The estimator then adds ``2 f̂_D`` back before converting to velocity.
        ``"shared"`` reproduces the original single-ramp architecture
        (:meth:`HighMobilityChannel.apply_with_precomp`) and analytically
        corrects the resulting radar-side mismatch (report Eq. 19) by
        passing ``doppler_offset_hz = f̂_D`` into
        :func:`estimate_radar_parameters`.
        ``"none"`` skips the Doppler ramp (beam/power still follow kwargs).
    """
    cfg = config if config is not None else modulator.cfg
    tx = modulator.modulate(rng)
    if precomp_mode in {"none", "off"}:
        r_comm, r_radar, noise_var, realiz = channel.apply_with_unified_precomp(
            tx.time_signal,
            snr_db,
            rng,
            prediction,
            azimuth_true_rad=azimuth_true_rad,
            azimuth_steer_rad=azimuth_steer_rad,
            precomp_mode="none",
            p_tx_w=p_tx_w,
            extra_loss_db=extra_loss_db,
            p_tx_policy="oracle" if p_tx_w is None else "predicted",
        )
        radar_doppler_offset_hz = 0.0
    elif precomp_mode == "split":
        r_comm, r_radar, noise_var, realiz = channel.apply_with_split_precomp(
            tx.time_signal,
            snr_db,
            rng,
            predicted_comm_doppler_hz=prediction.predicted_comm_doppler_hz,
            p_tx_w=p_tx_w,
            extra_loss_db=extra_loss_db,
            azimuth_true_rad=azimuth_true_rad,
            azimuth_steer_rad=azimuth_steer_rad,
        )
        # Split mode pre-rotates the radar branch by its own ramp
        # (2*f_hat) before fading, so the residual the estimator sees is
        # (2 f_D - 2 f_hat).  Add that known ramp back before converting
        # to velocity, or a perfect forecast zeros the radar reading.
        radar_doppler_offset_hz = 2.0 * float(prediction.predicted_comm_doppler_hz)
    elif precomp_mode == "shared":
        r_comm, r_radar, noise_var, realiz = channel.apply_with_precomp(
            tx.time_signal,
            snr_db,
            rng,
            predicted_comm_doppler_hz=prediction.predicted_comm_doppler_hz,
            p_tx_w=p_tx_w,
            extra_loss_db=extra_loss_db,
            azimuth_true_rad=azimuth_true_rad,
            azimuth_steer_rad=azimuth_steer_rad,
        )
        radar_doppler_offset_hz = float(prediction.predicted_comm_doppler_hz)
    else:
        raise ValueError(f"Unknown precomp_mode: {precomp_mode!r}")
    y_radar, _ = demodulator.demodulate_pair(r_radar)
    y_comm, y_tf = demodulator.demodulate_pair(r_comm)
    radar = estimate_radar_parameters(
        y_radar,
        tx.pilot_loc,
        config=cfg,
        pilot_value=tx.pilot_value,
        doppler_offset_hz=radar_doppler_offset_hz,
    )
    radar = _maybe_correct_radar(radar, cfg, realiz.radar_snr_db)
    h_est = estimate_dd_channel(
        y_comm,
        tx.pilot_loc,
        tx.pilot_value,
        cfg.csi_delay_span,
        cfg.csi_doppler_span,
    )
    fd_rms = estimate_doppler_spread(h_est, cfg)
    ridge = _select_ridge(cfg, fd_rms, snr_db)
    bits_hat, _x_hat = equalize_and_demodulate(
        y_comm,
        h_est,
        tx.data_mask,
        noise_var,
        config=cfg,
        signal_var=1.0,
        rx_tf_grid=y_tf,
        pilot_loc=tx.pilot_loc,
        pilot_value=tx.pilot_value,
        ridge=ridge,
    )
    if cfg.use_hamming_fec:
        bits_hat = decode_hamming74(bits_hat, int(tx.bits.size))
    n_bits = int(tx.bits.size)
    n_err = int(np.count_nonzero(bits_hat != tx.bits))
    true_r, true_v = cfg.target_range_m, cfg.target_velocity_mps
    true_comm_doppler_hz = cfg.one_way_doppler_hz
    residual_comm_doppler_hz = true_comm_doppler_hz - prediction.predicted_comm_doppler_hz
    record = PredictiveTrialRecord(
        ber=n_err / max(n_bits, 1),
        n_bit_errors=n_err,
        n_bits=n_bits,
        range_error_m=radar.range_m - true_r,
        velocity_error_mps=radar.velocity_mps - true_v,
        radar=radar,
        comm_snr_db=realiz.comm_snr_db,
        radar_snr_db=realiz.radar_snr_db,
        blocked=realiz.blocked,
        doppler_spread_hz=fd_rms,
        ridge_used=ridge,
        predicted_comm_doppler_hz=prediction.predicted_comm_doppler_hz,
        true_comm_doppler_hz=true_comm_doppler_hz,
        residual_comm_doppler_hz=residual_comm_doppler_hz,
        predicted_velocity_mps=prediction.predicted_velocity_mps,
        true_velocity_mps=true_v,
        prediction_error_mps=prediction.predicted_velocity_mps - true_v,
    )
    return record, tx, y_radar
def _format_progress(
    snr_db: float,
    trial: int,
    n_trials: int,
    bit_errors: int,
    n_bits: int,
    se_range: float,
    se_vel: float,
    n_done: int,
    comm_snr_db: float = 0.0,
    radar_snr_db: float = 0.0,
) -> str:
    ber = bit_errors / max(n_bits, 1)
    rmse_r = np.sqrt(se_range / max(n_done, 1))
    rmse_v = np.sqrt(se_vel / max(n_done, 1))
    return (
        f"  SNR = {snr_db:+6.1f} dB | iter {trial:3d}/{n_trials:3d} | "
        f"BER = {ber:.3e} | range RMSE = {rmse_r:7.3f} m | "
        f"vel RMSE = {rmse_v:6.3f} m/s | "
        f"comm SNR = {comm_snr_db:+5.1f} dB | radar SNR = {radar_snr_db:+5.1f} dB"
    )
def run_monte_carlo(
    config: SimConfig,
    *,
    verbose: bool = True,
    collect_snapshot: bool = True,
) -> SimulationResults:
    """Sweep SNR and accumulate BER / radar RMSE with robust statistics."""
    snr_values = config.snr_db_values
    n_snr = int(snr_values.size)
    n_trials = int(config.n_monte_carlo)
    ber = np.zeros(n_snr, dtype=np.float64)
    range_rmse = np.zeros(n_snr, dtype=np.float64)
    vel_rmse = np.zeros(n_snr, dtype=np.float64)
    range_mae = np.zeros(n_snr, dtype=np.float64)
    vel_mae = np.zeros(n_snr, dtype=np.float64)
    range_iqr = np.zeros(n_snr, dtype=np.float64)
    vel_iqr = np.zeros(n_snr, dtype=np.float64)
    ber_lo = np.zeros(n_snr, dtype=np.float64)
    ber_hi = np.zeros(n_snr, dtype=np.float64)
    n_bits_per_snr = np.zeros(n_snr, dtype=np.int_)
    frac_blocked = np.zeros(n_snr, dtype=np.float64)
    crlb_r = np.zeros(n_snr, dtype=np.float64)
    crlb_v = np.zeros(n_snr, dtype=np.float64)
    radar_snr_nom = np.zeros(n_snr, dtype=np.float64)
    modulator = OTFSModulator(config)
    demodulator = OTFSDemodulator(config)
    channel = HighMobilityChannel(config)
    rng = np.random.default_rng(config.rng_seed)
    snapshot_dd: ComplexArray | None = None
    snapshot_tx: TransmitFrame | None = None
    heatmap_snr = float(config.heatmap_snr_db)
    log_every = 1 if n_trials <= 40 else max(1, n_trials // 30)
    if verbose:
        print(config.summary())
        print(
            f"\nData payload per frame: {modulator.n_data_symbols} 16-QAM symbols "
            f"({modulator.n_data_bits} bits), "
            f"pilot+guard occupancy "
            f"{config.M * config.N - modulator.n_data_symbols}/{config.M * config.N} bins"
        )
        print(
            f"\nStarting Monte Carlo: {n_trials} frames x {n_snr} SNR points "
            f"= {n_trials * n_snr} OTFS frames\n"
        )
    t0 = time.perf_counter()
    for i_snr, snr_db in enumerate(snr_values):
        bit_errors = 0
        n_bits = 0
        n_blocked = 0
        range_errors = np.zeros(n_trials, dtype=np.float64)
        vel_errors = np.zeros(n_trials, dtype=np.float64)
        se_range = 0.0
        se_vel = 0.0
        for t in range(1, n_trials + 1):
            rec, tx, y_dd = run_single_trial(
                modulator, demodulator, channel, float(snr_db), rng
            )
            bit_errors += rec.n_bit_errors
            n_bits += rec.n_bits
            range_errors[t - 1] = rec.range_error_m
            vel_errors[t - 1] = rec.velocity_error_mps
            se_range += rec.range_error_m ** 2
            se_vel += rec.velocity_error_mps ** 2
            n_blocked += int(rec.blocked)
            if (
                collect_snapshot
                and snapshot_dd is None
                and abs(float(snr_db) - heatmap_snr) < 0.5 * config.snr_db_step
                and t == 1
            ):
                snapshot_dd = y_dd
                snapshot_tx = tx
            if verbose and (t % log_every == 0 or t == n_trials):
                print(
                    _format_progress(
                        float(snr_db),
                        t,
                        n_trials,
                        bit_errors,
                        n_bits,
                        se_range,
                        se_vel,
                        t,
                        rec.comm_snr_db,
                        rec.radar_snr_db,
                    ),
                    flush=True,
                )
        ber[i_snr] = bit_errors / max(n_bits, 1)
        range_rmse[i_snr], range_mae[i_snr], range_iqr[i_snr] = _error_stats(range_errors)
        vel_rmse[i_snr], vel_mae[i_snr], vel_iqr[i_snr] = _error_stats(vel_errors)
        ber_lo[i_snr], ber_hi[i_snr] = wilson_interval(bit_errors, n_bits)
        n_bits_per_snr[i_snr] = n_bits
        frac_blocked[i_snr] = n_blocked / max(n_trials, 1)
        radar_snr_nom[i_snr] = config.radar_snr_db_for_comm_snr(float(snr_db))
        radar_lin = 10.0 ** (radar_snr_nom[i_snr] / 10.0)
        crlb_r[i_snr], crlb_v[i_snr] = crlb_range_velocity(config, radar_lin)
        if verbose:
            print(
                f"  --> SNR {snr_db:+.0f} dB complete: "
                f"BER = {ber[i_snr]:.4e} "
                f"[{ber_lo[i_snr]:.3e}, {ber_hi[i_snr]:.3e}], "
                f"R_RMSE = {range_rmse[i_snr]:.4f} m (MAE {range_mae[i_snr]:.4f}), "
                f"v_RMSE = {vel_rmse[i_snr]:.4f} m/s, "
                f"blocked = {100.0 * frac_blocked[i_snr]:.1f}%\n",
                flush=True,
            )
    elapsed = time.perf_counter() - t0
    if verbose:
        print(f"Monte Carlo finished in {elapsed:.1f} s.")
    return SimulationResults(
        snr_db=snr_values,
        ber=ber,
        range_rmse_m=range_rmse,
        velocity_rmse_mps=vel_rmse,
        n_bits_per_snr=n_bits_per_snr,
        n_trials=n_trials,
        snapshot_dd=snapshot_dd,
        snapshot_tx=snapshot_tx,
        elapsed_s=elapsed,
        extra={
            "radar_snr_db": radar_snr_nom,
            "crlb_range_m": crlb_r,
            "crlb_velocity_mps": crlb_v,
        },
        range_mae_m=range_mae,
        velocity_mae_mps=vel_mae,
        range_iqr_m=range_iqr,
        velocity_iqr_mps=vel_iqr,
        ber_ci_low=ber_lo,
        ber_ci_high=ber_hi,
        fraction_blocked=frac_blocked,
    )
def run_ofdm_monte_carlo(
    config: SimConfig,
    *,
    verbose: bool = True,
) -> SimulationResults:
    """OFDM BER sweep over the *communication* link (same TDL-D / P_tx / noise)."""
    snr_values = config.snr_db_values
    n_snr = int(snr_values.size)
    n_trials = int(config.n_monte_carlo)
    ber = np.zeros(n_snr, dtype=np.float64)
    n_bits_per_snr = np.zeros(n_snr, dtype=np.int_)
    ber_lo = np.zeros(n_snr, dtype=np.float64)
    ber_hi = np.zeros(n_snr, dtype=np.float64)
    modulator = OFDMModulator(config)
    demodulator = OFDMDemodulator(config)
    channel = HighMobilityChannel(config)
    rng = np.random.default_rng(config.rng_seed)
    log_every = 1 if n_trials <= 40 else max(1, n_trials // 30)
    if verbose:
        print(
            f"\nStarting OFDM baseline: {n_trials} frames x {n_snr} SNR points, "
            f"{modulator.n_data_symbols} data / "
            f"{int(np.count_nonzero(modulator.pilot_mask))} comb-pilot bins\n"
        )
    t0 = time.perf_counter()
    for i_snr, snr_db in enumerate(snr_values):
        bit_errors = 0
        n_bits = 0
        for t in range(1, n_trials + 1):
            tx = modulator.modulate(rng)
            r_comm, _r_radar, noise_var, realiz = channel.apply(
                tx.time_signal, float(snr_db), rng
            )
            y_tf = demodulator.demodulate(r_comm)
            bits_hat = equalize_ofdm(y_tf, tx, noise_var)
            n_err = int(np.count_nonzero(bits_hat != tx.bits))
            bit_errors += n_err
            n_bits += int(tx.bits.size)
            if verbose and (t % log_every == 0 or t == n_trials):
                print(
                    f"  OFDM SNR = {float(snr_db):+6.1f} dB | iter {t:3d}/{n_trials:3d} | "
                    f"BER = {bit_errors / max(n_bits, 1):.3e} | "
                    f"comm SNR = {realiz.comm_snr_db:+5.1f} dB",
                    flush=True,
                )
        ber[i_snr] = bit_errors / max(n_bits, 1)
        n_bits_per_snr[i_snr] = n_bits
        ber_lo[i_snr], ber_hi[i_snr] = wilson_interval(bit_errors, n_bits)
        if verbose:
            print(
                f"  --> OFDM SNR {snr_db:+.0f} dB complete: BER = {ber[i_snr]:.4e}\n",
                flush=True,
            )
    elapsed = time.perf_counter() - t0
    if verbose:
        print(f"OFDM Monte Carlo finished in {elapsed:.1f} s.")
    zeros = np.zeros(n_snr, dtype=np.float64)
    return SimulationResults(
        snr_db=snr_values,
        ber=ber,
        range_rmse_m=zeros,
        velocity_rmse_mps=zeros,
        n_bits_per_snr=n_bits_per_snr,
        n_trials=n_trials,
        elapsed_s=elapsed,
        ber_ci_low=ber_lo,
        ber_ci_high=ber_hi,
        range_mae_m=zeros,
        velocity_mae_mps=zeros,
        range_iqr_m=zeros,
        velocity_iqr_mps=zeros,
        fraction_blocked=zeros,
    )
def run_empirical_validation(
    config: SimConfig,
    mat_path: str,
    snr_db: float = 20.0,
    max_frames: int = 500,
    *,
    power_mode: Literal["fixed_snr", "fixed_ptx"] = "fixed_snr",
    meas_std_range_m: float = 5.0,
    meas_std_vel_mps: float = 5.0,
) -> EmpiricalResult:
    """Replay OTFS-ISAC against real-world DeepSense highway trajectories."""
    print("\nStarting Phase 2: Empirical DeepSense Validation...")
    print(f"  power_mode = {power_mode}")
    kin = get_deepsense_kinematics(mat_path)
    n_frames = min(len(kin.ranges_m), max_frames)
    ranges = np.asarray(kin.ranges_m[:n_frames], dtype=np.float64)
    velocities = np.asarray(kin.velocities_mps[:n_frames], dtype=np.float64)
    timestamps = np.asarray(kin.timestamps_s[:n_frames], dtype=np.float64)
    pwr = None if kin.rx_power_lin is None else np.asarray(kin.rx_power_lin[:n_frames], dtype=np.float64)
    az = None if kin.azimuth_rad is None else np.asarray(kin.azimuth_rad[:n_frames], dtype=np.float64)
    extra_loss = np.zeros(n_frames, dtype=np.float64)
    if config.use_measured_beam_power and pwr is not None and np.any(pwr > 0.0):
        med = float(np.median(pwr[pwr > 0.0]))
        extra_loss = -10.0 * np.log10(np.maximum(pwr, 1e-18) / max(med, 1e-18))
        extra_loss = np.clip(extra_loss, -20.0, 40.0)
        print(
            f"  Measured beam power: median {med:.4g} (linear), "
            f"extra-loss span {extra_loss.min():+.1f}..{extra_loss.max():+.1f} dB"
        )
    dt = np.ones(n_frames, dtype=np.float64)
    if n_frames > 1:
        dt[1:] = np.diff(timestamps)
        dt[dt <= 0.0] = 1e-3
    estimated_ranges = np.zeros(n_frames)
    estimated_velocities = np.zeros(n_frames)
    comm_snr = np.zeros(n_frames)
    radar_snr = np.zeros(n_frames)
    probe = replace(config, target_range_m=float(np.max(ranges)))
    cfg_base = replace(config, cp_len_override=probe.cp_len)
    p_tx_w: float | None = None
    if power_mode == "fixed_ptx":
        median_r = float(np.median(ranges))
        cfg_med = replace(cfg_base, target_range_m=median_r)
        p_tx_w = cfg_med.tx_power_w_for_comm_snr(snr_db)
        print(
            f"  Fixed P_tx = {p_tx_w:.3e} W "
            f"(20 dB mean comm SNR at median range {median_r:.1f} m)"
        )
    modulator = OTFSModulator(cfg_base)
    demodulator = OTFSDemodulator(cfg_base)
    rng = np.random.default_rng(config.rng_seed)
    t0 = time.perf_counter()
    for f in range(n_frames):
        cfg_f = replace(
            cfg_base,
            target_range_m=float(ranges[f]),
            target_velocity_kmh=float(velocities[f] * 3.6),
        )
        channel = HighMobilityChannel(cfg_f)
        rec, _tx, _y = run_single_trial(
            modulator,
            demodulator,
            channel,
            snr_db,
            rng,
            config=cfg_f,
            p_tx_w=p_tx_w,
            extra_loss_db=float(extra_loss[f]),
            azimuth_true_rad=None if az is None else float(az[f]),
            azimuth_steer_rad=None if az is None else float(az[max(f - 1, 0)]),
        )
        estimated_ranges[f] = rec.radar.range_m
        estimated_velocities[f] = rec.radar.velocity_mps
        comm_snr[f] = rec.comm_snr_db
        radar_snr[f] = rec.radar_snr_db
        if f % 50 == 0:
            print(
                f"  Frame {f}/{n_frames} | True: {ranges[f]:.1f}m | "
                f"Est: {rec.radar.range_m:.1f}m | "
                f"comm SNR={rec.comm_snr_db:+5.1f} dB | "
                f"radar SNR={rec.radar_snr_db:+5.1f} dB"
            )
    tracker = ConstantVelocityKalmanFilter(
        meas_std_range_m=meas_std_range_m,
        meas_std_vel_mps=meas_std_vel_mps,
        init_range_m=float(estimated_ranges[0]) if n_frames else None,
        init_vel_mps=float(estimated_velocities[0]) if n_frames else None,
    )
    tracked_r, tracked_v = tracker.filter_sequence(
        estimated_ranges, estimated_velocities, dt
    )
    raw_r_rmse = float(np.sqrt(np.mean((estimated_ranges - ranges) ** 2)))
    trk_r_rmse = float(np.sqrt(np.mean((tracked_r - ranges) ** 2)))
    raw_v_rmse = float(np.sqrt(np.mean((estimated_velocities - velocities) ** 2)))
    trk_v_rmse = float(np.sqrt(np.mean((tracked_v - velocities) ** 2)))
    elapsed = time.perf_counter() - t0
    print(f"Empirical validation finished in {elapsed:.1f} s.")
    print(
        f"  Range RMSE vs GPS : raw {raw_r_rmse:.3f} m | Kalman {trk_r_rmse:.3f} m"
    )
    print(
        f"  Velocity RMSE vs GPS : raw {raw_v_rmse:.3f} m/s | Kalman {trk_v_rmse:.3f} m/s"
    )
    return EmpiricalResult(
        true_ranges_m=ranges,
        estimated_ranges_m=estimated_ranges,
        tracked_ranges_m=tracked_r,
        true_velocities_mps=velocities,
        estimated_velocities_mps=estimated_velocities,
        tracked_velocities_mps=tracked_v,
        timestamps_s=timestamps,
        comm_snr_db=comm_snr,
        radar_snr_db=radar_snr,
        dt_s=dt,
    )
````

## File: src/synthetic_trajectory.py
````python
"""Controlled synthetic V2V trajectories for turning-severity ablations.
Real DeepSense traces remain the headline claim.  These tracks let us *choose*
angular rate and brake severity so C2 (lag-1) vs predictive control can be
characterized as a function of dynamics rather than a single drive.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from numpy.typing import NDArray
def _wrap(az: NDArray[np.float64] | float) -> NDArray[np.float64] | float:
    return np.arctan2(np.sin(az), np.cos(az))
def generate_maneuver_trajectory(
    *,
    turn_rate_deg_s: float = 15.0,
    sample_rate_hz: float = 10.0,
    cruise_speed_mps: float = 15.0,
    range0_m: float = 40.0,
    lane_change_duration_s: float = 3.0,
    turn_duration_s: float = 4.0,
    seed: int = 2026,
) -> pd.DataFrame:
    """Cruise -> lane change -> cruise -> intersection turn -> cruise.
    Azimuth advances at ``turn_rate_deg_s`` during maneuver windows (physically
    stepped).  Range uses a **heuristic** radial update
    ``r += v * dt * cos(az) * 0.05 + noise`` — the ``0.05`` scale is *not*
    derived from true two-vehicle geometry; it intentionally under-drives
    range drift so AF/BER vs turn rate remain the scientific claim.
    """
    rng = np.random.default_rng(seed)
    dt = 1.0 / float(sample_rate_hz)
    omega = float(np.deg2rad(turn_rate_deg_s))
    segments = [
        ("cruise", 5.0, 0.0),
        ("lane_change", float(lane_change_duration_s), omega),
        ("cruise", 4.0, 0.0),
        ("turn", float(turn_duration_s), omega),
        ("cruise", 5.0, 0.0),
    ]
    times: list[float] = []
    ranges: list[float] = []
    vels: list[float] = []
    azs: list[float] = []
    t = 0.0
    r = float(range0_m)
    v = float(cruise_speed_mps)
    az = 0.05 * float(rng.standard_normal())
    for _name, dur, rate in segments:
        n = max(int(round(dur / dt)), 1)
        for _ in range(n):
            times.append(t)
            ranges.append(r)
            vels.append(v)
            azs.append(float(_wrap(az)))
            az = float(_wrap(az + rate * dt))
            # Heuristic radial scale (0.05): not true two-vehicle geometry.
            r = max(r + v * dt * np.cos(az) * 0.05 + 0.02 * float(rng.standard_normal()), 8.0)
            v = cruise_speed_mps + 0.3 * float(rng.standard_normal())
            t += dt
    return pd.DataFrame(
        {
            "sample_idx": np.arange(len(times), dtype=np.int64),
            "timestamp_s": np.asarray(times, dtype=np.float64),
            "distance_m": np.asarray(ranges, dtype=np.float64),
            "v_rel_mps": np.asarray(vels, dtype=np.float64),
            "azimuth_rad": np.asarray(azs, dtype=np.float64),
        }
    )
def generate_brake_trajectory(
    *,
    sample_rate_hz: float = 10.0,
    v0_mps: float = 20.0,
    v1_mps: float = 2.0,
    brake_duration_s: float = 2.0,
    range0_m: float = 50.0,
    seed: int = 2026,
) -> pd.DataFrame:
    """Straight-line track with a sudden deceleration (CV assumption break)."""
    rng = np.random.default_rng(seed)
    dt = 1.0 / float(sample_rate_hz)
    pre = 4.0
    post = 4.0
    n_pre = int(round(pre / dt))
    n_brake = max(int(round(brake_duration_s / dt)), 1)
    n_post = int(round(post / dt))
    times: list[float] = []
    ranges: list[float] = []
    vels: list[float] = []
    azs: list[float] = []
    t = 0.0
    r = float(range0_m)
    az = 0.0
    accel = (float(v1_mps) - float(v0_mps)) / max(brake_duration_s, dt)
    v = float(v0_mps)
    for i in range(n_pre + n_brake + n_post):
        times.append(t)
        ranges.append(r)
        vels.append(v)
        azs.append(az)
        if n_pre <= i < n_pre + n_brake:
            v = v + accel * dt
        elif i >= n_pre + n_brake:
            v = float(v1_mps) + 0.1 * float(rng.standard_normal())
        else:
            v = float(v0_mps) + 0.1 * float(rng.standard_normal())
        r = max(r + v * dt, 5.0)
        t += dt
    return pd.DataFrame(
        {
            "sample_idx": np.arange(len(times), dtype=np.int64),
            "timestamp_s": np.asarray(times, dtype=np.float64),
            "distance_m": np.asarray(ranges, dtype=np.float64),
            "v_rel_mps": np.asarray(vels, dtype=np.float64),
            "azimuth_rad": np.asarray(azs, dtype=np.float64),
        }
    )
def azimuth_rate_series(frame: pd.DataFrame) -> NDArray[np.float64]:
    """Absolute azimuth rate (rad/s) from an aggregated trajectory."""
    sorted_frame = frame.sort_values("timestamp_s").reset_index(drop=True)
    t = sorted_frame["timestamp_s"].to_numpy(dtype=np.float64)
    az = sorted_frame["azimuth_rad"].to_numpy(dtype=np.float64)
    if t.size < 2:
        return np.zeros(0, dtype=np.float64)
    dt = np.diff(t)
    dt = np.maximum(dt, 1e-6)
    daz = np.arctan2(np.sin(np.diff(az)), np.cos(np.diff(az)))
    return np.abs(daz / dt).astype(np.float64)
````

## File: src/tracker.py
````python
"""Constant-velocity Kalman tracker for OTFS radar measurements.
State is ``[range, velocity]``.  Both quantities are observed each frame
(the OTFS estimator already returns range and radial velocity), so the
update is a two-measurement fusion.  Process noise is a discrete white-
acceleration model with σ_a ≈ 2.5 m/s² (plausible V2V longitudinal
accel).  Measurement noise is taken from Phase-1 MAE at the operating SNR
        (IQR-like; RMSE outliers no longer inflate $R$).
"""
from __future__ import annotations
import numpy as np
from numpy.typing import NDArray
class ConstantVelocityKalmanFilter:
    """2-state Kalman filter with state ``[range_m, velocity_mps]``."""
    def __init__(
        self,
        meas_std_range_m: float,
        meas_std_vel_mps: float,
        sigma_accel_mps2: float = 2.5,
        init_range_m: float | None = None,
        init_vel_mps: float | None = None,
    ) -> None:
        self.sigma_accel = float(sigma_accel_mps2)
        r_var = max(float(meas_std_range_m) ** 2, 1e-6)
        v_var = max(float(meas_std_vel_mps) ** 2, 1e-6)
        self.R = np.diag([r_var, v_var]).astype(np.float64)
        self.H = np.eye(2, dtype=np.float64)
        self.x = np.zeros(2, dtype=np.float64)
        if init_range_m is not None:
            self.x[0] = float(init_range_m)
        if init_vel_mps is not None:
            self.x[1] = float(init_vel_mps)
        # Large initial covariance so the first update locks to the measurement.
        self.P = np.diag([r_var * 25.0, v_var * 25.0]).astype(np.float64)
        self.initialized = init_range_m is not None
    def _process_noise(self, dt: float) -> NDArray[np.float64]:
        dt = max(float(dt), 1e-6)
        q = self.sigma_accel ** 2
        dt2 = dt * dt
        dt3 = dt2 * dt
        dt4 = dt2 * dt2
        return q * np.array(
            [[dt4 / 4.0, dt3 / 2.0], [dt3 / 2.0, dt2]],
            dtype=np.float64,
        )
    def predict(self, dt: float) -> None:
        dt = max(float(dt), 1e-6)
        f = np.array([[1.0, dt], [0.0, 1.0]], dtype=np.float64)
        self.x = f @ self.x
        self.P = f @ self.P @ f.T + self._process_noise(dt)
    def update(self, range_m: float, velocity_mps: float) -> NDArray[np.float64]:
        z = np.array([float(range_m), float(velocity_mps)], dtype=np.float64)
        if not self.initialized:
            self.x = z.copy()
            self.initialized = True
            return self.x.copy()
        s = self.H @ self.P @ self.H.T + self.R
        k = self.P @ self.H.T @ np.linalg.inv(s)
        innovation = z - self.H @ self.x
        self.x = self.x + k @ innovation
        i_kh = np.eye(2) - k @ self.H
        self.P = i_kh @ self.P @ i_kh.T + k @ self.R @ k.T
        return self.x.copy()
    def filter_sequence(
        self,
        ranges_m: NDArray[np.float64],
        velocities_mps: NDArray[np.float64],
        dt_s: NDArray[np.float64],
    ) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
        """Causal predict/update over a measurement sequence.
        ``dt_s[0]`` is ignored (no predict before the first update);
        ``dt_s[i]`` is the interval from frame i-1 to i.
        """
        n = int(ranges_m.size)
        tracked_r = np.zeros(n, dtype=np.float64)
        tracked_v = np.zeros(n, dtype=np.float64)
        for i in range(n):
            if i > 0:
                self.predict(float(dt_s[i]))
            state = self.update(float(ranges_m[i]), float(velocities_mps[i]))
            tracked_r[i] = state[0]
            tracked_v[i] = state[1]
        return tracked_r, tracked_v
````

## File: verification/verify_fix2.py
````python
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
````

## File: verification/verify_horizon_linear.py
````python
"""Checks for horizon-conditioned GRU and linear CTR baseline."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.gps_predictor import LinearExtrapolationPredictor
from src.ml_predictor import FEATURE_DIM, MultiTaskGPSPredictor
from src.synthetic_trajectory import generate_maneuver_trajectory
def test_linear_tracks_constant_turn() -> None:
    omega = np.deg2rad(15.0)
    dt = 0.1
    pred = LinearExtrapolationPredictor(carrier_hz=28e9, rate_window=5)
    az = 0.0
    r, v = 40.0, 12.0
    for k in range(12):
        pred.ingest(k * dt, r, v, azimuth_rad=az)
        az = float(np.arctan2(np.sin(az + omega * dt), np.cos(az + omega * dt)))
        r += 0.1
    out = pred.predict_horizon(0.2)
    expected = float(np.arctan2(np.sin(az + omega * 0.2), np.cos(az + omega * 0.2)))
    # Last ingested az is one step behind the loop's current az.
    # After loop, last history az = az_before_last_update... Recalculate carefully.
    # Re-simulate expected from predictor history.
    rows = list(pred.history)
    az_last = rows[-1][3]
    expected = float(np.arctan2(np.sin(az_last + omega * 0.2), np.cos(az_last + omega * 0.2)))
    err = abs(
        np.arctan2(
            np.sin(out.predicted_azimuth_rad - expected),
            np.cos(out.predicted_azimuth_rad - expected),
        )
    )
    assert err < np.deg2rad(1.0), f"linear az error {np.rad2deg(err):.2f} deg"
    print(f"linear CTR azimuth track: err={np.rad2deg(err):.3f} deg ok")
def test_gru_horizon_changes_output() -> None:
    import torch
    torch.manual_seed(0)
    model = MultiTaskGPSPredictor(hidden_size=32, n_layers=2)
    model.eval()
    x = torch.randn(2, 30, FEATURE_DIM)
    with torch.no_grad():
        m1, _ = model.forward(x, torch.tensor([0.1, 0.1]))
        m2, _ = model.forward(x, torch.tensor([0.3, 0.3]))
    delta = float((m1 - m2).abs().mean())
    assert delta > 1e-6, "horizon must change GRU head outputs"
    print(f"GRU horizon conditioning: mean abs delta={delta:.4f} ok")
def test_synthetic_maneuver_has_turn_rate() -> None:
    traj = generate_maneuver_trajectory(turn_rate_deg_s=30.0, seed=1)
    assert len(traj) > 50
    az = traj["azimuth_rad"].to_numpy()
    t = traj["timestamp_s"].to_numpy()
    rate = np.abs(np.diff(np.unwrap(az)) / np.diff(t)) * 180.0 / np.pi
    assert np.quantile(rate, 0.9) > 10.0
    print(f"synthetic turn p90 rate={np.quantile(rate, 0.9):.1f} deg/s ok")
def test_scenario_map_includes_37_39() -> None:
    from src.gps_aggregator import build_default_scenario_map
    m = build_default_scenario_map(ROOT)
    assert "scenario37" in m and "scenario39" in m
    print("scenario map 37/39: ok")
def test_single_horizon_window_count() -> None:
    from src.data_generator import DEFAULT_HORIZON_STEPS, N_FEATURES, N_TARGETS, windows_from_arrays
    n = 200
    r = np.linspace(20.0, 40.0, n)
    v = np.full(n, 12.0)
    az = np.linspace(0.0, 0.5, n)
    t = np.arange(n, dtype=np.float64) * 0.1
    x_m, y_m, _, _ = windows_from_arrays(
        r, v, az, window=30, horizon_steps=DEFAULT_HORIZON_STEPS, timestamps_s=t
    )
    x_1, _, _, _ = windows_from_arrays(
        r, v, az, window=30, horizon_steps=(1,), timestamps_s=t
    )
    assert x_1.shape[0] > 0
    assert x_m.shape[-1] == N_FEATURES == 5, x_m.shape
    assert y_m.shape[-1] == N_TARGETS == 4, y_m.shape
    # Multi-horizon emits one sample per H in (1,2,3) per history end.
    ratio = x_m.shape[0] / x_1.shape[0]
    assert 2.5 <= ratio <= 3.5, f"expected ~3x samples, got ratio={ratio:.2f}"
    print(f"single-horizon window count: multi/h1={ratio:.2f} ok")
    # sin^2 + cos^2 = 1 on both features (cols 2,3) and targets (cols 2,3).
    feat_norm = x_m[:, -1, 2] ** 2 + x_m[:, -1, 3] ** 2
    tgt_norm = y_m[:, 2] ** 2 + y_m[:, 3] ** 2
    assert np.allclose(feat_norm, 1.0, atol=1e-6)
    assert np.allclose(tgt_norm, 1.0, atol=1e-6)
    print("sin/cos unit-circle encoding: ok")
if __name__ == "__main__":
    test_linear_tracks_constant_turn()
    test_gru_horizon_changes_output()
    test_synthetic_maneuver_has_turn_rate()
    test_scenario_map_includes_37_39()
    test_single_horizon_window_count()
    print("\nAll horizon/linear checks passed.")
````

## File: verification/verify_imm.py
````python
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
````

## File: verification/verify_replay.py
````python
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
````

## File: verification/verify_review_fixes.py
````python
"""Smoke tests for review follow-ups: FEC, array factor, SI leakage, MAT loader."""
from __future__ import annotations
import sys
from dataclasses import replace
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.array_factor import ula_power_gain
from src.channel import HighMobilityChannel
from src.config import SimConfig
from src.dataset_loader import find_deepsense_mat, get_deepsense_kinematics
from src.fec import decode_hamming74, encode_hamming74, n_info_bits
from src.otfs_modem import OTFSDemodulator, OTFSModulator, otfs_roundtrip_mse
from src.simulation import run_single_trial
def test_hamming() -> None:
    rng = np.random.default_rng(0)
    info = rng.integers(0, 2, size=40)
    coded = encode_hamming74(info, 70)
    # Flip one bit in the first block.
    coded[3] ^= 1
    rec = decode_hamming74(coded, 40)
    assert np.array_equal(rec, info), "Hamming failed to correct a single error"
    print("Hamming (7,4): OK")
def test_array_boresight() -> None:
    g = ula_power_gain(0.3, 0.3, n_elements=8)
    assert abs(g - 1.0) < 1e-9, g
    g_off = ula_power_gain(0.3, 0.0, n_elements=8)
    assert g_off < 1.0, g_off
    print(f"ULA array factor: boresight={g:.3f} off-boresight={g_off:.3f} OK")
def test_si_and_fec_trial() -> None:
    cfg = SimConfig(n_monte_carlo=1, use_hamming_fec=True, si_cancellation_db=40.0)
    rng = np.random.default_rng(1)
    mse = otfs_roundtrip_mse(replace(cfg, use_hamming_fec=False), rng)
    print(f"OTFS round-trip MSE: {mse:.3e}")
    mod = OTFSModulator(cfg)
    dem = OTFSDemodulator(cfg)
    ch = HighMobilityChannel(cfg)
    rec, tx, _ = run_single_trial(mod, dem, ch, 20.0, rng, config=cfg)
    assert tx.bits.size == n_info_bits(mod.n_data_bits)
    print(
        f"Coded trial: n_info={tx.bits.size} BER={rec.ber:.4f} "
        f"radar SNR={rec.radar_snr_db:.1f} dB OK"
    )
def test_mat_loader() -> None:
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    path = find_deepsense_mat(36, root)
    assert path is not None, "scenario36.mat missing from repo"
    kin = get_deepsense_kinematics(path)
    assert kin.ranges_m.size > 100
    assert kin.rx_power_lin is not None
    print(f"MAT loader: {kin.ranges_m.size} frames, pwr median={np.median(kin.rx_power_lin):.4g} OK")
if __name__ == "__main__":
    test_hamming()
    test_array_boresight()
    test_si_and_fec_trial()
    test_mat_loader()
    print("All review-fix smoke tests passed.")
````

## File: verification/verify_unified_precomp.py
````python
"""Sanity checks for unified pre-compensation, causal windows, and replay ingest."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.array_factor import ula_power_gain
from src.channel import HighMobilityChannel
from src.config import SimConfig
from src.data_generator import assert_causal_windows, windows_from_arrays
from src.gps_predictor import GPSVelocityPredictor, prediction_from_state
from src.predictive_simulation import _ingest_predictor
def test_causal_windows() -> None:
    n, w = 80, 30
    t = np.arange(n, dtype=np.float64)
    r = 50.0 + 0.2 * t
    v = np.full(n, 12.0)
    az = 0.05 * t
    x, y, idx, horizons = windows_from_arrays(
        r, v, az, window=w, horizon_steps=(1,), timestamps_s=t
    )
    assert_causal_windows(x, idx, w)
    for k, i in enumerate(idx):
        assert i == w + k
        np.testing.assert_allclose(x[k, -1, 0], r[i - 1])
        np.testing.assert_allclose(y[k, 0], r[i])
        assert i not in range(i - w, i)
        np.testing.assert_allclose(horizons[k], t[i] - t[i - 1], rtol=1e-6)
    x3, y3, idx3, h3 = windows_from_arrays(r, v, az, window=w, horizon_steps=(1, 2, 3), timestamps_s=t)
    assert x3.shape[0] == 3 * (n - w - 3 + 1)
    assert h3.min() > 0.0
    print("causal windows: ok")
def test_ula_genie_and_hpbw() -> None:
    true = 0.2
    assert abs(ula_power_gain(true, true, n_elements=32) - 1.0) < 1e-12
    hpbw = 0.886 / 32.0
    g_hpbw = ula_power_gain(true, true + hpbw, n_elements=32)
    assert g_hpbw < 0.6
    two_end = g_hpbw * g_hpbw
    assert two_end < g_hpbw
    print(f"ULA genie=1, one-HPBW one-way gain={g_hpbw:.3f}, two-end={two_end:.3f}: ok")
def test_forecast_does_not_rewrite_geometry() -> None:
    cfg = SimConfig(target_range_m=40.0, target_velocity_kmh=72.0, use_array_factor=True, n_array_elements=32)
    ch = HighMobilityChannel(cfg)
    rng = np.random.default_rng(0)
    forecast = prediction_from_state(cfg.carrier_freq_hz, 80.0, 5.0, 0.1, azimuth_rad=0.4)
    s = np.ones(64, dtype=np.complex128)
    _r_c, _r_r, _nv, realiz = ch.apply_with_unified_precomp(
        s,
        20.0,
        rng,
        forecast,
        azimuth_true_rad=0.1,
        precomp_mode="none",
        p_tx_policy="predicted",
    )
    assert abs(realiz.radar_delays_samples[0] - cfg.target_delay_s * cfg.sample_rate_hz) < 1e-6
    p_oracle = cfg.tx_power_w_for_comm_snr(20.0)
    p_pred = cfg.tx_power_w_for_comm_snr(20.0, range_m=80.0)
    assert p_pred != p_oracle
    assert abs(realiz.p_tx_w - p_pred) / p_pred < 1e-9
    print("unified apply: true delay, P_tx from forecast range: ok")
def test_replay_predict_before_ingest() -> None:
    class Probe:
        def __init__(self) -> None:
            self.ingested: list[float] = []
            self.predict_seen: list[tuple[float, ...]] = []
        def ingest(self, ts, r, v, azimuth_rad=None) -> None:
            self.ingested.append(float(ts))
        def predict_horizon(self, horizon_s: float):
            self.predict_seen.append(tuple(self.ingested))
            return prediction_from_state(28e9, 1.0, 1.0, horizon_s, 0.0)
    p = Probe()
    ts = np.arange(10, dtype=np.float64)
    warmup = 3
    for i in range(warmup):
        _ingest_predictor(p, ts[i], 10.0, 1.0, 0.0)
    for i in range(warmup, 10):
        p.predict_horizon(0.1)
        assert ts[i] not in p.ingested
        _ingest_predictor(p, ts[i], 10.0, 1.0, 0.0)
    print("replay causality (predict then ingest): ok")
def test_kalman_lag1_azimuth() -> None:
    filt = GPSVelocityPredictor(carrier_hz=28e9)
    filt.ingest(0.0, 40.0, 10.0, azimuth_rad=0.3)
    filt.ingest(0.1, 41.0, 10.0, azimuth_rad=0.35)
    pred = filt.predict_horizon(0.1)
    assert abs(pred.predicted_azimuth_rad - 0.35) < 1e-12
    print("Kalman lag-1 azimuth copy: ok")
if __name__ == "__main__":
    test_causal_windows()
    test_ula_genie_and_hpbw()
    test_forecast_does_not_rewrite_geometry()
    test_replay_predict_before_ingest()
    test_kalman_lag1_azimuth()
    print("\nAll unified-precomp checks passed.")
````

## File: .gitignore
````
.venv/
__pycache__/
*.py[cod]
*.egg-info/
.pytest_cache/
docs/*.aux
docs/*.log
docs/*.out
docs/*.toc
docs/*.synctex.gz
otfs_v2v_isac_fixes/
repomix-output.xml
````

## File: main.py
````python
"""Entry point: run the OTFS-ISAC Monte Carlo campaign and emit IEEE figures.
Usage
-----
    python main.py
Outputs are written to ``results/figures/`` as 300 dpi PDF and PNG files.
Set ``OTFS_MC_TRIALS`` (default 300) for a faster development sweep.
"""
from __future__ import annotations
import os
import sys
from dataclasses import replace
from pathlib import Path
import matplotlib
def _configure_matplotlib_backend() -> None:
    """Pick an interactive backend locally, Agg on headless / CI runs."""
    if os.environ.get("MPLBACKEND"):
        return
    headless = os.environ.get("OTFS_HEADLESS", "").strip().lower() in {"1", "true", "yes"}
    linux_no_display = sys.platform not in {"win32", "darwin"} and not os.environ.get("DISPLAY")
    if headless or linux_no_display:
        matplotlib.use("Agg")
        return
    for name in ("TkAgg", "Qt5Agg"):
        try:
            matplotlib.use(name, force=False)
            return
        except Exception:
            continue
    matplotlib.use("Agg")
_configure_matplotlib_backend()
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import LogLocator, NullFormatter
from numpy.typing import NDArray
from matplotlib.patches import FancyBboxPatch
from src.config import CONFIG, SimConfig
from src.dataset_loader import find_deepsense_mat
from src.otfs_modem import OTFSModulator, otfs_roundtrip_mse
from src.predictive_simulation import (
    CONTROL_MODES,
    ControlReplayResult,
    ControlSweepResult,
    PredictiveScenarioResult,
    PredictiveSweepResult,
    load_or_build_trajectory,
    run_control_ber_sweep,
    run_control_replay,
    run_predictive_ber_sweep,
    run_predictive_replay,
    run_predictive_replay_regime_aware,
)
from src.simulation import (
    EmpiricalResult,
    SimulationResults,
    run_empirical_validation,
    run_monte_carlo,
    run_ofdm_monte_carlo,
)
ROOT = Path(__file__).resolve().parent
FIG_DIR = ROOT / "results" / "figures"
def _apply_ieee_style() -> None:
    """Matplotlib rcParams targeting IEEE Transactions / conference figures."""
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
            "mathtext.fontset": "stix",
            "font.size": 10,
            "axes.labelsize": 11,
            "axes.titlesize": 11,
            "axes.linewidth": 0.8,
            "legend.fontsize": 8.5,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "xtick.direction": "in",
            "ytick.direction": "in",
            "xtick.major.size": 3.5,
            "ytick.major.size": 3.5,
            "axes.grid": True,
            "grid.linestyle": "--",
            "grid.linewidth": 0.5,
            "grid.alpha": 0.65,
            "lines.linewidth": 1.6,
            "lines.markersize": 6,
            "figure.dpi": 120,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.04,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )
def _savefig(fig: plt.Figure, stem: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    png = FIG_DIR / f"{stem}.png"
    pdf = FIG_DIR / f"{stem}.pdf"
    fig.savefig(png, dpi=300)
    fig.savefig(pdf, dpi=300)
    print(f"  Saved {png.name} and {pdf.name}")
def _floor_ber(results: SimulationResults) -> NDArray[np.float64]:
    return np.maximum(results.ber, 0.5 / np.maximum(results.n_bits_per_snr, 1))
def _snr_index(results: SimulationResults, snr_db: float) -> int:
    return int(np.argmin(np.abs(results.snr_db - snr_db)))
def plot_delay_doppler_heatmap(
    y_dd: NDArray[np.complex128],
    config: SimConfig,
    tx_pilot_loc: tuple[int, int] | None = None,
) -> plt.Figure:
    """2-D colormap of the received Delay-Doppler magnitude (dB) — radar self-echo."""
    mag_db = 20.0 * np.log10(np.abs(y_dd) + 1e-15)
    mag_db -= np.max(mag_db)
    delay_us = np.arange(config.M) * config.delay_resolution_s * 1e6
    doppler_khz = np.arange(config.N) * config.doppler_resolution_hz / 1e3
    fig, ax = plt.subplots(figsize=(6.8, 4.8))
    mesh = ax.pcolormesh(
        doppler_khz,
        delay_us,
        mag_db,
        cmap="viridis",
        shading="nearest",
        vmin=-40.0,
        vmax=0.0,
        rasterized=True,
    )
    cbar = fig.colorbar(mesh, ax=ax, pad=0.02)
    cbar.set_label("Normalized magnitude (dB)")
    ax.set_xlabel("Doppler (kHz)")
    ax.set_ylabel(r"Delay ($\mu$s)")
    ax.set_title("Received Delay–Doppler grid (radar self-echo)")
    if tx_pilot_loc is not None:
        ell_p, k_p = tx_pilot_loc
        ax.plot(
            doppler_khz[k_p],
            delay_us[ell_p],
            marker="x",
            color="white",
            markersize=8,
            markeredgewidth=1.4,
            linestyle="none",
            label="Tx pilot location",
        )
        ell_t = (ell_p + config.target_delay_s / config.delay_resolution_s) % config.M
        k_t = (k_p + config.target_doppler_hz / config.doppler_resolution_hz) % config.N
        def _interp_coord(axis: NDArray[np.float64], idx: float) -> float:
            i0 = int(np.floor(idx)) % axis.size
            frac = idx - np.floor(idx)
            i1 = (i0 + 1) % axis.size
            return float((1.0 - frac) * axis[i0] + frac * axis[i1])
        ax.plot(
            _interp_coord(doppler_khz, k_t),
            _interp_coord(delay_us, ell_t),
            marker="o",
            markerfacecolor="none",
            markeredgecolor="tomato",
            markersize=9,
            markeredgewidth=1.3,
            linestyle="none",
            label="Expected two-way echo",
        )
        ax.legend(loc="upper right", framealpha=0.9)
    ax.set_xlim(doppler_khz[0], doppler_khz[-1])
    ax.set_ylim(delay_us[0], delay_us[-1])
    fig.tight_layout()
    return fig
def plot_ber_vs_snr(
    results: SimulationResults,
    ofdm_results: SimulationResults | None = None,
    linear_results: SimulationResults | None = None,
) -> plt.Figure:
    """IEEE-style semilogy BER curve with optional ablation overlays and Wilson band."""
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    def _draw(
        res: SimulationResults,
        *,
        color: str,
        marker: str,
        linestyle: str,
        label: str,
        fill: bool = False,
        facecolor: str = "white",
    ) -> None:
        ber = _floor_ber(res)
        ax.semilogy(
            res.snr_db,
            ber,
            marker=marker,
            color=color,
            linestyle=linestyle,
            markerfacecolor=facecolor,
            markeredgewidth=1.3,
            label=label,
        )
        if fill and res.ber_ci_low.size == res.snr_db.size:
            lo = np.maximum(res.ber_ci_low, 1e-12)
            hi = np.maximum(res.ber_ci_high, lo)
            ax.fill_between(res.snr_db, lo, hi, color=color, alpha=0.18, linewidth=0)
    _draw(
        results,
        color="#1f4e79",
        marker="s",
        linestyle="-",
        label="OTFS-ISAC, 16-QAM, iterative IC",
        fill=True,
    )
    if linear_results is not None:
        _draw(
            linear_results,
            color="#6a3d9a",
            marker="o",
            linestyle="-",
            label="OTFS-ISAC, 16-QAM, linear MMSE",
            fill=False,
        )
    if ofdm_results is not None:
        _draw(
            ofdm_results,
            color="#c45c26",
            marker="^",
            linestyle="--",
            label="OFDM (no ICI mitigation), 16-QAM",
            fill=False,
            facecolor="#c45c26",
        )
    ax.set_xlabel("Received SNR (dB)")
    ax.set_ylabel("Bit error rate")
    ax.set_title("Communication performance over the high-mobility V2V channel")
    ax.set_xlim(float(results.snr_db.min()) - 1.0, float(results.snr_db.max()) + 1.0)
    ax.yaxis.set_major_locator(LogLocator(base=10.0, numticks=10))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.legend(loc="upper right")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig
def plot_radar_rmse(results: SimulationResults) -> plt.Figure:
    """Two-panel radar RMSE versus SNR with IQR bars and CRLB reference."""
    fig, axes = plt.subplots(2, 1, sharex=True, figsize=(6.4, 6.4))
    snr = results.snr_db
    crlb_r = results.extra.get("crlb_range_m")
    crlb_v = results.extra.get("crlb_velocity_mps")
    def _rmse_panel(
        ax: plt.Axes,
        rmse: NDArray[np.float64],
        iqr: NDArray[np.float64],
        crlb: NDArray[np.float64] | None,
        *,
        color: str,
        marker: str,
        ylabel: str,
        crlb_label: str,
        series_label: str,
    ) -> None:
        y = np.maximum(rmse, 1e-4)
        ax.semilogy(
            snr,
            y,
            marker=marker,
            color=color,
            markerfacecolor="white",
            markeredgewidth=1.3,
            label=series_label,
        )
        if iqr.size == snr.size:
            half = np.maximum(iqr / 2.0, 0.0)
            lo = np.minimum(half, np.maximum(y - 1e-4, 0.0))
            ax.errorbar(
                snr,
                y,
                yerr=np.vstack([lo, half]),
                fmt="none",
                ecolor=color,
                elinewidth=1.0,
                capsize=2.5,
                alpha=0.75,
            )
        if crlb is not None and crlb.size == snr.size:
            ax.semilogy(
                snr,
                np.maximum(crlb, 1e-6),
                linestyle="--",
                color="0.35",
                linewidth=1.3,
                label=crlb_label,
            )
        ax.set_ylabel(ylabel)
        ax.legend(loc="upper right")
    _rmse_panel(
        axes[0],
        results.range_rmse_m,
        results.range_iqr_m,
        crlb_r,
        color="#9b2d30",
        marker="o",
        ylabel="Range RMSE (m)",
        crlb_label="CRLB (range)",
        series_label="Range RMSE",
    )
    axes[0].set_title("Radar estimation RMSE versus SNR")
    _rmse_panel(
        axes[1],
        results.velocity_rmse_mps,
        results.velocity_iqr_mps,
        crlb_v,
        color="#2e7d32",
        marker="D",
        ylabel="Velocity RMSE (m/s)",
        crlb_label="CRLB (velocity)",
        series_label="Velocity RMSE",
    )
    axes[1].set_xlabel("Received SNR (dB)")
    for ax in axes:
        ax.set_xlim(float(snr.min()) - 1.0, float(snr.max()) + 1.0)
        ax.set_axisbelow(True)
    fig.tight_layout()
    return fig
def plot_blockage_comparison(
    off: SimulationResults,
    on: SimulationResults,
) -> plt.Figure:
    """BER and range RMSE with mmWave V2V blockage off vs on."""
    fig, axes = plt.subplots(1, 2, figsize=(8.8, 4.0))
    axes[0].semilogy(
        off.snr_db, _floor_ber(off), marker="s", color="#1f4e79",
        markerfacecolor="white", label="Blockage OFF",
    )
    axes[0].semilogy(
        on.snr_db, _floor_ber(on), marker="o", color="#c45c26",
        linestyle="--", label="Blockage ON (p=0.15)",
    )
    axes[0].set_xlabel("Received SNR (dB)")
    axes[0].set_ylabel("Bit error rate")
    axes[0].set_title("Communication BER")
    axes[0].legend(loc="upper right")
    axes[0].yaxis.set_major_locator(LogLocator(base=10.0, numticks=8))
    axes[1].semilogy(
        off.snr_db, np.maximum(off.range_rmse_m, 1e-4), marker="s", color="#1f4e79",
        markerfacecolor="white", label="Blockage OFF",
    )
    axes[1].semilogy(
        on.snr_db, np.maximum(on.range_rmse_m, 1e-4), marker="o", color="#c45c26",
        linestyle="--", label="Blockage ON (p=0.15)",
    )
    axes[1].set_xlabel("Received SNR (dB)")
    axes[1].set_ylabel("Range RMSE (m)")
    axes[1].set_title("Radar ranging")
    axes[1].legend(loc="upper right")
    fig.suptitle("mmWave V2V blockage (20 dB extra NLOS loss)", y=1.02, fontsize=11)
    for ax in axes:
        ax.set_axisbelow(True)
    fig.tight_layout()
    return fig
def plot_adaptive_ridge(
    series: list[tuple[str, SimulationResults, str, str]],
) -> plt.Figure:
    """BER vs SNR for fixed-ridge vs adaptive-ridge at multiple velocities."""
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    for label, res, color, style in series:
        ax.semilogy(
            res.snr_db,
            _floor_ber(res),
            linestyle=style,
            color=color,
            marker="s" if "adaptive" in label.lower() else "o",
            markerfacecolor="white",
            markeredgewidth=1.2,
            label=label,
        )
    ax.set_xlabel("Received SNR (dB)")
    ax.set_ylabel("Bit error rate")
    ax.set_title("Adaptive vs fixed MMSE ridge across mobility")
    ax.yaxis.set_major_locator(LogLocator(base=10.0, numticks=10))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.legend(loc="upper right")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig
def plot_empirical_tracking(
    true_r: np.ndarray,
    est_r: np.ndarray,
    true_v: np.ndarray,
    est_v: np.ndarray,
    scenario: int | str | None = None,
    tracked_r: np.ndarray | None = None,
    tracked_v: np.ndarray | None = None,
) -> plt.Figure:
    """Two-panel trajectory: GPS, raw OTFS, and optional Kalman track."""
    fig, axes = plt.subplots(2, 1, sharex=True, figsize=(6.4, 6.2))
    frames = np.arange(len(true_r))
    if scenario is None:
        title = "Empirical Radar Tracking (DeepSense 6G V2V)"
    else:
        title = f"Empirical Radar Tracking (DeepSense 6G V2V Scenario {scenario})"
    axes[0].plot(frames, true_r, color="black", linestyle="--", linewidth=1.5, label="True GPS range")
    axes[0].scatter(
        frames, est_r, facecolors="none", edgecolors="#9b2d30", s=15,
        linewidths=1.0, label="OTFS raw estimate",
    )
    if tracked_r is not None:
        axes[0].plot(frames, tracked_r, color="#1f4e79", linewidth=1.7, label="Kalman tracked")
    axes[0].set_ylabel("Range (m)")
    axes[0].set_title(title)
    axes[0].legend(loc="upper right")
    axes[1].plot(frames, true_v, color="black", linestyle="--", linewidth=1.5, label="True GPS velocity")
    axes[1].scatter(
        frames, est_v, facecolors="none", edgecolors="#2e7d32", s=15,
        linewidths=1.0, label="OTFS raw estimate",
    )
    if tracked_v is not None:
        axes[1].plot(frames, tracked_v, color="#1f4e79", linewidth=1.7, label="Kalman tracked")
    axes[1].set_xlabel("Frame Index")
    axes[1].set_ylabel("Relative Velocity (m/s)")
    axes[1].legend(loc="upper right")
    for ax in axes:
        ax.set_xlim(frames[0], frames[-1])
        ax.set_axisbelow(True)
    fig.tight_layout()
    return fig
def plot_snr_timeseries(emp: EmpiricalResult, scenario: int | str | None = None) -> plt.Figure:
    """Per-frame realized comm and radar SNR under the Phase-2 power mode."""
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    frames = np.arange(len(emp.comm_snr_db))
    ax.plot(frames, emp.comm_snr_db, color="#1f4e79", label="Comm SNR")
    ax.plot(frames, emp.radar_snr_db, color="#9b2d30", linestyle="--", label="Radar SNR")
    title = "Realized SNR along the DeepSense trajectory"
    if scenario is not None:
        title = f"{title} (Scenario {scenario})"
    ax.set_title(title)
    ax.set_xlabel("Frame Index")
    ax.set_ylabel("SNR (dB)")
    ax.legend(loc="best")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig
def plot_predictive_architecture() -> plt.Figure:
    """Block diagram of the GPS-predictive DFRC pipeline."""
    fig, ax = plt.subplots(figsize=(8.8, 3.6))
    ax.axis("off")
    labels = [
        "GPS trajectory\nhistory",
        "Kalman\npredictor",
        "Doppler/beam\npre-compensation",
        "OTFS-DFRC\ntransmitter",
        "mmWave V2V\nchannel",
        "Residual radar/\ncomm receiver",
    ]
    xs = np.linspace(0.04, 0.82, len(labels))
    for x, label in zip(xs, labels):
        box = FancyBboxPatch(
            (x, 0.34),
            0.12,
            0.28,
            boxstyle="round,pad=0.02,rounding_size=0.02",
            linewidth=1.0,
            facecolor="white",
            edgecolor="black",
            transform=ax.transAxes,
        )
        ax.add_patch(box)
        ax.text(x + 0.06, 0.48, label, ha="center", va="center", transform=ax.transAxes)
    for i in range(len(xs) - 1):
        ax.annotate(
            "",
            xy=(xs[i + 1], 0.48),
            xytext=(xs[i] + 0.12, 0.48),
            xycoords=ax.transAxes,
            arrowprops=dict(arrowstyle="->", lw=1.2),
        )
    ax.set_title("GPS-enhanced predictive DFRC architecture")
    fig.tight_layout()
    return fig
def plot_gps_trajectory_heatmap(
    scenario36: "pd.DataFrame",
    scenario38: "pd.DataFrame",
) -> plt.Figure:
    """Plot the paired unit trajectories from the aggregated GPS scenarios."""
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.0), sharex=False, sharey=False)
    for ax, frame, title in zip(
        axes,
        (scenario36, scenario38),
        ("Scenario 36", "Scenario 38"),
    ):
        speed = np.abs(frame["v_rel_mps"].to_numpy(dtype=np.float64))
        ax.scatter(frame["lon_u1"], frame["lat_u1"], c=speed, s=4, cmap="viridis", alpha=0.55, label="Unit 1")
        ax.scatter(frame["lon_u2"], frame["lat_u2"], c=speed, s=4, cmap="plasma", alpha=0.35, label="Unit 2")
        ax.set_title(title)
        ax.set_xlabel("Longitude (deg)")
        ax.set_ylabel("Latitude (deg)")
        ax.legend(loc="best")
    fig.suptitle("DeepSense GPS trajectories used for predictive DFRC", y=1.02, fontsize=11)
    fig.tight_layout()
    return fig
def plot_predictive_ber(sweep: PredictiveSweepResult) -> plt.Figure:
    """Baseline vs GPS-proposed BER comparison."""
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    ax.semilogy(
        sweep.snr_db,
        np.maximum(sweep.baseline_ber, 1e-6),
        marker="o",
        color="#c45c26",
        linestyle="--",
        label="Baseline DFRC",
    )
    ax.semilogy(
        sweep.snr_db,
        np.maximum(sweep.proposed_ber, 1e-6),
        marker="s",
        color="#1f4e79",
        linestyle="-",
        markerfacecolor="white",
        label="GPS-predictive DFRC",
    )
    ax.set_xlabel("Received SNR (dB)")
    ax.set_ylabel("Bit error rate")
    ax.set_title("BER improvement from proactive Doppler pre-compensation")
    ax.yaxis.set_major_locator(LogLocator(base=10.0, numticks=10))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.legend(loc="upper right")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig
def plot_predictive_rmse_vs_velocity(results: list[PredictiveScenarioResult]) -> plt.Figure:
    """Range RMSE magnitude versus relative velocity for baseline and proposed DFRC."""
    fig, ax = plt.subplots(figsize=(6.6, 4.6))
    vel_all = np.concatenate([np.abs(res.true_velocities_mps) for res in results])
    rmse_base_all = np.concatenate([np.abs(res.baseline_range_error_m) for res in results])
    rmse_prop_all = np.concatenate([np.abs(res.proposed_range_error_m) for res in results])
    order = np.argsort(vel_all)
    vel_sorted = vel_all[order]
    base_sorted = rmse_base_all[order]
    prop_sorted = rmse_prop_all[order]
    window = max(len(vel_sorted) // 20, 5)
    kernel = np.ones(window, dtype=np.float64) / window
    base_smooth = np.convolve(base_sorted, kernel, mode="same")
    prop_smooth = np.convolve(prop_sorted, kernel, mode="same")
    ax.scatter(vel_all, rmse_base_all, s=8, alpha=0.18, color="#c45c26", label="Baseline samples")
    ax.scatter(vel_all, rmse_prop_all, s=8, alpha=0.18, color="#1f4e79", label="Proposed samples")
    ax.plot(vel_sorted, base_smooth, color="#c45c26", linestyle="--", linewidth=2.0, label="Baseline trend")
    ax.plot(vel_sorted, prop_smooth, color="#1f4e79", linewidth=2.0, label="Proposed trend")
    ax.set_xlabel("Relative velocity (m/s)")
    ax.set_ylabel("Absolute range error (m)")
    ax.set_title("Radar ranging error versus relative velocity")
    ax.legend(loc="upper left", ncol=2)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig
def plot_prediction_accuracy(results: list[PredictiveScenarioResult]) -> plt.Figure:
    """Prediction residuals across trajectory frames."""
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    palette = ("#1f4e79", "#9b2d30", "#2e7d32", "#6a1b9a")
    for res, color in zip(results, palette):
        err = res.predicted_velocities_mps - res.true_velocities_mps
        frames = np.arange(err.size)
        ax.plot(frames, err, linewidth=1.4, label=f"{res.scenario_name} residual", color=color)
    ax.axhline(0.0, color="0.25", linestyle="--", linewidth=1.0)
    ax.set_xlabel("Frame Index")
    ax.set_ylabel("Velocity prediction error (m/s)")
    ax.set_title("Kalman / IMM predictor residual along the GPS trajectory")
    ax.legend(loc="best")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig
def plot_imm_gating(results: list[PredictiveScenarioResult]) -> plt.Figure:
    """Uncertainty-gating weight from the regime-aware IMM predictor."""
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    colors = ("#1f4e79", "#9b2d30")
    plotted = False
    for res, color in zip(results, colors):
        if res.blend_weight is None:
            continue
        ax.plot(
            np.arange(res.blend_weight.size),
            res.blend_weight,
            color=color,
            linewidth=1.4,
            label=res.scenario_name,
        )
        plotted = True
    ax.set_ylim(-0.05, 1.05)
    ax.set_xlabel("Frame Index")
    ax.set_ylabel("Pre-compensation blend weight")
    ax.set_title("IMM uncertainty gating (1 = full GPS pre-comp)")
    if plotted:
        ax.legend(loc="best")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig
def plot_predictive_beam_gain(results: list[ControlReplayResult]) -> plt.Figure:
    """One-way |AF|^2 (dB) for lag-1 reactive steer vs GRU vs genie."""
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    rec = next((r for r in results if r.control_mode == "unified"), results[0])
    frames = np.arange(rec.ula_power_one_way.size)
    genie = np.ones_like(rec.ula_power_one_way)
    ax.plot(
        frames,
        10.0 * np.log10(np.maximum(rec.ula_power_lag1, 1e-12)),
        color="#9b2d30",
        label="Lag-1 reactive",
    )
    ax.plot(
        frames,
        10.0 * np.log10(np.maximum(rec.ula_power_one_way, 1e-12)),
        color="#1f4e79",
        label="GRU steer (C5)",
    )
    ax.plot(frames, 10.0 * np.log10(genie), color="0.3", linestyle="--", label="Genie (true azimuth)")
    ax.set_xlabel("Frame Index")
    ax.set_ylabel("One-way array factor (dB)")
    ax.set_title("Predictive beam alignment vs reactive lag-1")
    ax.legend(loc="best")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig
def plot_unified_ber_gain(sweeps: list[ControlSweepResult]) -> plt.Figure:
    """BER vs SNR for the five control-mode ablation."""
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    styles = {
        "reactive_nobeam": ("#7f7f7f", "-", "C1 reactive, boresight"),
        "reactive_beam_power": ("#9b2d30", "-", "C2 reactive beam+power"),
        "pred_doppler": ("#2e7d32", "--", "C3 predictive Doppler"),
        "pred_beam_power": ("#6a1b9a", "-", "C4 predictive beam+power"),
        "unified": ("#1f4e79", "-", "C5 unified proactive"),
    }
    for sw in sweeps:
        color, ls, label = styles.get(sw.control_mode, ("black", "-", sw.control_mode))
        ber = np.maximum(sw.ber, 0.5 / 1e6)
        ax.semilogy(sw.snr_db, ber, color=color, linestyle=ls, marker="o", label=label)
    ax.set_xlabel("Target comm SNR (dB)")
    ax.set_ylabel("Bit error rate")
    ax.set_title("Proactive control ablation (held-out GPS scenario)")
    ax.legend(loc="upper right", fontsize=7.5)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig
def plot_ablation_table(replays: list[ControlReplayResult]) -> plt.Figure:
    """Matplotlib table: BER, range RMSE, azimuth RMSE, mean AF."""
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    ax.axis("off")
    labels = {
        "reactive_nobeam": "C1 reactive nobeam",
        "reactive_beam_power": "C2 reactive beam",
        "pred_doppler": "C3 pred. Doppler",
        "pred_beam_power": "C4 pred. beam+P",
        "unified": "C5 unified",
    }
    cells = []
    for rec in replays:
        cells.append(
            [
                labels.get(rec.control_mode, rec.control_mode),
                f"{rec.ber:.3e}",
                f"{rec.range_rmse_m:.3f}",
                f"{rec.azimuth_rmse_deg:.2f}",
                f"{rec.mean_af_db:.2f}",
            ]
        )
    table = ax.table(
        cellText=cells,
        colLabels=["Mode", "BER", "Range RMSE (m)", "Az RMSE (deg)", "Mean AF (dB)"],
        loc="center",
        cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(8)
    table.scale(1.0, 1.4)
    ax.set_title("Phase 4 ablation at 20 dB (held-out scenario)", pad=16)
    fig.tight_layout()
    return fig
def plot_azimuth_prediction_error(rec: ControlReplayResult) -> plt.Figure:
    """Wrapped azimuth error (deg) vs time for the GRU forecast."""
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    err_deg = (
        np.arctan2(
            np.sin(rec.predicted_azimuth_rad - rec.true_azimuth_rad),
            np.cos(rec.predicted_azimuth_rad - rec.true_azimuth_rad),
        )
        * 180.0
        / np.pi
    )
    lag_err = (
        np.arctan2(
            np.sin(rec.lag1_azimuth_rad - rec.true_azimuth_rad),
            np.cos(rec.lag1_azimuth_rad - rec.true_azimuth_rad),
        )
        * 180.0
        / np.pi
    )
    frames = np.arange(err_deg.size)
    ax.plot(frames, lag_err, color="#9b2d30", linewidth=1.2, label="Lag-1 reactive")
    ax.plot(frames, err_deg, color="#1f4e79", linewidth=1.4, label="GRU forecast")
    ax.set_xlabel("Frame Index")
    ax.set_ylabel("Azimuth error (deg)")
    ax.set_title("Azimuth prediction error vs reactive lag")
    ax.legend(loc="best")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig
def run_identity_check(config: SimConfig) -> None:
    """Sanity-check that ISFFT / Heisenberg / Wigner / SFFT is unitary."""
    rng = np.random.default_rng(0)
    mse = otfs_roundtrip_mse(config, rng)
    print(f"OTFS identity round-trip MSE (no channel): {mse:.3e}")
    if mse > 1e-20:
        print("  WARNING: round-trip error is larger than numerical noise.")
    else:
        print("  Transforms verified.")
def _print_ber_table(
    label: str,
    results: SimulationResults,
    snr_db: float = 30.0,
) -> None:
    idx = _snr_index(results, snr_db)
    print(
        f"  {label:40s}  BER @ {results.snr_db[idx]:+.0f} dB = {results.ber[idx]:.4e}"
        f"  (range RMSE {results.range_rmse_m[idx]:.3f} m)"
    )
def main() -> None:
    config = CONFIG
    _apply_ieee_style()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    print("=" * 72)
    print("OTFS-ISAC mmWave V2V dual-functional waveform simulator")
    print("=" * 72)
    run_identity_check(config)
    mod = OTFSModulator(config)
    print(
        f"\nGrid occupancy: {mod.n_data_symbols} data / "
        f"{int(np.count_nonzero(mod.guard_mask))} guard / "
        f"{int(np.count_nonzero(mod.pilot_mask))} pilot  "
        f"(total {config.M * config.N} bins)"
    )
    print(f"n_monte_carlo = {config.n_monte_carlo}  (override with OTFS_MC_TRIALS)")
    # Isolate equalizer type on Figure 2 (adaptive ridge off).
    cfg_iter = replace(config, use_iterative_equalizer=True, adaptive_ridge=False)
    cfg_lin = replace(config, use_iterative_equalizer=False, adaptive_ridge=False)
    print("\n" + "=" * 72)
    print("PHASE 1a: OTFS iterative IC")
    print("=" * 72)
    results = run_monte_carlo(cfg_iter, verbose=True, collect_snapshot=True)
    print("\n" + "=" * 72)
    print("PHASE 1b: OTFS linear MMSE ablation")
    print("=" * 72)
    results_lin = run_monte_carlo(cfg_lin, verbose=True, collect_snapshot=False)
    print("\n" + "=" * 72)
    print("PHASE 1c: OFDM baseline")
    print("=" * 72)
    results_ofdm = run_ofdm_monte_carlo(config, verbose=True)
    print("\nBER / RMSE at high SNR")
    _print_ber_table("OTFS iterative IC", results)
    _print_ber_table("OTFS linear MMSE", results_lin)
    _print_ber_table("OFDM (no ICI mitigation)", results_ofdm)
    print("\nGenerating IEEE figures (Phase 1)...")
    if results.snapshot_dd is not None:
        loc = results.snapshot_tx.pilot_loc if results.snapshot_tx is not None else config.pilot_loc
        fig_dd = plot_delay_doppler_heatmap(results.snapshot_dd, config, loc)
        _savefig(fig_dd, "fig1_delay_doppler_heatmap")
        plt.close(fig_dd)
    fig_ber = plot_ber_vs_snr(results, ofdm_results=results_ofdm, linear_results=results_lin)
    _savefig(fig_ber, "fig2_ber_vs_snr")
    plt.close(fig_ber)
    fig_rmse = plot_radar_rmse(results)
    _savefig(fig_rmse, "fig3_radar_rmse_vs_snr")
    plt.close(fig_rmse)
    print("\n" + "=" * 72)
    print("PHASE 1d: Blockage ON vs OFF")
    print("=" * 72)
    cfg_blk = replace(cfg_iter, blockage_enabled=True)
    results_blk = run_monte_carlo(cfg_blk, verbose=True, collect_snapshot=False)
    fig_blk = plot_blockage_comparison(results, results_blk)
    _savefig(fig_blk, "fig6_blockage_off_vs_on")
    plt.close(fig_blk)
    print("\n" + "=" * 72)
    print("PHASE 1e: Adaptive vs fixed ridge (60 and 120 km/h)")
    print("=" * 72)
    ridge_series: list[tuple[str, SimulationResults, str, str]] = []
    colors = {60.0: "#1f4e79", 120.0: "#9b2d30"}
    for vel in (60.0, 120.0):
        cfg_fix = replace(
            cfg_iter, target_velocity_kmh=vel, adaptive_ridge=False, mmse_ridge=0.10
        )
        cfg_adp = replace(cfg_iter, target_velocity_kmh=vel, adaptive_ridge=True)
        print(f"\n--- {vel:.0f} km/h, fixed ridge ---")
        res_fix = run_monte_carlo(cfg_fix, verbose=True, collect_snapshot=False)
        print(f"\n--- {vel:.0f} km/h, adaptive ridge ---")
        res_adp = run_monte_carlo(cfg_adp, verbose=True, collect_snapshot=False)
        ridge_series.append((f"Fixed ridge, {vel:.0f} km/h", res_fix, colors[vel], "-"))
        ridge_series.append((f"Adaptive ridge, {vel:.0f} km/h", res_adp, colors[vel], "--"))
    fig_adp = plot_adaptive_ridge(ridge_series)
    _savefig(fig_adp, "fig7_adaptive_ridge")
    plt.close(fig_adp)
    # ---------------------------------------------------------
    # PHASE 2: DeepSense 6G Empirical Validation
    # ---------------------------------------------------------
    print("\n" + "=" * 72)
    print("PHASE 2: DeepSense 6G Empirical Validation")
    print("=" * 72)
    i20 = _snr_index(results, 20.0)
    meas_r = float(max(results.range_mae_m[i20], 0.15))
    meas_v = float(max(results.velocity_mae_mps[i20], 0.15))
    print(
        f"Kalman R from Phase-1 MAE @ 20 dB: range {meas_r:.3f} m, vel {meas_v:.3f} m/s "
        f"(RMSE was {results.range_rmse_m[i20]:.3f} m / {results.velocity_rmse_mps[i20]:.3f} m/s)"
    )
    # Keep Phase-1 / Phase-2 headline tables uncorrected even if a bias pickle exists.
    # Companion corrected curves come from scripts.train_radar_bias (fig25).
    bias_path = ROOT / "models" / "radar_bias_ridge.pkl"
    ridge_path = ROOT / "models" / "adaptive_ridge_gbr.pkl"
    cfg_emp = replace(
        config,
        use_iterative_equalizer=True,
        adaptive_ridge=True,
        adaptive_ridge_mode="learned" if ridge_path.exists() else "polynomial",
        radar_bias_model_path=None,
        use_array_factor=True,
        use_measured_beam_power=True,
    )
    deepsense_scenarios = (
        {
            "id": 36,
            "stem": "fig4_empirical_tracking_scenario36",
            "snr_stem": "fig8_snr_timeseries_scenario36",
        },
        {
            "id": 38,
            "stem": "fig5_empirical_tracking_scenario38",
            "snr_stem": "fig9_snr_timeseries_scenario38",
        },
    )
    n_ran = 0
    for spec in deepsense_scenarios:
        mat_path = find_deepsense_mat(spec["id"], ROOT)
        if mat_path is None:
            print(f"\nSkipping Scenario {spec['id']}: dataset MAT not found in repo or Downloads.")
            continue
        print(f"\n--- Scenario {spec['id']} (fixed_snr) ---")
        emp = run_empirical_validation(
            cfg_emp,
            mat_path=mat_path,
            snr_db=20.0,
            max_frames=500,
            power_mode="fixed_snr",
            meas_std_range_m=meas_r,
            meas_std_vel_mps=meas_v,
        )
        fig_emp = plot_empirical_tracking(
            emp.true_ranges_m,
            emp.estimated_ranges_m,
            emp.true_velocities_mps,
            emp.estimated_velocities_mps,
            scenario=spec["id"],
            tracked_r=emp.tracked_ranges_m,
            tracked_v=emp.tracked_velocities_mps,
        )
        _savefig(fig_emp, spec["stem"])
        plt.close(fig_emp)
        print(f"\n--- Scenario {spec['id']} (fixed_ptx) ---")
        emp_ptx = run_empirical_validation(
            cfg_emp,
            mat_path=mat_path,
            snr_db=20.0,
            max_frames=500,
            power_mode="fixed_ptx",
            meas_std_range_m=meas_r,
            meas_std_vel_mps=meas_v,
        )
        fig_snr = plot_snr_timeseries(emp_ptx, scenario=spec["id"])
        _savefig(fig_snr, spec["snr_stem"])
        plt.close(fig_snr)
        n_ran += 1
    if n_ran == 0:
        print("\nSkipping Phase 2: no DeepSense MAT files were found.")
    print("\n" + "=" * 72)
    print("PHASE 3: GPS-Predictive DFRC")
    print("=" * 72)
    try:
        traj36 = load_or_build_trajectory(ROOT, "scenario36")
        traj38 = load_or_build_trajectory(ROOT, "scenario38")
        traj36.attrs["scenario_name"] = "Scenario 36"
        traj38.attrs["scenario_name"] = "Scenario 38"
        pred_cfg = replace(
            config,
            use_iterative_equalizer=True,
            adaptive_ridge=True,
            adaptive_ridge_mode="learned" if ridge_path.exists() else "polynomial",
            radar_bias_model_path=None,
            use_array_factor=True,
        )
        # Eq. 19 correction: split-ramp is the default after the radar
        # Doppler add-back fix.  IMM + gating is now also run (Figures 15-16).
        replay36 = run_predictive_replay(
            pred_cfg, traj36, snr_db=20.0, max_frames=220, precomp_mode="split"
        )
        replay38 = run_predictive_replay(
            pred_cfg, traj38, snr_db=20.0, max_frames=220, precomp_mode="split"
        )
        sweep36 = run_predictive_ber_sweep(
            pred_cfg, traj36, max_frames=100, precomp_mode="split"
        )
        imm36 = run_predictive_replay_regime_aware(
            pred_cfg, traj36, snr_db=20.0, max_frames=220, precomp_mode="split"
        )
        imm38 = run_predictive_replay_regime_aware(
            pred_cfg, traj38, snr_db=20.0, max_frames=220, precomp_mode="split"
        )
        print(
            f"Scenario 36 predictive RMSE: range {replay36.proposed_range_rmse_m:.3f} m "
            f"vs baseline {replay36.baseline_range_rmse_m:.3f} m | "
            f"prediction RMSE {replay36.prediction_rmse_mps:.3f} m/s"
        )
        print(
            f"Scenario 38 predictive RMSE: range {replay38.proposed_range_rmse_m:.3f} m "
            f"vs baseline {replay38.baseline_range_rmse_m:.3f} m | "
            f"prediction RMSE {replay38.prediction_rmse_mps:.3f} m/s"
        )
        print(
            f"Scenario 36 IMM RMSE: range {imm36.proposed_range_rmse_m:.3f} m | "
            f"prediction RMSE {imm36.prediction_rmse_mps:.3f} m/s"
        )
        print(
            f"Scenario 38 IMM RMSE: range {imm38.proposed_range_rmse_m:.3f} m | "
            f"prediction RMSE {imm38.prediction_rmse_mps:.3f} m/s"
        )
        fig_arch = plot_predictive_architecture()
        _savefig(fig_arch, "fig10_predictive_dfrc_architecture")
        plt.close(fig_arch)
        fig_traj = plot_gps_trajectory_heatmap(traj36, traj38)
        _savefig(fig_traj, "fig11_gps_trajectory_heatmap")
        plt.close(fig_traj)
        fig_pred_ber = plot_predictive_ber(sweep36)
        _savefig(fig_pred_ber, "fig12_predictive_ber_vs_snr")
        plt.close(fig_pred_ber)
        fig_rmse_vel = plot_predictive_rmse_vs_velocity([replay36, replay38])
        _savefig(fig_rmse_vel, "fig13_radar_rmse_vs_relative_velocity")
        plt.close(fig_rmse_vel)
        fig_pred_acc = plot_prediction_accuracy([replay36, replay38, imm36, imm38])
        _savefig(fig_pred_acc, "fig14_prediction_accuracy")
        plt.close(fig_pred_acc)
        fig_imm_r = plot_predictive_rmse_vs_velocity([imm36, imm38])
        _savefig(fig_imm_r, "fig15_imm_radar_rmse_vs_relative_velocity")
        plt.close(fig_imm_r)
        fig_gate = plot_imm_gating([imm36, imm38])
        _savefig(fig_gate, "fig16_imm_gating_weight")
        plt.close(fig_gate)
    except Exception as exc:
        print(f"Skipping Phase 3 predictive DFRC due to error: {exc}")
    print("\n" + "=" * 72)
    print("PHASE 4: Predictive beam / power / Doppler control")
    print("=" * 72)
    try:
        from src.data_generator import save_windows_npz, windows_from_trajectory
        from src.ml_predictor import checkpoint_is_sincos, save_checkpoint, train_multitask_gru
        traj36 = load_or_build_trajectory(ROOT, "scenario36")
        traj38 = load_or_build_trajectory(ROOT, "scenario38")
        try:
            traj39 = load_or_build_trajectory(ROOT, "scenario39")
            traj39.attrs["scenario_name"] = "Scenario 39"
            eval_traj = traj39
            eval_label = "held-out Scenario 39"
        except Exception:
            traj39 = None
            eval_traj = traj38
            eval_label = "Scenario 38 (39 unavailable)"
        traj36.attrs["scenario_name"] = "Scenario 36"
        traj38.attrs["scenario_name"] = "Scenario 38"
        window = config.history_window_samples
        rate = config.gps_update_rate_hz
        ml_dir = ROOT / "data" / "ml"
        ml_dir.mkdir(parents=True, exist_ok=True)
        x36, y36, idx36, h36 = windows_from_trajectory(traj36, window=window, gps_rate_hz=rate)
        x38, y38, idx38, h38 = windows_from_trajectory(traj38, window=window, gps_rate_hz=rate)
        save_windows_npz(
            ml_dir / "s36_train.npz", x36, y36, idx36, horizons_s=h36, scenario_name="scenario36", window=window
        )
        save_windows_npz(
            ml_dir / "s38_train.npz", x38, y38, idx38, horizons_s=h38, scenario_name="scenario38", window=window
        )
        if traj39 is not None:
            x39, y39, idx39, h39 = windows_from_trajectory(traj39, window=window, gps_rate_hz=rate)
            save_windows_npz(
                ml_dir / "s39_train.npz", x39, y39, idx39, horizons_s=h39, scenario_name="scenario39", window=window
            )
        else:
            x39 = y39 = h39 = None
        model_path = ROOT / config.ml_model_path
        if checkpoint_is_sincos(model_path):
            print(f"Using existing sin/cos GRU checkpoint {model_path}")
        else:
            if model_path.exists():
                print(
                    f"Existing checkpoint {model_path} is not a sin/cos-azimuth "
                    "model; retraining."
                )
            if x39 is not None and x39.shape[0] > 0:
                print("Training horizon-conditioned GRU on 36+38 (validate on 39)...")
                x_tr = np.concatenate([x36, x38], axis=0)
                y_tr = np.concatenate([y36, y38], axis=0)
                h_tr = np.concatenate([h36, h38], axis=0)
                model, meta = train_multitask_gru(
                    x_tr,
                    y_tr,
                    horizons_s=h_tr,
                    val_features=x39,
                    val_targets=y39,
                    val_horizons_s=h39,
                    epochs=30,
                    seed=config.rng_seed,
                    horizon_ref_s=1.0 / rate,
                )
            else:
                print("Training horizon-conditioned GRU on 36 (validate on 38)...")
                model, meta = train_multitask_gru(
                    x36,
                    y36,
                    horizons_s=h36,
                    val_features=x38,
                    val_targets=y38,
                    val_horizons_s=h38,
                    epochs=30,
                    seed=config.rng_seed,
                    horizon_ref_s=1.0 / rate,
                )
            save_checkpoint(model_path, model, meta)
            print(f"Saved {model_path}")
        phase4_cfg = replace(
            config,
            use_array_factor=True,
            n_array_elements=32,
            use_ml_predictor=True,
            ml_model_path=str(model_path),
            use_iterative_equalizer=True,
            adaptive_ridge=True,
            radar_bias_model_path=None,
        )
        n_replay = 120
        n_sweep = 60
        replays = []
        for mode in CONTROL_MODES:
            print(f"  Control mode {mode} @ 20 dB ({eval_label})...")
            rec = run_control_replay(
                phase4_cfg,
                eval_traj,
                control_mode=mode,
                predictor_type="ml",
                snr_db=20.0,
                max_frames=n_replay,
                precomp_mode="split",
                ml_model_path=model_path,
            )
            replays.append(rec)
            print(
                f"    BER={rec.ber:.3e}  range RMSE={rec.range_rmse_m:.3f} m  "
                f"az RMSE={rec.azimuth_rmse_deg:.2f} deg  AF={rec.mean_af_db:.2f} dB"
            )
        # Linear CTR baseline on the same eval trajectory (C4/C5 matter most).
        for mode in ("pred_beam_power", "unified"):
            print(f"  Linear baseline {mode} @ 20 dB...")
            rec_l = run_control_replay(
                phase4_cfg,
                eval_traj,
                control_mode=mode,
                predictor_type="linear",
                snr_db=20.0,
                max_frames=n_replay,
                precomp_mode="split",
            )
            print(
                f"    BER={rec_l.ber:.3e}  az RMSE={rec_l.azimuth_rmse_deg:.2f} deg  "
                f"AF={rec_l.mean_af_db:.2f} dB"
            )
        sweeps = []
        for mode in CONTROL_MODES:
            print(f"  BER sweep {mode}...")
            sweeps.append(
                run_control_ber_sweep(
                    phase4_cfg,
                    eval_traj,
                    control_mode=mode,
                    predictor_type="ml",
                    max_frames=n_sweep,
                    precomp_mode="split",
                    ml_model_path=model_path,
                )
            )
        fig17 = plot_predictive_beam_gain(replays)
        _savefig(fig17, "fig17_predictive_beam_gain")
        plt.close(fig17)
        fig18 = plot_unified_ber_gain(sweeps)
        _savefig(fig18, "fig18_unified_ber_gain")
        plt.close(fig18)
        fig19 = plot_ablation_table(replays)
        _savefig(fig19, "fig19_ablation_table")
        plt.close(fig19)
        unified = next(r for r in replays if r.control_mode == "unified")
        fig20 = plot_azimuth_prediction_error(unified)
        _savefig(fig20, "fig20_azimuth_prediction_error")
        plt.close(fig20)
    except Exception as exc:
        print(f"Skipping Phase 4 proactive control due to error: {exc}")
    np.savez(
        FIG_DIR.parent / "monte_carlo_results.npz",
        snr_db=results.snr_db,
        ber=results.ber,
        ber_linear_mmse=results_lin.ber,
        ber_ofdm_baseline=results_ofdm.ber,
        ber_ci_low=results.ber_ci_low,
        ber_ci_high=results.ber_ci_high,
        range_rmse_m=results.range_rmse_m,
        velocity_rmse_mps=results.velocity_rmse_mps,
        range_mae_m=results.range_mae_m,
        velocity_mae_mps=results.velocity_mae_mps,
        range_iqr_m=results.range_iqr_m,
        velocity_iqr_mps=results.velocity_iqr_mps,
        n_bits_per_snr=results.n_bits_per_snr,
        radar_snr_db=results.extra.get("radar_snr_db", np.array([])),
        crlb_range_m=results.extra.get("crlb_range_m", np.array([])),
        crlb_velocity_mps=results.extra.get("crlb_velocity_mps", np.array([])),
        ber_blockage_on=results_blk.ber,
        range_rmse_blockage_on=results_blk.range_rmse_m,
    )
    print(f"\nNumerical results saved to {FIG_DIR.parent / 'monte_carlo_results.npz'}")
    print("Done.")
if __name__ == "__main__":
    main()
````

## File: README.md
````markdown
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
````

## File: requirements.txt
````
numpy>=1.24.0
scipy>=1.10.0
matplotlib>=3.7.0
pandas>=2.0.0
h5py>=3.2.0
pyproj>=3.0.0
tables>=3.8.0
scikit-learn>=1.3.0
torch>=2.1.0
````
