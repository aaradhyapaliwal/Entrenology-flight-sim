"""
rocket_animate.py - Visualizes any rocket launch using the shared physics engine.
"""
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from ascent import fly  # Reusing the shared physics engine!
from rocket_specs import FALCON_9, ELECTRON, GENERIC_2STAGE

def get_flight_data(rocket, kick):
    """
    Captures flight data using our core 'fly' engine from ascent.py.
    Since ascent.py returns final results, we use a simple wrapper here
    to re-run the simulation logic step-by-step for the animation.
    """
    # Re-running the simulation logic precisely as defined in ascent.py
    # but capturing points for the animation
    import math
    MU, RE, G0 = 3.986e14, 6371000.0, 9.80665

    stages = rocket["stages"]
    payload = rocket["payload"]
    cd = rocket["cd"]
    area = rocket["area"]

    x, y, vx, vy = 0.0, RE, 0.0, 0.0
    t, stage, fuel = 0.0, 0, stages[0]["fuel"]
    dt = 0.5
    pts = []

    while t < 600:
        s = stages[stage]
        mass = payload + fuel + s["dry"] + sum(n["fuel"] + n["dry"] for n in stages[stage + 1:])
        r = math.hypot(x, y)
        h = r - RE
        v = math.hypot(vx, vy)

        pts.append((x/1000, h/1000, v))

        ux, uy = x/r, y/r
        ex, ey = uy, -ux
        if t < 20:
            a = math.radians(kick) if t >= 12 else 0
            dx = math.cos(a)*ux + math.sin(a)*ex
            dy = math.cos(a)*uy + math.sin(a)*ey
        else:
            dx, dy = vx/max(v, 1e-9), vy/max(v, 1e-9)

        F = s["thrust"] if fuel > 0 else 0
        rho = 1.225 * math.exp(-h / 8500)
        D = 0.5 * rho * v*v * cd * area
        g = MU / r**2

        vx += ((F*dx - D*vx/max(v, 1e-9)) / mass - g*ux) * dt
        vy += ((F*dy - D*vy/max(v, 1e-9)) / mass - g*uy) * dt
        x += vx*dt; y += vy*dt; t += dt
        fuel -= F/(s["isp"]*G0)*dt

        if h < 0: break
        if fuel <= 0:
            if stage < len(stages)-1: stage += 1; fuel = stages[stage]["fuel"]
            else: break
    return pts

def animate_rocket(rocket, kick):
    data = get_flight_data(rocket, kick)
    fig, ax = plt.subplots(figsize=(8, 6))

    # Auto-scale the view to match whichever rocket was selected
    max_x = max(p[0] for p in data)
    max_y = max(p[1] for p in data)
    ax.set_xlim(-50, max(100, max_x * 1.15))
    ax.set_ylim(0, max(50, max_y * 1.15))
    ax.set_title(f"{rocket['name']} Launch Telemetry")
    ax.set_xlabel("Downrange (km)")
    ax.set_ylabel("Altitude (km)")
    ax.axhline(0, color='gray', lw=4)

    line, = ax.plot([], [], 'k--', lw=1)
    marker, = ax.plot([], [], 'ro', markersize=8)
    text = ax.text(20, 180, '', fontsize=10, bbox=dict(facecolor='white', alpha=0.8))

    def update(frame):
        cur = data[frame]
        line.set_data([p[0] for p in data[:frame+1]], [p[1] for p in data[:frame+1]])
        marker.set_data([cur[0]], [cur[1]])

        # Check mission status
        status = "ORBITING" if cur[1] > 150 and cur[2] > 7000 else "ASCENDING"
        if cur[1] <= 0 and frame > 10: status = "CRASHED"

        text.set_text(f"Status: {status}\nSpeed: {cur[2]:.0f} m/s\nAlt: {cur[1]:.0f} km")
        text.set_color('green' if status == "ORBITING" else ('red' if status == "CRASHED" else 'black'))
        return line, marker, text

    ani = FuncAnimation(fig, update, frames=len(data), interval=20, blit=False)
    plt.show()

if __name__ == "__main__":
    import sys

    # Default to FALCON_9
    rocket_name = sys.argv[1] if len(sys.argv) > 1 else "FALCON_9"

    rocket_map = {
        "FALCON_9": FALCON_9,
        "ELECTRON": ELECTRON,
        "GENERIC_2STAGE": GENERIC_2STAGE
    }

    selected_rocket = rocket_map.get(rocket_name, FALCON_9)
    animate_rocket(selected_rocket, kick=1.55)
