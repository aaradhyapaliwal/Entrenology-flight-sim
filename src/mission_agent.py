"""
mission_agent.py - Autonomous Rocket Flight Mission Controller with Max-Q Stress Analysis.
"""
import math
import copy
from rocket_specs import GENERIC_2STAGE, ELECTRON, FALCON_9
from ascent import fly

MU, RE, G0 = 3.986e14, 6371000.0, 9.80665


class RocketFlightControllerAgent:
    """
    Autonomous Controller Agent with structural load (Max-Q) analysis.
    """

    def __init__(self, rocket_spec):
        self.base_spec = rocket_spec
        self.name = rocket_spec["name"]
        print(f"\n[AGENT INITIALIZED] Mission Controller for: {self.name}")

    def tool_run_flight_test(self, payload_kg: float, kick_deg: float):
        """Tool: Flies the rocket and tracks Max-Q (maximum aerodynamic pressure)."""
        stages = self.base_spec["stages"]
        payload = payload_kg
        cd = self.base_spec["cd"]
        area = self.base_spec["area"]

        x, y, vx, vy = 0.0, RE, 0.0, 0.0
        t, stage, fuel = 0.0, 0, stages[0]["fuel"]
        dt = 0.1

        max_q = 0.0  # Maximum dynamic pressure tracker

        while t < 3000:
            s = stages[stage]
            rem_mass = sum(n["fuel"] + n["dry"] for n in stages[stage + 1:])
            mass = payload + fuel + s["dry"] + rem_mass

            r = math.hypot(x, y)
            h = r - RE
            v = math.hypot(vx, vy)

            # Calculate Dynamic Pressure: Q = 0.5 * rho * v^2
            rho = 1.225 * math.exp(-h / 8500) if h >= 0 else 1.225
            q = 0.5 * rho * (v ** 2)
            if q > max_q:
                max_q = q

            # ABORT CHECK
            if q > 85000: # Critical structural failure limit
                return {
                    "success": False,
                    "reason": f"MISSION ABORTED: Structural integrity failure at Max-Q ({round(q, 0)} Pa)"
                }


            ux, uy = x / r, y / r
            ex, ey = uy, -ux

            if t < 20:
                a = math.radians(kick_deg) if t >= 12 else 0
                dx = math.cos(a) * ux + math.sin(a) * ex
                dy = math.cos(a) * uy + math.sin(a) * ey
            else:
                dx, dy = vx / max(v, 1e-9), vy / max(v, 1e-9)

            F = s["thrust"] if fuel > 0 else 0
            D = 0.5 * rho * v * v * cd * area
            g = MU / (r ** 2)

            vx += ((F * dx - D * vx / max(v, 1e-9)) / mass - g * ux) * dt
            vy += ((F * dy - D * vy / max(v, 1e-9)) / mass - g * uy) * dt
            x += vx * dt
            y += vy * dt
            t += dt
            fuel -= F / (s["isp"] * G0) * dt

            if h < 0:
                return {
                    "success": False,
                    "reason": "Crash into terrain"
                }

            if fuel <= 0:
                if stage < len(stages) - 1:
                    stage += 1
                    fuel = stages[stage]["fuel"]
                else:
                    break

        r = math.hypot(x, y)
        h = r - RE
        v = math.hypot(vx, vy)
        orbital_speed = math.sqrt(MU / r)
        reached_orbit = (v >= orbital_speed * 0.99) and (h >= 100000.0)

        # Structural limit check (Example: 65,000 Pa limit for safety)
        structural_failure = max_q > 65000.0

        return {
            "payload_kg": payload_kg,
            "kick_deg": kick_deg,
            "burnout_time_s": round(t, 1),
            "altitude_km": round(h / 1000.0, 1),
            "speed_ms": round(v, 1),
            "orbit_speed_needed": round(orbital_speed, 1),
            "max_q_pa": round(max_q, 1),
            "structural_warning": structural_failure,
            "success": reached_orbit and not structural_failure
        }

    def tool_find_best_kick(self, payload_kg: float, min_angle: float = 0.5, max_angle: float = 4.5):
        best_run = None
        angle = min_angle
        step = 0.05

        while angle <= max_angle:
            res = self.tool_run_flight_test(payload_kg=payload_kg, kick_deg=angle)
            if res.get("success", False):
                if best_run is None or res["speed_ms"] > best_run["speed_ms"]:
                    best_run = res
            angle = round(angle + step, 2)

        return best_run

    def evaluate_mission(self, target_payload_kg: float):
        print(f"\n>>> AGENT GOAL: Evaluate {self.name} for payload = {target_payload_kg:,} kg with Max-Q Stress Analysis.")
        best_profile = self.tool_find_best_kick(target_payload_kg)

        if best_profile:
            print(f"\n=======================================================")
            print(f"  [MISSION AGENT REPORT: SUCCESS & STRUCTURALLY SOUND]")
            print(f"  Rocket:            {self.name}")
            print(f"  Target Payload:    {target_payload_kg:,} kg")
            print(f"  Optimal Kick:      {best_profile['kick_deg']}°")
            print(f"  Final Altitude:    {best_profile['altitude_km']} km")
            print(f"  Burnout Speed:     {best_profile['speed_ms']} m/s")
            print(f"  Peak Stress (Max-Q): {best_profile['max_q_pa']:,.0f} Pa")
            print(f"  Structural Status: PASSED (Under safe limit)")
            print(f"=======================================================\n")
            return True
        else:
            print(f"\n=======================================================")
            print(f"  [MISSION AGENT REPORT: MISSION FAILED / UNSAFE]")
            print(f"  Reason: Exceeded structural stress limits or failed to reach orbital velocity.")
            print(f"=======================================================\n")
            return False


if __name__ == "__main__":
    import sys

    # Read selected rocket from command-line argument (default to FALCON_9)
    rocket_choice = sys.argv[1] if len(sys.argv) > 1 else "FALCON_9"

    specs_map = {
        "FALCON_9": (FALCON_9, 16000),
        "ELECTRON": (ELECTRON, 250),
        "GENERIC_2STAGE": (GENERIC_2STAGE, 750)
    }

    selected_spec, target_payload = specs_map.get(rocket_choice, (FALCON_9, 16000))

    agent = RocketFlightControllerAgent(selected_spec)
    agent.evaluate_mission(target_payload_kg=target_payload)
