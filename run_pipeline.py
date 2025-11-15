#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

ROOT_DIR = Path(__file__).resolve().parent

STAGES: Dict[str, Dict[str, str]] = {
    "import": {
        "script": "ReadOT4ET.py",
        "description": "Import operations from Excel into the SQLite database.",
    },
    "portfolio": {
        "script": "HTTP-Req_PORTFOLIO.py",
        "description": "Fetch latest MOEX data and refresh Final_Portfolio/PORTFEL.xlsx.",
    },
    "analysis": {
        "script": "ANALIZ_VTB.py",
        "description": "Build analytics and export OUTPUT_Analiz_portfolio.xlsx.",
    },
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the Rapot_VTB pipeline in one command."
    )
    parser.add_argument(
        "--stages",
        nargs="+",
        metavar="NAME",
        choices=["all", *STAGES.keys()],
        default=["all"],
        help="Stages to run (default: all).",
    )
    parser.add_argument(
        "--continue-on-error",
        action="store_true",
        help="Run remaining stages even if a prior stage fails.",
    )
    return parser.parse_args()


def resolve_stages(selected: List[str]) -> List[str]:
    if "all" in selected:
        return list(STAGES.keys())
    ordered = []
    for name in STAGES:
        if name in selected:
            ordered.append(name)
    return ordered


def run_stage(name: str) -> None:
    meta = STAGES[name]
    script_path = ROOT_DIR / meta["script"]
    if not script_path.exists():
        raise FileNotFoundError(f"Script not found for stage '{name}': {script_path}")
    print(f"[{name}] Starting: {meta['description']}")
    subprocess.run([sys.executable, str(script_path)], check=True)
    print(f"[{name}] Completed successfully.")


def main() -> None:
    args = parse_args()
    stages = resolve_stages([stage.lower() for stage in args.stages])
    if not stages:
        print("No stages selected. Nothing to do.")
        return
    for stage in stages:
        try:
            run_stage(stage)
        except subprocess.CalledProcessError as exc:
            print(f"[{stage}] Failed with exit code {exc.returncode}.")
            if not args.continue_on_error:
                raise SystemExit(exc.returncode)
        except Exception as exc:
            print(f"[{stage}] Failed: {exc}")
            if not args.continue_on_error:
                raise SystemExit(1)


if __name__ == "__main__":
    main()

