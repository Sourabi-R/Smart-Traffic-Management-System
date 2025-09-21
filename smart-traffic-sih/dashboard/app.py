# dashboard/app.py
import streamlit as st
import time
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sys, os

# ensure project root is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from simulator.traffic_sim import CitySimulator
from models.predictor import train_or_load, predict_counts
from models.optimizer import baseline_controller, adaptive_controller, coordinated_green_wave

st.set_page_config(page_title="Smart Traffic Dashboard", layout="wide")

st.title("🚦 Smart Traffic Management Dashboard")

# Sidebar controls
st.sidebar.header("Simulation Controls")
sim_duration = st.sidebar.slider("Simulation Duration (steps)", 10, 200, 50)
refresh_rate = st.sidebar.slider("UI Refresh Rate (seconds)", 0.5, 5.0, 1.0)

# Load predictor model
predictor_model = train_or_load(force_train=False)

# Initialize simulator
city = CitySimulator(num_intersections=2)

# Collect results
history = []

progress_bar = st.progress(0)
status_text = st.empty()
placeholder = st.empty()

for step in range(sim_duration):
    # simulate traffic update
    city.step()

    # get current lane counts
    cur_counts = city.get_lane_counts()

    # predict next 30s counts
    preds = predict_counts(predictor_model, cur_counts)

    # apply simple controller
    signals = adaptive_controller(cur_counts, preds)

    # log results
    history.append({
        "step": step,
        "counts": cur_counts,
        "preds": preds,
        "signals": signals,
    })

    # --- Visualization ---
    with placeholder.container():
        st.subheader(f"Step {step+1}/{sim_duration}")

        cols = st.columns(len(cur_counts))
        for idx, (inter, dmap) in enumerate(cur_counts.items()):
            with cols[idx]:
                st.markdown(f"### Intersection {inter}")
                df_display = pd.DataFrame({
                    "Lane": list(dmap.keys()),
                    "Current Count": list(dmap.values()),
                    "Predicted (30s)": [preds[inter][d] for d in dmap.keys()],
                    "Signal": [signals[inter][d] for d in dmap.keys()],
                })
                st.dataframe(df_display, use_container_width=True)

        # Plot overall counts
        all_counts = [sum(dmap.values()) for _, dmap in cur_counts.items()]
        all_preds = [sum(preds[inter].values()) for inter in preds]

        fig, ax = plt.subplots()
        ax.bar(range(len(all_counts)), all_counts, label="Current", alpha=0.7)
        ax.bar(range(len(all_preds)), all_preds, label="Predicted", alpha=0.7)
        ax.set_xticks(range(len(all_counts)))
        ax.set_xticklabels([f"Inter {i}" for i in cur_counts.keys()])
        ax.set_ylabel("Vehicle Count")
        ax.legend()
        st.pyplot(fig)

    progress_bar.progress((step+1)/sim_duration)
    status_text.text(f"Running simulation... step {step+1}/{sim_duration}")

    time.sleep(refresh_rate)

st.success("Simulation finished ✅")
