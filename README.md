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

## Notes

- If you are on macOS, the app will briefly use the `say` command for a TTS cue when computing the next green time.
- All sprite assets are under `images/` and are loaded at runtime; ensure this folder remains next to `simulation.py`.
- Press the window close button to exit early.
