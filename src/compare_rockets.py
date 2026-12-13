"""
compare_rockets.py - Generates a side-by-side comparative flight trajectory plot
for all calibrated rockets (Generic 2-Stage vs SpaceX Falcon 9).
"""
import math
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from rocket_specs import GENERIC_2STAGE, FALCON_9

MU, RE, G0 = 3.986e14, 6371000.0, 9.80665


def air_density(h):
    return 1.225 * math.exp(-h / 8500)


def trace_trajectory(rocket, kick, dt=0.2):
    stages = rocket["stages"]
    payload = rocket["payload"]
    cd = rocket["cd"]
    area = rocket["area"]

    x, y, vx, vy = 0.0, RE, 0.0, 0.0
    t, stage, fuel = 0.0, 0, stages[0]["fuel"]
    downrange_list = []
    altitude_list = []
    velocity_list = []
    stage_cutoffs = []

    while t < 2000:
        s = stages[stage]
        rem_mass = sum(n["fuel"] + n["dry"] for n in stages[stage + 1:])
        mass = payload + fuel + s["dry"] + rem_mass

        r = math.hypot(x, y)
        h = r - RE
        v = math.hypot(vx, vy)
        ux, uy = x / r, y / r
        ex, ey = uy, -ux

        if t < 20:
            a = math.radians(kick) if t >= 12 else 0
            dx = math.cos(a) * ux + math.sin(a) * ex
            dy = math.cos(a) * uy + math.sin(a) * ey
        else:
            dx, dy = vx / v, vy / v

        F = s["thrust"] if fuel > 0 else 0
        D = 0.5 * air_density(h) * v * v * cd * area
        g = MU / (r ** 2)

        vx += ((F * dx - D * vx / max(v, 1e-9)) / mass - g * ux) * dt
        vy += ((F * dy - D * vy / max(v, 1e-9)) / mass - g * uy) * dt
        x += vx * dt
        y += vy * dt
        t += dt
        fuel -= F / (s["isp"] * G0) * dt

        downrange_list.append(x / 1000.0)
        altitude_list.append(h / 1000.0)
        velocity_list.append(v)

        if h < 0:
            break

        if fuel <= 0:
            if stage < len(stages) - 1:
                stage_cutoffs.append((x / 1000.0, h / 1000.0))
                stage += 1
                fuel = stages[stage]["fuel"]
            else:
                break

    return downrange_list, altitude_list, velocity_list, stage_cutoffs


def generate_comparison_plot():
    os.makedirs("outputs", exist_ok=True)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))

    configs = [
        {"rocket": GENERIC_2STAGE, "kick": 3.30, "color": "#2980b9"},
        {"rocket": FALCON_9,       "kick": 1.55, "color": "#e67e22"},
    ]

    # Kármán line (100 km) edge of space reference
    ax1.axhline(100, color="gray", linestyle="--", alpha=0.6, label="Kármán line (100 km)")

    for cfg in configs:
        rkt = cfg["rocket"]
        kick = cfg["kick"]
        xs, hs, vs, cuts = trace_trajectory(rkt, kick=kick)
        name = rkt["name"]

        # Plot 1: Altitude vs Downrange
        lbl = f"{name} (Kick: {kick:.2f}°, Payload: {rkt['payload']:,} kg)"
        ax1.plot(xs, hs, label=lbl, color=cfg["color"], lw=2.2)
        if cuts:
            cx, cy = cuts[0]
            ax1.scatter([cx], [cy], color=cfg["color"], s=45, zorder=4)
            ax1.annotate(f"Stage 1 Cutoff", (cx, cy), textcoords="offset points",
                         xytext=(-20, 10), fontsize=8, color=cfg["color"])

        # Plot 2: Velocity vs Downrange
        orbital_needed = math.sqrt(MU / (RE + hs[-1] * 1000.0))
        ax2.plot(xs, vs, label=f"{name} (Final: {vs[-1]:.0f} m/s | Target: {orbital_needed:.0f} m/s)",
                 color=cfg["color"], lw=2.0)

    ax1.set_title("Calibrated Rocket Ascent Comparison: Generic vs SpaceX Falcon 9", fontsize=12, fontweight="bold")
    ax1.set_ylabel("Altitude (km)")
    ax1.set_ylim(0, 200)
    ax1.grid(True, alpha=0.3)
    ax1.legend(loc="upper left")

    ax2.set_xlabel("Downrange Distance (km)")
    ax2.set_ylabel("Velocity (m/s)")
    ax2.grid(True, alpha=0.3)
    ax2.legend(loc="upper left")

    fig.tight_layout()
    output_path = os.path.join("outputs", "calibrated_comparison.png")
    fig.savefig(output_path, dpi=150)
    print(f"Comparison plot saved successfully to: {output_path}")


if __name__ == "__main__":
    generate_comparison_plot()
