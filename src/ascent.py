# ascent.py - fly a multi-stage rocket from launch pad into orbit
import math
from rocket_specs import GENERIC_2STAGE, FALCON_9, ELECTRON
MU, RE, G0 = 3.986e14, 6371000.0, 9.80665
def air_density(h):
    return 1.225 * math.exp(-h / 8500)

def fly(rocket=GENERIC_2STAGE, kick=3.05, dt=0.5):
    """
    Simulates rocket ascent given a rocket specification dict and kick angle.
    Returns:
        (t, h, v): final burnout time (s), altitude (m), velocity (m/s)
    """
    stages = rocket["stages"]
    payload = rocket["payload"]
    cd = rocket["cd"]
    area = rocket["area"]

    x, y, vx, vy = 0.0, RE, 0.0, 0.0
    t, stage, fuel = 0.0, 0, stages[0]["fuel"]

    while True:
        s = stages[stage]
        remaining_stages_mass = sum(n["fuel"] + n["dry"] for n in stages[stage + 1:])
        mass = payload + fuel + s["dry"] + remaining_stages_mass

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

        if fuel <= 0 and stage < len(stages) - 1:
            stage += 1
            fuel = stages[stage]["fuel"]
        elif fuel <= 0 or h < 0:
            return t, h, v


if __name__ == "__main__":
    # Test all 3 rockets
    for rkt in [GENERIC_2STAGE, ELECTRON, FALCON_9]:
        print(f"\n--- Simulating: {rkt['name']} ---")
        t, h, v = fly(rocket=rkt, kick=3.05)
        need = math.sqrt(MU / (RE + h))
        print(f"Engines off after {t:.0f} s at {h/1000:.1f} km, speed {v:.0f} m/s")
        print(f"Orbit speed at {h/1000:.0f} km: {need:.0f} m/s ->",
              "IN ORBIT" if v >= need * 0.99 else "Falls back (needs kick angle tuning)")
