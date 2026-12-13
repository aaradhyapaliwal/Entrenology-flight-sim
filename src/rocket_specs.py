"""
rocket_specs.py - Library of real-world rocket specifications.
All units in SI (kg, N, seconds, meters).
"""
import math

# Generic Small Launcher (the original PDF rocket)
GENERIC_2STAGE = {
    "name": "Generic 2-Stage",
    "payload": 750,      # kg
    "cd": 0.4,
    "area": 1.4,         # m^2 (frontal area)
    "stages": [
        {"name": "Stage 1", "fuel": 27000, "dry": 2600, "thrust": 480e3, "isp": 290},
        {"name": "Stage 2", "fuel": 4200,  "dry": 450,  "thrust": 60e3,  "isp": 340},
    ],
}

# Rocket Lab - Electron (Small satellite launcher)
ELECTRON = {
    "name": "Rocket Lab Electron",
    "payload": 300,      # kg to LEO
    "cd": 0.35,
    "area": math.pi * (1.2 / 2) ** 2,  # 1.2m diameter -> ~1.13 m^2
    "stages": [
        {"name": "Rutherford x9", "fuel": 9250, "dry": 950, "thrust": 190e3, "isp": 311},
        {"name": "Rutherford Vac", "fuel": 2050, "dry": 250, "thrust": 25.8e3, "isp": 343},
    ],
}

# SpaceX - Falcon 9 v1.2 Block 5 (Medium/Heavy lifter, expendable mode)
FALCON_9 = {
    "name": "SpaceX Falcon 9",
    "payload": 15000,    # kg to LEO
    "cd": 0.30,
    "area": math.pi * (3.66 / 2) ** 2,  # 3.66m diameter -> ~10.52 m^2
    "stages": [
        {"name": "Merlin 1D x9", "fuel": 418000, "dry": 25600, "thrust": 7607e3, "isp": 282},
        {"name": "Merlin Vac",   "fuel": 111500, "dry": 4500,  "thrust": 934e3,  "isp": 348},
    ],
}
