# Sources for the post "profiling-ada-blackwell"

## External (checked 2026-11-14)

| claim | source |
|---|---|
| GPGPU-Sim's tested configs (dev branch): SM2_GTX480, SM3_KEPLER_TITAN, SM6_TITANX, SM7_GV100, SM7_QV100, SM7_TITANV, SM75_RTX2060, SM75_RTX2060_S, SM80_A100, SM86_RTX3070, SM90_H100, SM90_H200. No sm_89 (Ada) and no sm_120 (Blackwell). | https://github.com/gpgpu-sim/gpgpu-sim_distribution/tree/dev/configs/tested-cfgs (also listed through the GitHub contents API) |
| AccelWattch, the power model used with Accel-Sim/GPGPU-Sim, is tuned and validated on a Volta GV100. Pascal and Turing results come from applying the Volta model. | Kandiah et al., MICRO 2021: https://paragon.cs.northwestern.edu/papers/2021-MICRO-AccelWattch-Kandiah.pdf ; artifact: https://github.com/VijayKandiah/accel-sim-framework/blob/release/AccelWattch.md |
| A later study measured AccelWattch at 32 % MAPE on V100s in a different environment. | Wattchmen (2026): https://www.alphaxiv.org/abs/2603.26435 |
| CUDA 12.8 adds compiler support for SM_100, SM_101 and SM_120. | https://docs.nvidia.com/cuda/archive/12.8.0/cuda-toolkit-release-notes/index.html |

Correction: the project's `docs/archive/plan.md` and the resume say GPGPU-Sim "only models hardware up to about 2016". That
is not true of the current dev branch (A100, RTX 3070, H100, H200 configs exist). The post says what is true: there is no
Ada or Blackwell config, and the power model is calibrated on Volta.

## Internal (paths relative to `~/BITS/sop/gpu/gpu_power_cons`)

Numbers written by hand into the post (the rest are in `numbers.md`, made by `extract.py`):

| number | source |
|---|---|
| First full run: 2,686 tasks, zero failures, 436 min; solo means 75 to 106 W on a 600 W board; MonteCarlo 75.1 W below vectorAdd 92.8 W; vectorAdd 92,821.50 mW vs idle 92.82 W; tiers about 0.6 % of 96 GB; runs 0.2 to 3.1 s; 5 to 10 NVML samples | `docs/DATA_COLLECTION.md` §5(c) |
| hotspot3D small: 4.17 s total, 0.042 s kernel (about 1 %); release target shipped `-g -G` | `docs/DATA_COLLECTION.md` §5(d) |
| lud: predicted about 8 s, measured 0.65 s (12x miss); two-point fit rule | `docs/DATA_COLLECTION.md` §5(f) |
| One SqueezeNet capture took 45 min to export; about 7 min with `--resolve-symbols=false` | `docs/DATA_COLLECTION.md` §5(g) |
| large+MPS: 64 % of the cell below a ratio of 0.5; 280 rows invalid; `cudaErrorNoDevice` | `docs/DATA_COLLECTION.md` §5(h), `PROGRESS_LOG.md` "Harness fixes" |
| srad: 1024 and 1536 pass, 2048 faults; error 700 | `docs/DATA_COLLECTION.md` §5(i) |
| Gate 55 C; 52 C adds about 35 h, 50 C about 75 h, to a ~78 h collection | `docs/idle_temperature.md` |
| 15 of the first 37 Ada solo rows measured next to another user's vLLM server (26.5 GB, 239 W of 250 W); guard waits until others hold at most 200 MB; filter rows above about 100 MB | `PROGRESS_LOG.md` "Shared-box contamination and the guard (2026-10-14)" |
| Device-node mode reset to 0666 by the driver whenever nvidia-smi or a CUDA program starts | `PROGRESS_LOG.md` gotcha 6 (around line 274) |
| Two 5090s differ by a median 19 W for identical work; repeat noise within one card 2 W | `PROGRESS_LOG.md` around line 472 |
| RTX PRO 6000: Oct GPU1 vs Sept GPU0 +34.9 W on GPU-bound configs; date only +18.1 W; card only +16.0 W (+4.6 %) | `analysis/card_vs_date_and_ada_sept.md` |
