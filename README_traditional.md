# Traditional Traffic Signal Simulation

This script simulates a traditional traffic signal system where each signal is assigned a fixed green time of 60 seconds, regardless of the number of vehicles present. It uses the same assets and structure as the AI-based simulation.

## How to Run

1. Make sure you have installed the requirements:
   ```powershell
   python -m pip install -r requirements.txt
   ```
2. Run the simulation:
   ```powershell
   python simulation_traditional.py
   ```

## Notes
- All images must remain in the `images/` folder next to this script.
- The simulation logic is similar to `simulation.py` but uses a fixed green time for all signals.
