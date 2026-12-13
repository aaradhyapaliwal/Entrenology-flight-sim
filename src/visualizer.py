import os
import math
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend so it saves to disk cleanly
import matplotlib.pyplot as plt

MU, RE, G0 = 3.986e14, 6371000.0, 9.80665

STAGES = [dict(fuel=27000, dry=2600, thrust=480e3, isp=290),
          dict(fuel=4200,  dry=450,  thrust=60e3,  isp=340)]
PAYLOAD, CD, AREA = 750, 0.4, 1.4


def air_density(h):
    return 1.225 * math.exp(-h / 8500)


def run_full_simulation(kick=3.05, dt=0.05):
    """
    Runs the full trajectory simulation and records every time-step point.
    """
    x, y, vx, vy = 0.0, RE, 0.0, 0.0
    t, stage, fuel = 0.0, 0, STAGES[0]["fuel"]
    trajectory = []

    while t < 3000:
        s = STAGES[stage]
        mass = PAYLOAD + fuel + s["dry"] + sum(n["fuel"] + n["dry"] for n in STAGES[stage + 1:])
        r = math.hypot(x, y)
        h = r - RE
        v = math.hypot(vx, vy)
        ux, uy = x / r, y / r
        ex, ey = uy, -ux

        if t < 20:
            a = math.radians(kick) if t >= 12 else 0
            dx, dy = math.cos(a) * ux + math.sin(a) * ex, math.cos(a) * uy + math.sin(a) * ey
        else:
            dx, dy = vx / v, vy / v

        F = s["thrust"] if fuel > 0 else 0
        D = 0.5 * air_density(h) * v * v * CD * AREA
        g = MU / r ** 2

        vx += ((F * dx - D * vx / max(v, 1e-9)) / mass - g * ux) * dt
        vy += ((F * dy - D * vy / max(v, 1e-9)) / mass - g * uy) * dt
        x += vx * dt
        y += vy * dt
        t += dt
        fuel -= F / (s["isp"] * G0) * dt

        trajectory.append({"t": t, "h": h, "v": v, "x": x, "stage": stage})

        if fuel <= 0 and stage == 0:
            stage, fuel = 1, STAGES[1]["fuel"]
        elif fuel <= 0 or h < 0:
            break

    return trajectory


def generate_trajectory_plot():
    print("Running trajectory simulation for visualization...")

    # Ensure the outputs directory exists before saving
    os.makedirs("outputs", exist_ok=True)

    pts = run_full_simulation(kick=3.05, dt=0.05)

    times = [p["t"] for p in pts]
    altitudes = [p["h"] / 1000 for p in pts]  # in km
    velocities = [p["v"] for p in pts]         # in m/s

    # Create a 2-panel engineering plot
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 8), sharex=True)

    # Panel 1: Altitude over time
    ax1.plot(times, altitudes, color="#1f77b4", lw=2)
    ax1.set_ylabel("Altitude (km)")
    ax1.set_title("Rocket Ascent Telemetry (Kick Angle = 3.05°)")
    ax1.grid(True, alpha=0.3)

    # Panel 2: Velocity over time
    ax2.plot(times, velocities, color="#d62728", lw=2)
    ax2.set_xlabel("Time (seconds)")
    ax2.set_ylabel("Velocity (m/s)")
    ax2.grid(True, alpha=0.3)

    fig.tight_layout()
    output_path = "outputs/flight_telemetry.png"
    fig.savefig(output_path, dpi=150)
    print(f"Success! Graph saved to {output_path}")

if __name__ == "__main__":
    generate_trajectory_plot()