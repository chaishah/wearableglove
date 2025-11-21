"""Streamlit dashboard for the Virtual Glove MVP.

This app visualizes quaternion orientation and pressure values for 12 sensors
(6 per hand) using the synthetic data produced by ``virtual_glove.generate_dummy_packet``.
"""

from __future__ import annotations

import time

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from virtual_glove import HANDS, SENSORS, generate_dummy_packet

st.set_page_config(layout="wide", page_title="Virtual Glove MVP Monitor")
st.title("Medical Smart Glove: Kinematic & Kinetic Monitor")
st.markdown(
    """
    *Simulating 12-sensor array (6 IMU + 6 FSR per hand) based on MVP spec.*

    **Protocol:** BLE/MQTT Simulation | **Data Type:** Quaternions (w, x, y, z) & Pressure
    """
)

with st.sidebar:
    st.header("Simulation Controls")
    refresh_hz = st.slider("Refresh rate (Hz)", min_value=1, max_value=30, value=20)
    device_id = st.text_input("Device ID", value="VIRTUAL_GLOVE_MVP")
    st.caption(
        "Quaternions are normalized per sample to avoid gimbal lock while simulating "
        "hand rotation. Pressure uses a sine wave for open/close cycles."
    )

# Trigger periodic refreshes without a manual loop.
st.autorefresh(interval=int(1000 / refresh_hz), key="virtual-glove-refresh")

col_left, col_right = st.columns(2)


def _hand_dataframe(hand_data: dict) -> pd.DataFrame:
    rows = []
    for sensor in SENSORS:
        sensor_data = hand_data[sensor]
        quat = sensor_data["quaternion"]
        rows.append(
            {
                "Sensor": sensor,
                "Pressure (%)": sensor_data["pressure_percent"],
                "Q_w": quat["w"],
                "Q_x": quat["x"],
                "Q_y": quat["y"],
                "Q_z": quat["z"],
            }
        )

    return pd.DataFrame(rows)


def _pressure_chart(df: pd.DataFrame, title: str, color: str) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=df["Sensor"],
            y=df["Pressure (%)"],
            marker_color=color,
        )
    )
    fig.update_layout(title=title, yaxis_range=[0, 100], height=300, margin=dict(t=40, b=20))
    return fig


# Generate the latest packet and display it.
ts = time.time()
packet = generate_dummy_packet(ts, device_id=device_id)
st.caption(f"Packet timestamp: {packet['timestamp']:.3f} | Device: {packet['device_id']}")

hands_data = packet["hands"]

with col_left:
    st.subheader("Left Hand")
    df_left = _hand_dataframe(hands_data[HANDS[0]])
    st.dataframe(df_left, use_container_width=True, hide_index=True)
    st.plotly_chart(_pressure_chart(df_left, "Live Kinetic Pressure", "indianred"), use_container_width=True)

with col_right:
    st.subheader("Right Hand")
    df_right = _hand_dataframe(hands_data[HANDS[1]])
    st.dataframe(df_right, use_container_width=True, hide_index=True)
    st.plotly_chart(_pressure_chart(df_right, "Live Kinetic Pressure", "teal"), use_container_width=True)

with st.expander("Latest packet (JSON)"):
    st.json(packet, expanded=False)

st.info(
    "Update rate follows Streamlit reruns (Hz slider). Real hardware would push via "
    "BLE/MQTT at similar intervals; this simulates that gateway pattern without device dependencies."
)
