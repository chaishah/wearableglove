"""Virtual glove data generator for simulating IMU quaternions and FSR pressure.

This module produces synthetic packets that mirror the firmware's expected
structure for two hands, each with six sensors (five fingers and one wrist
reference). Quaternions are normalized and use the (w, x, y, z) ordering to
avoid gimbal lock.
"""

from __future__ import annotations

import math
import time
from typing import Dict, Tuple

DEVICE_ID = "VIRTUAL_GLOVE_MVP"
SENSORS: Tuple[str, ...] = ("thumb", "index", "middle", "ring", "pinky", "wrist_ref")
HANDS: Tuple[str, ...] = ("left", "right")


def _pressure_value(timestamp: float, offset: int) -> int:
    """Generate a smooth pressure value in the 0-100 range using a sine wave."""
    return int(abs(math.sin(timestamp + offset)) * 100)


def _quaternion(timestamp: float) -> Dict[str, float]:
    """Generate a normalized quaternion (w, x, y, z).

    The components evolve slowly over time to mimic natural hand rotation.
    """

    w = math.cos(timestamp * 0.5)
    x = math.sin(timestamp * 0.5) * 0.5
    y = math.sin(timestamp * 0.3) * 0.5
    z = math.sin(timestamp * 0.1) * 0.5

    norm = math.sqrt(w * w + x * x + y * y + z * z)

    return {
        "w": round(w / norm, 4),
        "x": round(x / norm, 4),
        "y": round(y / norm, 4),
        "z": round(z / norm, 4),
    }


def generate_dummy_packet(timestamp: float | None = None, *, device_id: str = DEVICE_ID) -> Dict:
    """Build a data packet for both hands using quaternion orientation and pressure.

    Args:
        timestamp: Optional explicit timestamp (seconds). Defaults to ``time.time()``.
        device_id: Identifier to include in the packet.

    Returns:
        A dictionary with the device id, timestamp, and nested hand/sensor data.
    """

    ts = timestamp if timestamp is not None else time.time()
    hands: Dict[str, Dict[str, Dict[str, float | Dict[str, float]]]] = {}

    for hand in HANDS:
        sensor_payload: Dict[str, Dict[str, float | Dict[str, float]]] = {}
        for idx, sensor in enumerate(SENSORS):
            sensor_payload[sensor] = {
                "pressure_percent": _pressure_value(ts, idx),
                "quaternion": _quaternion(ts),
            }

        hands[hand] = sensor_payload

    return {
        "device_id": device_id,
        "timestamp": ts,
        "hands": hands,
    }


if __name__ == "__main__":
    import json

    print(json.dumps(generate_dummy_packet(), indent=2))
