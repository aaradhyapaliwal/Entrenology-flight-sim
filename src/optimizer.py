"""
optimizer.py - Searches and finds the optimal gravity-turn kick angle
for ANY rocket in our library to put it safely into orbit.
"""
import math
from rocket_specs import GENERIC_2STAGE, ELECTRON, FALCON_9

MU, RE, G0 = 3.986e14, 6371000.0, 9.80665


def air_density(h):
    return 1.225 * math.exp(-h / 8500)


def simulate_orbit(rocket, kick=3.05, dt=0.1):
    stages = rocket["stages"]
    payload = rocket["payload"]
    cd = rocket["cd"]
    area = rocket["area"]

    x, y, vx, vy = 0.0, RE, 0.0, 0.0
    t, stage, fuel = 0.0, 0, stages[0]["fuel"]

    while t < 3000:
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

        # Crash check
        if h < 0:
            return 0.0, h, False

        # Staging
        if fuel <= 0:
            if stage < len(stages) - 1:
                stage += 1
                fuel = stages[stage]["fuel"]
            else:
                break

    r = math.hypot(x, y)
    h = r - RE
    v = math.hypot(vx, vy)
    orbital_speed_needed = math.sqrt(MU / r)
    success = (v >= orbital_speed_needed * 0.99) and (h >= 100000)  # Must be above 100km atmosphere!
    return v, h, success


def find_optimal_kick_for_rocket(rocket, angle_min=0.5, angle_max=6.0, step=0.05):
    """
    Scans a range of kick angles to find the best angle that puts the rocket in orbit.
    """
    print(f"\n=======================================================")
    print(f"  Optimizing Launch Angle for: {rocket['name']}")
    print(f"  Payload: {rocket['payload']} kg | Search range: {angle_min}° to {angle_max}°")
    print(f"=======================================================")

    best_kick = None
    best_v = -1.0
    best_h = 0.0
    best_success = False

    steps = int((angle_max - angle_min) / step) + 1
    for i in range(steps):
        kick = angle_min + i * step
        v, h, success = simulate_orbit(rocket, kick=kick, dt=0.1)

        if success and v > best_v:
            best_kick = kick
            best_v = v
            best_h = h
            best_success = True

    if best_success:
        orbital_needed = math.sqrt(MU / (RE + best_h))
        print(f"  [RESULT]: SUCCESS - IN ORBIT!")
        print(f"  Optimal Kick Angle : {best_kick:.2f}°")
        print(f"  Final Altitude     : {best_h / 1000:.1f} km")
        print(f"  Burnout Speed      : {best_v:.0f} m/s (Needed: {orbital_needed:.0f} m/s)")
    else:
        print(f"  [RESULT]: No orbit achieved in {angle_min}° - {angle_max}° range.")
    return best_kick


if __name__ == "__main__":
    # Test our optimizer on both the generic rocket and the real Falcon 9 & Electron!
    find_optimal_kick_for_rocket(GENERIC_2STAGE, angle_min=2.0, angle_max=4.0, step=0.05)
    find_optimal_kick_for_rocket(ELECTRON, angle_min=2.5, angle_max=5.5, step=0.05)
    find_optimal_kick_for_rocket(FALCON_9, angle_min=0.5, angle_max=3.0, step=0.05)
