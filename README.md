# dropbear_testing

Benchmarks for Dropbear policies and builds: pushes, terrain, loads, motion fidelity.

[Dropbear](https://github.com/Hyperspawn/Dropbear) › [Learning and control](https://github.com/Hyperspawn/dropbear-wbc) › **dropbear_testing**

[![code: PolyForm Noncommercial](https://img.shields.io/badge/code-PolyForm%20Noncommercial%201.0-1f6feb)](LICENSE) [![assets: CC BY-NC-SA 4.0](https://img.shields.io/badge/assets-CC%20BY--NC--SA%204.0-8250df)](LICENSE-ASSETS)

<p align="center"><img src="docs/images/s8_push_final.png" width="100%" alt="Push survival by direction and strength, before and after push training"></p>

How Dropbear's policies and builds are measured, and what they score. Each benchmark is a protocol with pass criteria;
`run_bench.py` runs it with [dropbear-wbc](https://github.com/Hyperspawn/dropbear-wbc) as the engine (a dependency,
not a copy), and the results live here, per policy and per build. Everything below is simulation on the motor twin.

## The benchmarks

| Benchmark | What it measures | Pass | Run |
|---|---|---|---|
| **Push** | a 0.1 s horizontal shove on the pelvis, sized as the speed change it gives the whole robot (0.2-1.2 m/s), from 8 directions × 2 gait timings, standing and walking at 0.5 m/s; survival = no fall within 5 s | the weakest side (the strongest push survived from every direction) | `python run_bench.py push --checkpoint <model.pt>` |
| **Terrain** | walk 0.5 m/s for 8 s from each tile centre: flat, rough blocks, uphill, downhill, stairs up, stairs down, 6 difficulty bands | a cell counts if no fall and at least half of the 4 m covered | `python run_bench.py terrain --checkpoint <model.pt>` |
| **Hardware gate** | motor telemetry of a rollout: thermal (RMS / rated), torque clipping, over-speed, torque jumps, target lag, near-limit time, load on a hard stop, foot skid / slip / scuff | every check under its threshold (`THRESH` in the scan) | `python run_bench.py gate --telemetry <npz>` |
| **Motion fidelity** | did the robot actually do the motion: flight time, foot lift, one-foot support, squat depth and knee angle, reference vs rollout | each feature present in the reference reaches at least half of it | `python run_bench.py fidelity --pair <ref.npz> <rollout.npz>` |
| **Arm load** | holding poses with a hand and an object, motor torque against rating (full closed-loop plant, base fixed) | at most 0.6x rated to hold indefinitely | dropbear-wbc `tools/arm_load_test.py` |
| **Final build** | the library tracker and the walker replayed on a build's motors, with and without hands, per-motor load | the margin rules in dropbear-wbc `docs/ACTUATORS.md` | dropbear-wbc `tools/eval_final_build.sh` |

Why fidelity is its own benchmark: a tracker that held 99 of 138 clips without falling turned out to keep both feet on
the ground through jumps, kicks, one-leg balance and squats. "No fall" is not "did the motion".

## Results: walkers (Build B, no hands)

<img src="docs/images/bench_baseline_v4safe.png" width="49%" alt="Push and terrain baseline of the first Build B walker">

| Walker | Standing: weakest side / 1.0 m/s survived | Walking: weakest side / 1.0 / 1.2 m/s | Flat, of 4 m | Terrain cells | Stairs up / down |
|---|---|---|---:|---:|---|
| `vel_rough_v4_safe/10950` | 0.2 m/s / 4 of 16 | 0.4 m/s / 9 / 4 of 16 | 3.7 m | 23 / 36 | 8-11 / 8-11 cm |
| **`vel_push_v4/16050`** (the default walker) | **0.8 m/s / 13 of 16** | **0.8 m/s / 12 / 7 of 16** | 3.7 m | 23 / 36 | 5-8 / 5-8 cm |
| `vel_push_hard_v4/16050` | 0.8 m/s / 15 of 16 | 0.8 m/s / 14 / 7 of 16 | 2.4-2.8 m | 21 / 36 | none / 14-17 cm |
| `vel_scratch_v4/4800` | 0.6 m/s / 5 of 16 | 0.6 m/s / 0 / 0 of 16 | 2.7 m | 14 / 36 | none / 5-8 cm |

Machine-readable: [results/walkers.csv](results/walkers.csv). The policies are on
[Hugging Face](https://huggingface.co/Hyperspawn/dropbear-wbc).

## Results: builds

| Build | Walker (`vel_push_v4`, replayed) | Library tracker (`lib_v4_safe`, 138 clips) | Hardest motor |
|---|---|---|---|
| Build B (no hands) | pushes: walking survives 86-90 %, standing 84-89 % | 98 clips without a fall | ankles: X8 Pro 1.43 typical / 1.84 hardest (at its peak) |
| **v2, the final actuators** (1 kg hands) | ankles 0.37-0.52 rated, knee 0.55-0.64; pushes walking 91 %, standing 80 %; falls about 1 run in 20, mostly on the sideways step (hand mass on a walker trained without hands) | 92-97 clips | knee and hip pitch on squats, ankle B on walking turns: 1.0-1.21 on the hardest clip only (0.63-0.83 with the heat-aware tracker) |

The v2 retrain with hands is next; this table gets its row when it lands.

## What this does not prove

- Every result is simulation on the motor twin (datasheet motors, the closed-loop plant): nothing has run on the robot.
  The twin's known gaps are listed in [dropbear_sim2real](https://github.com/Hyperspawn/dropbear_sim2real).
- Push and terrain are one deterministic run per cell, so neighbouring cells can disagree.
- The walkers are blind (no height scan). Stairs above about 10 cm need a seeing walker and more knee travel.

## How it fits

Part of **Learning and control** (Training, policies, teleop and the control stack). Hub: [dropbear-wbc](https://github.com/Hyperspawn/dropbear-wbc). Neighbours: [dropbear-wbc](https://github.com/Hyperspawn/dropbear-wbc), [dropbear_motions](https://github.com/Hyperspawn/dropbear_motions), [dropbear-locomotion](https://github.com/Hyperspawn/dropbear-locomotion), [dropbear-research](https://github.com/Hyperspawn/dropbear-research), [dropbear_control](https://github.com/Hyperspawn/dropbear_control), [dropbear_teleop](https://github.com/Hyperspawn/dropbear_teleop), [dropbear_sim2real](https://github.com/Hyperspawn/dropbear_sim2real), [llm-control](https://github.com/Hyperspawn/llm-control).
The whole ecosystem: [Dropbear](https://github.com/Hyperspawn/Dropbear) (start there) · docs: [dropbear_docs](https://github.com/Hyperspawn/dropbear_docs).

## Credits

The benchmark scripts and every result: dropbear-wbc (scripts/robustness_bench.py, tools/telemetry_issue_scan.py, tools/motion_fidelity.py, docs/RESULTS.md).

## Licence

Code: [PolyForm Noncommercial 1.0.0](LICENSE). Everything else (CAD, models, docs, images, video, data, weights): [CC BY-NC-SA 4.0](LICENSE-ASSETS). Noncommercial use, sharing and remixing are welcome; commercial use needs a license from [Hyperspawn](https://hyperspawn.co) (priyanshu@hyperspawn.co). Files published here before 2026-11-30 keep the MIT licence they were published under (LICENSE-2025). "Dropbear" and "Hyperspawn" are trademarks: see [TRADEMARKS.md](TRADEMARKS.md).
