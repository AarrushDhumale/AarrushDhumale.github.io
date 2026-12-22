---
title: "Measuring GPU kernel contention on real Ada and Blackwell cards"
tags: [cuda, gpu, profiling]
description: What went wrong, and what I changed, while collecting power and slowdown data for co-located GPU kernels on five NVIDIA boards.
charts: true
mermaid: true
---

I am building a scheduler that decides which GPU kernels should share a GPU. Before any scheduler can learn that, it needs data: how much power a kernel draws alone, how much it draws next to another kernel, and how much each one slows down. This post covers how I collected that data on real Ada and Blackwell cards, and the problems that nearly made the data worthless.

The scheduler and the predictor are not in this post. This post is only about measurement.

---

## Why not a simulator

The work I started from (RLWS) used GPGPU-Sim, a cycle-level GPU simulator. Its current tested configurations stop at the A100, RTX 3070, H100 and H200 ([config list](https://github.com/gpgpu-sim/gpgpu-sim_distribution/tree/dev/configs/tested-cfgs)). There is no config for Ada (`sm_89`) or for Blackwell (`sm_120`). Its power model, AccelWattch, is tuned and validated on a Volta GV100 ([Kandiah et al., MICRO 2021](https://paragon.cs.northwestern.edu/papers/2021-MICRO-AccelWattch-Kandiah.pdf)).

I need power, clocks and temperature from the cards a scheduler would actually run on. So I measured on hardware.

> Measuring on hardware gives real numbers, but also real noise: thermal drift, other users, driver behaviour and card-to-card differences. Most of this post is about that noise.
{: .note}

---

## The boards

| board | architecture | where |
|---|---|---|
| RTX 5060 Laptop | Blackwell, `sm_120`, 8 GB | my laptop (early stage only) |
| 2 × RTX 5090 | Blackwell, `sm_120` | a two-GPU box |
| 2 × RTX PRO 6000 Blackwell | Blackwell, `sm_120`, 96 GB | DashBW, a shared workstation |
| RTX 5000 Ada | Ada, `sm_89`, 32 GB, 250 W limit | Dash5000, a shared desktop |

Three rules for every board:

- Every row carries `gpu_arch` and `compute_cap`. Rows from different architectures are never pooled.
- Every board runs the same manifest: the same kernels with the same arguments. Configurations that do not fit the smallest full-size board are removed everywhere. Nothing is resized for one board, so rows compare one to one.
- The laptop data is kept apart. A laptop GPU shares a power budget with the CPU (Dynamic Boost), so its power readings move with CPU load and chassis heat.

---

## The pipeline

The workloads are Rodinia, CUDA SDK samples (as roofline anchors at the compute-bound and memory-bound extremes), HeCBench, PyTorch models and Triton kernels.

```mermaid
flowchart LR
  A[ncu, once per kernel and size] --> D[(dataset)]
  B[solo runs, NVML power, repeated] --> D
  C[pairs and triples, NVML power, repeated] --> D
  E[nsys timeline, separate run] --> D
  B -. same size .-> C
```

The rule that shapes everything: **a profiler never runs during a power measurement.** Nsight Compute replays kernels and Nsight Systems adds tracing. Both change timing and power. So each kernel gets:

1. one Nsight Compute capture for its microarchitectural metrics;
2. repeated clean runs with only an NVML sampling thread, which give the power and time labels;
3. for groups, a separate Nsight Systems run for the overlap timeline.

Slowdown is `(t_paired − t_solo) / t_solo`, and `t_solo` must come from a solo run at the **same size**. An early version averaged the solo baseline across sizes. That gives nonsense, and it was fixed before the data in this post was collected.

Groups run in two modes: plain processes, each with its own CUDA context, and MPS, where all clients share one server context.

---

## A run with zero errors and no data

The first full collection on the RTX PRO 6000 ran 2,686 tasks in 436 minutes with **zero failures**. Every power number in it was unusable.

- Solo means spanned only 75 to 106 W on a 600 W board.
- The roofline anchors were inverted: `MonteCarlo`, the compute-bound extreme, read 75.1 W, lower than `vectorAdd`, the memory-bound floor, at 92.8 W.
- `vectorAdd` read 92,821.50 mW. The idle reading was 92.82 W, so they matched to the milliwatt.

The inputs had been sized for the 8 GB laptop, about 0.6 % of the 96 GB card. Runs took 0.2 to 3.1 s, so NVML got only 5 to 10 samples, and its power counter updates more slowly than that sampling interval. The card never left idle clocks.

> A run that finishes with no errors is not evidence that its data is valid.
{: .insight}

Fixing the sizes brought the next trap. To make runs last long enough, I added a duration knob to several kernels and extrapolated from one measurement. `lud` was predicted at about 8 s from its O(n³) complexity and measured 0.65 s, a 12× miss. Its kernels are launch-overhead bound at any size that fits. The rule since then: measure at two knob values, fit `wall = fixed + k × knob`, and solve for the target.

---

## Old code, new toolchain

Rodinia is more than a decade older than CUDA 13 and GCC 15. Native `sm_120` code needs CUDA 12.8 or newer ([release notes](https://docs.nvidia.com/cuda/archive/12.8.0/cuda-toolkit-release-notes/index.html)). Some of what broke:

- Makefiles hardcoded Fermi-era targets such as `compute_20`. I retargeted them to `sm_120` (and `sm_89` for Ada). I did not rely on PTX JIT from an older virtual architecture, because JIT adds compile time to the first run.
- `cudaThreadSynchronize` and the texture-reference API are gone from modern CUDA.
- The workstation had three `nvcc` binaries. `PATH` found one, Rodinia's `make.config` another, and CMake a third (CUDA 12.0). Some kernels built and others failed on the same GPU, and that split was the clue.
- Stale committed binaries hid failed builds: `make` failed, but the smoke test passed by running an old binary.
- `hotspot3D` spent about 1 % of its run on the GPU (0.042 s of 4.17 s). The rest was text parsing and a serial CPU reference solve. Its release target also shipped `-g -G`, so every earlier measurement had profiled an unoptimised debug build.

The best one was `srad`. Its Nsight Compute capture failed at every size with an empty stderr, and the note said "metric-set incompatibility". With `--csv` removed, the error appeared: `LaunchFailed`, error 700, an illegal address. The kernel loads a neighbour first and corrects the value after, so at the image border it reads out of bounds:

```c
// index_n is negative when by == 0, so this read is out of bounds
north[ty][tx] = J_cuda[index_n];
// this fixes the value, but the bad read has already happened
if (by == 0) { north[ty][tx] = J_cuda[BLOCK_SIZE * bx + tx]; }
```

Unprofiled, that read lands in some other allocation and nothing happens. Under kernel replay, device memory is laid out differently and the read hits an unmapped page. Bisecting showed widths of 1024 and 1536 pass and 2048 faults. Branching the loads fixed it with byte-identical output.

> An empty stderr means something is swallowing the diagnostic, not that there is none.
{: .warn}

---

## The bug that corrupted the labels

For a group, the runner started every member and then called `wait()` on each process **in slot order**. If member b finished before member a, its end time was stamped when `a.wait()` returned. Slot order is fixed per group, so the error followed kernel identity: some kernels looked like permanent victims.

<div class="chart"><canvas data-chart='{"type":"bar","data":{"labels":["slot a","slot b","slot c"],"datasets":[{"label":"all labels (before fix)","data":[48.7,73.2,150.0]},{"label":"exact labels only","data":[48.7,39.8,101.5]}]},"options":{"plugins":{"title":{"display":true,"text":"Mean slowdown by slot, RTX PRO 6000"}},"scales":{"y":{"title":{"display":true,"text":"mean slowdown (%)"}}}}}'></canvas></div>

Slot a is always exact. On the RTX PRO 6000, only 45.5 % of slot-b rows and 52.7 % of slot-c rows had an exact end time. Their mean slowdown fell from 73.2 % to 39.8 % (b) and from 150.0 % to 101.5 % (c) when only exact labels were kept.

The fix polls every member every 10 ms and stamps each one when it exits:

```python
while any(w is None for w in walls):
    for i, p in enumerate(procs):
        if walls[i] is None and p.poll() is not None:
            walls[i] = time.monotonic() - starts[i]
            codes[i] = p.returncode
    time.sleep(0.01)
```

The same audit found a second problem. A member that crashed was written to the dataset as a member that finished fast. On one GPU of the workstation, every `large`+MPS row was affected: the MPS daemon was started with `CUDA_VISIBLE_DEVICES=1`, so it exposed one device as index 0, and the client then asked it for device 1. Every client failed with `cudaErrorNoDevice`. In that cell, 64 % of rows showed a member finishing in under half its solo time, which is not physically possible. All 280 rows were discarded. The runner now records every member's exit code and raises on a non-zero one.

---

## Temperature

A card's thermal state is part of every power reading, so a task that starts right after a hot one is not measured under the same conditions. Each power task waits until the card cools below a gate, and every row records its real start temperature as a covariate.

To choose the gate, I measured the RTX 5000 Ada at idle: it settles at 37.0 C (fan 30 %, 19.7 W).

<div class="chart"><canvas data-chart='{"type":"line","data":{"labels":[0,8,16,24,32,40,48,56,64,72,80,88,96,104,112,120,128,136,144,152,160,168,176,184,192,200,208,216,224,232,240,248,256,264,272,280,288,296,304,312,320,328,336,344,352,360,368,376,384,392,400,408,416,424,432,440,448,456,464,472,480,488,496,504,512,520,528,536,544,552,560,568,576,584,592,600,608,616,624,632,640,648,656,664,672,680,688,697,705,713,721,729,737],"datasets":[{"label":"GPU temperature (C)","data":[64.0,61.0,58.0,56.0,54.0,53.0,52.0,51.0,50.0,50.0,49.0,48.0,48.0,47.0,47.0,46.0,46.0,45.0,45.0,45.0,44.0,44.0,44.0,43.0,43.0,43.0,43.0,42.0,42.0,42.0,42.0,41.0,41.0,41.0,41.0,41.0,41.0,40.0,40.0,40.0,40.0,40.0,40.0,40.0,39.0,39.0,39.0,39.0,39.0,39.0,39.0,39.0,39.0,39.0,39.0,38.0,38.0,38.0,38.0,38.0,38.0,38.0,38.0,38.0,38.0,38.0,38.0,38.0,38.0,38.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0,37.0],"pointRadius":0}]},"options":{"plugins":{"title":{"display":true,"text":"RTX 5000 Ada cooling from 64 C at idle"}},"scales":{"x":{"title":{"display":true,"text":"seconds"},"ticks":{"maxTicksLimit":8}},"y":{"title":{"display":true,"text":"C"}}}}}'></canvas></div>

A tighter gate costs time on every task:

<div class="chart"><canvas data-chart='{"type":"bar","data":{"labels":["57 C","55 C","52 C","50 C","47 C","45 C","43 C","42 C","41 C","40 C","39 C","38 C"],"datasets":[{"label":"seconds to reach gate from 64 C","data":[18.0,26.0,42.0,60.0,102.0,136.0,184.0,214.0,248.0,294.0,352.0,438.0]}]},"options":{"plugins":{"title":{"display":true,"text":"Cost of a tighter idle gate (RTX 5000 Ada)"}},"scales":{"x":{"title":{"display":true,"text":"gate"}},"y":{"title":{"display":true,"text":"seconds"}}}}}'></canvas></div>

With about 7,800 Ada tasks left, a 52 C gate would add about 35 hours and a 50 C gate about 75 hours to a run of about 78 hours. The gate stays at 55 C, which a card at 64 C reaches in about 26 s.

---

## Other people's jobs

DashBW and Dash5000 are shared machines. Locking the device node did not work: the driver resets `/dev/nvidia*` to mode 0666 whenever `nvidia-smi` or any CUDA program starts, including my own monitoring.

This cost real data. 15 of the first 37 Ada solo rows were measured while another user's vLLM server held 26.5 GB and drew 239 W of the card's 250 W.

What works instead:

- Before every power task, the runner waits until other users hold at most 200 MB on the card.
- Every row records `foreign_procs_at_start` and `foreign_mem_mb_at_start`.
- Analysis drops rows above about 100 MB. An idle desktop helper holds about 18 MB.

---

## Same model, different card

The two Blackwell boards (RTX 5090 and RTX PRO 6000) ran the same 294 configurations. On group power the 6000 reads 33.1 W lower on average (95 % CI 29.5 to 36.9 W). But they agree on **order**:

<div class="chart"><canvas data-chart='{"type":"bar","data":{"labels":["large mps","large plain","medium mps","medium plain","small mps","small plain"],"datasets":[{"label":"Spearman, RTX 5090 vs RTX PRO 6000","data":[0.984,0.985,0.981,0.974,0.968,0.951]}]},"options":{"plugins":{"title":{"display":true,"text":"Do the boards agree on which configs draw more power?"}},"scales":{"y":{"min":0.9,"max":1.0,"title":{"display":true,"text":"rank correlation"}}}}}'></canvas></div>

Spearman correlation is 0.95 to 0.99 in every size and mode. For a scheduler that is the useful part: it needs to know which pairing costs less, not the exact watts.

Absolute watts are less portable, even within one model:

- The two physical RTX 5090s differ by a median 19 W for identical work. Repeat noise within one card is 2 W.
- On the RTX PRO 6000, GPU1 in October read 34.9 W above GPU0 in September on GPU-bound kernels. Re-running GPU0 in October split this: 18.1 W was date, and 16.0 W (4.6 %) was the card.

> A "board effect" measured once is mixed with the card, the date, the driver and the host. Re-run the reference card in the same week before you call it a board effect.
{: .warn}

---

## What I would do from day one

1. Size workloads for the card under test, and check that power leaves idle before collecting anything.
2. Never run a profiler and a power measurement in the same run.
3. Take solo baselines at the exact size used in the group.
4. Fit duration knobs from two points, never one.
5. Record every member's exit code and end time, polled, never waited on in order.
6. Gate on temperature and record the start temperature on every row.
7. On a shared machine, check for other processes before every task and record what you found.
8. Tag every row with board, card, date and driver, and re-run a reference card before you compare boards.
9. When a number looks impossible, stop and find out why. The worst bugs above produced no errors at all, only impossible numbers.
