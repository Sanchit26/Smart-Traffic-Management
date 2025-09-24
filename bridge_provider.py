"""
Bridge provider for integrating real-time CV lane counts with the Pygame simulation.

How it works:
- Reads the latest JSON object from smart-traiffic-sih2/data/ai_module/vehicle_counts.jsonl
- Maps it into the provider schema expected by integrated_simulation.register_detection_provider
- Runs the simulation in RL mode so green times are driven by real counts

Notes:
- This bridges counts into GREEN TIME decisions; it does not spawn/destroy exact sprites.
- If you want the simulation to show exactly N vehicles, we can add a queue-sync later.
"""

import os
import sys
import time
import json
from pathlib import Path
from typing import Dict, Any

# Resolve paths
THIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = THIS_DIR.parent  # Desktop
CV_COUNTS_PATH = (REPO_ROOT
                  / "smart-traiffic-sih2"
                  / "data"
                  / "ai_module"
                  / "vehicle_counts.jsonl")

# Import integrated simulation from the same folder
sys.path.insert(0, str(THIS_DIR))
import integrated_simulation as sim  # type: ignore


def read_latest_jsonl(path: Path) -> Dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        with path.open("r", encoding="utf-8") as f:
            lines = [ln.strip() for ln in f if ln.strip()]
            if not lines:
                return None
            return json.loads(lines[-1])
    except Exception as e:
        print(f"⚠️ Failed to read {path}: {e}")
        return None


def map_counts_to_provider_payload(latest: Dict[str, Any]) -> Dict[str, Any]:
    """
    Input (from cv_module): {"lane_counts": {"lane_1": N1, "lane_2": N2, ...}}

    Output (provider schema):
    {
      'counts': {
        'right': {'lane0': int, 'lane1': int, 'lane2': int},
        'down':  {...},
        'left':  {...},
        'up':    {...}
      },
      'ambulance': {'direction': 'right', 'present': False}
    }

    Assumptions:
    - Single camera watches the 'right' approach.
    - We map lane_1 -> lane0, lane_2 -> lane1, lane_3+ -> lane2 (aggregated).
    - Other directions default to zeros (can be extended later).
    """
    lane_counts = latest.get("lane_counts", {})

    # Normalize keys to numeric indices
    # lane_1 -> idx 0, lane_2 -> idx 1, lane_3 -> idx 2, lane_4+ -> idx 2 (aggregate)
    lanes = {k: int(v) for k, v in lane_counts.items()}
    lane0 = lanes.get("lane_1", 0)
    lane1 = lanes.get("lane_2", 0)
    # Aggregate any remaining lanes into lane2
    remaining = 0
    for i in range(3, 16):  # up to 15 lanes just in case
        remaining += lanes.get(f"lane_{i}", 0)
    lane2 = remaining

    zeros = {"lane0": 0, "lane1": 0, "lane2": 0}
    payload = {
        "counts": {
            "right": {"lane0": lane0, "lane1": lane1, "lane2": lane2},
            "down": zeros.copy(),
            "left": zeros.copy(),
            "up": zeros.copy(),
        },
        "ambulance": {"direction": "right", "present": False},
    }
    return payload


# Simple provider callable matching integrated_simulation.register_detection_provider signature
_last_payload: Dict[str, Any] | None = None
_last_mtime: float | None = None

def provider(current_green_idx: int, next_green_idx: int) -> Dict[str, Any]:
    global _last_payload, _last_mtime

    try:
        if CV_COUNTS_PATH.exists():
            st = CV_COUNTS_PATH.stat()
            if _last_mtime is None or st.st_mtime > _last_mtime:
                latest = read_latest_jsonl(CV_COUNTS_PATH)
                if latest:
                    _last_payload = map_counts_to_provider_payload(latest)
                    _last_mtime = st.st_mtime
    except Exception as e:
        print(f"⚠️ Provider error: {e}")

    # Fallback to zeros if nothing read yet
    if not _last_payload:
        _last_payload = {
            "counts": {
                "right": {"lane0": 0, "lane1": 0, "lane2": 0},
                "down":  {"lane0": 0, "lane1": 0, "lane2": 0},
                "left":  {"lane0": 0, "lane1": 0, "lane2": 0},
                "up":    {"lane0": 0, "lane1": 0, "lane2": 0},
            },
            "ambulance": {"direction": "right", "present": False},
        }

    return _last_payload


def main():
    # Force RL mode and register provider, then run
    sim.mode = "rl"
    sim.register_detection_provider(provider)

    print("🚦 Bridge running: reading CV counts -> driving simulation (RL mode)")
    print(f"📄 Watching: {CV_COUNTS_PATH}")
    sim.run()


if __name__ == "__main__":
    main()
