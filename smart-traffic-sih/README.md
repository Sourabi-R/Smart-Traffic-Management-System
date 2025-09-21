Smart Traffic Management — SIH Demo
==================================

This project simulates a small urban grid of intersections and demonstrates an
Adaptive Green Wave traffic-signal scheme that uses short-term traffic prediction
to extend green times and coordinate signals between intersections.

How to run (Linux / Mac)
------------------------
1. Create virtualenv & install:
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt

2. Start the Streamlit dashboard:
   cd dashboard
   streamlit run app.py

   The dashboard contains controls to run baseline vs optimized simulations,
   shows real-time charts and metrics, and exports results.

Windows users: run the same commands in PowerShell with venv\Scripts\Activate.ps1

What you can demo
------------------
- Run a fixed-timer baseline simulation.
- Run the Adaptive Green Wave optimizer.
- Compare average travel times and see per-intersection queues.
- Show simulated ~10% (or more) improvement depending on parameters.

Files
-----
- simulator/traffic_sim.py: event-based synthetic traffic generator & simulator
- models/predictor.py: trains a RandomForest short-term predictor
- models/optimizer.py: optimization logic producing signal plans
- dashboard/app.py: Streamlit app to run & visualize

Notes
-----
This is a prototype for a competition demo. You can later swap the synthetic
simulator for SUMO or actual camera/sensor inputs.
