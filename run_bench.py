"""Run a Dropbear benchmark with dropbear-wbc as the engine (this repository holds the protocols and results).

    python run_bench.py push    --checkpoint assets/policies/vel_push_v4/model_16050.pt
    python run_bench.py terrain --checkpoint assets/policies/vel_push_v4/model_16050.pt
    python run_bench.py gate    --telemetry logs/play/telemetry.npz
    python run_bench.py fidelity --pair <reference.npz> <rollout.npz>
    python run_bench.py push --checkpoint ... --dry        print the command only

DROPBEAR_WBC = a dropbear-wbc checkout (default ../dropbear-wbc); ISAAC_PYTHON = Isaac Sim's python (default
python.bat / python.sh found through ISAACSIM_PATH, else 'python'). Push and terrain need Isaac Lab 2.2; the gate and
fidelity scans need only numpy. Checkpoint and telemetry paths are relative to the dropbear-wbc checkout.
"""
from __future__ import annotations

import argparse
import os
import shlex
import subprocess
import sys
from pathlib import Path

WBC = Path(os.environ.get("DROPBEAR_WBC", Path(__file__).resolve().parent.parent / "dropbear-wbc"))


def isaac_python() -> str:
    if os.environ.get("ISAAC_PYTHON"):
        return os.environ["ISAAC_PYTHON"]
    base = os.environ.get("ISAACSIM_PATH")
    if base:
        for n in ("python.bat", "python.sh"):
            if (Path(base) / n).is_file():
                return str(Path(base) / n)
    return "python"


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("suite", choices=["push", "terrain", "gate", "fidelity"])
    ap.add_argument("--checkpoint")
    ap.add_argument("--telemetry")
    ap.add_argument("--pair", nargs=2, action="append")
    ap.add_argument("--hand_mass_kg", type=float, default=None, help="push / terrain: mass at each wrist (v2: 1.0)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--dry", action="store_true")
    a, extra = ap.parse_known_args()
    if not (WBC / "scripts").is_dir():
        raise SystemExit(f"no dropbear-wbc checkout at {WBC}: clone https://github.com/Hyperspawn/dropbear-wbc or set DROPBEAR_WBC")
    if a.suite in ("push", "terrain"):
        if not a.checkpoint:
            raise SystemExit("--checkpoint is required")
        out = a.out or f"logs/bench/{a.suite}_{Path(a.checkpoint).parent.name}_{Path(a.checkpoint).stem}.json"
        cmd = [isaac_python(), "-u", "scripts/robustness_bench.py", "--mode", a.suite, "--checkpoint", a.checkpoint,
               "--stop_model", "--out", out, "--headless"]
        if a.hand_mass_kg is not None:
            cmd += ["--hand_mass_kg", str(a.hand_mass_kg)]
    elif a.suite == "gate":
        if not a.telemetry:
            raise SystemExit("--telemetry is required")
        cmd = [sys.executable, "tools/telemetry_issue_scan.py", a.telemetry]
        if a.out:
            cmd += ["--json", a.out]
    else:
        if not a.pair:
            raise SystemExit("--pair <reference.npz> <rollout.npz> is required")
        cmd = [sys.executable, "tools/motion_fidelity.py"]
        for ref, roll in a.pair:
            cmd += ["--pair", ref, roll]
        if a.out:
            cmd += ["--json", a.out]
    cmd += extra
    print("in", WBC, ":", " ".join(shlex.quote(c) for c in cmd))
    if a.dry:
        return 0
    return subprocess.call(cmd, cwd=WBC)


if __name__ == "__main__":
    raise SystemExit(main())
