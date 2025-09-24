# Traffic Signal Simulation

A simple Pygame-based traffic intersection simulator that cycles signals and spawns vehicles from four directions with basic turn logic and adaptive green time.

## Prerequisites

- Python 3.9+ (tested with 3.13)
- Windows, macOS, or Linux with a display

## Setup

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Run

From the project directory:

```powershell
python simulation.py
```

A Pygame window titled "SIMULATION" should open. The console prints signal status and, after `simTime` seconds (default 300), prints summary stats and exits.

### Integrated mode (RL counts)

This repo also offers `integrated_simulation.py` which wraps the simulation and allows an external detection provider (e.g., your RL/YOLO pipeline) to feed live counts and ambulance presence.

Run with default simulated counts (same visuals):

```powershell
python integrated_simulation.py sim
```

Run expecting RL provider (you must register one in code before calling `run()`):

```powershell
python integrated_simulation.py rl
```

Provider function signature (example):

```python
from integrated_simulation import register_detection_provider, run

def provider(current_green_idx: int, next_green_idx: int) -> dict:
	# Example payload from YOLO/RL pipeline
	return {
		'counts': {
			'right': {'lane0': 1, 'lane1': 2, 'lane2': 0},
			'down':  {'lane0': 0, 'lane1': 1, 'lane2': 2},
			'left':  {'lane0': 0, 'lane1': 0, 'lane2': 0},
			'up':    {'lane0': 3, 'lane1': 1, 'lane2': 0},
		},
		'ambulance': {'direction': 'right', 'present': False},
	}

register_detection_provider(provider)
run()
```

Optional: set environment variables to post events to a local server:

```powershell
$env:POST_EVENTS = "1"; $env:EVENTS_URL = "http://localhost:5000/events"; python integrated_simulation.py sim
```

## Notes

- If you are on macOS, the app will briefly use the `say` command for a TTS cue when computing the next green time.
- All sprite assets are under `images/` and are loaded at runtime; ensure this folder remains next to `simulation.py`.
- Press the window close button to exit early.

## New features (dashboard-ready events)

This simulation emits structured JSON logs to stdout for future dashboard integration:

- ambulance_detected
	- Example: `{"ts": 1699999999.1, "event": "ambulance_detected", "direction": "right", "lane": 2}`
- emergency_cleared
	- Example: `{"ts": 1699999999.2, "event": "emergency_cleared", "previous_direction": "right"}`
- signal_changed
	- Example: `{"ts": 1699999999.3, "event": "signal_changed", "from": "up", "to": "right", "reason": "emergency_preemption"}`
- anomaly_detected (lead vehicle not moving > 20s while green)
	- Example: `{"ts": 1699999999.4, "event": "anomaly_detected", "direction": "left", "lane": 1, "vehicleClass": "car", "stopped_for_secs": 21.0}`
- asset_missing (non-fatal; ambulance asset fallback used)
	- Example: `{"ts": 1699999999.5, "event": "asset_missing", "path": "images/right/ambulance.png", "fallback": "images/right/car.png"}`

You can adapt these events into a Flask/Django/Streamlit app later by tailing stdout or importing and reading `EventLogger.events` in-process.
