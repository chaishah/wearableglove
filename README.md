# Virtual Glove MVP (Software-Only)

A lightweight Python + Streamlit simulation of the wearable glove "Gateway Pattern". It
creates dummy quaternion and pressure data for 12 sensors (six per hand) and visualizes
it in a web dashboard. This lets you validate data handling and UI flows without waiting
for hardware.

## Getting started

1. Install dependencies (preferably in a virtualenv):
   ```bash
   pip install streamlit plotly pandas
   ```
2. Launch the dashboard:
   ```bash
   streamlit run app.py
   ```

The UI auto-refreshes at the selected rate (1–30 Hz) and exposes the latest packet as
JSON for quick inspection or downstream integration tests.

## Components

- `virtual_glove.py` — Generates normalized quaternion orientation and smooth pressure
  readings via sine waves to mimic open/close hand cycles.
- `app.py` — Streamlit dashboard that renders per-hand tables, pressure bar charts, and
  the raw JSON packet.

## Sample output

A generated packet mirrors the target gateway payload shape:

```json
{
  "device_id": "VIRTUAL_GLOVE_MVP",
  "timestamp": 1715860231.45,
  "hands": {
    "left": {
      "thumb": {
        "pressure_percent": 84,
        "quaternion": {"w": 0.92, "x": 0.11, "y": -0.04, "z": 0.34}
      },
      "wrist_ref": {
        "pressure_percent": 0,
        "quaternion": {"w": 1.0, "x": 0.0, "y": 0.0, "z": 0.0}
      }
    },
    "right": {
      "thumb": {
        "pressure_percent": 50,
        "quaternion": {"w": 0.91, "x": 0.12, "y": 0.04, "z": -0.30}
      }
    }
  }
}
```

Quaternion ordering strictly follows `(w, x, y, z)` to avoid gimbal lock and matches the
structure described in the MVP research document.
