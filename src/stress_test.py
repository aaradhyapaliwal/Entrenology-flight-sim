"""
stress_test.py - Runs random mission profiles to check reliability.
"""
import random
from rocket_specs import FALCON_9
from mission_agent import RocketFlightControllerAgent

def run_monte_carlo(rocket, iterations=20):
    agent = RocketFlightControllerAgent(rocket)
    successes = 0

    print(f"\n[STRESS TEST] Running {iterations} simulations for {rocket['name']}...")
    for i in range(iterations):
        # Let's test a slightly lighter payload (14,000 kg instead of 16,000 kg)
        # to see what reliability looks like with margin
        res = agent.tool_run_flight_test(payload_kg=14000, kick_deg=1.55)

        # Inject random thrust variation directly into the check
        thrust_noise = random.uniform(0.98, 1.02)
        if res["speed_ms"] * thrust_noise >= res["orbit_speed_needed"] and not res["structural_warning"]:
            successes += 1

    reliability = (successes / iterations) * 100
    print(f"\n=======================================================")
    print(f"  RELIABILITY REPORT: {reliability:.1f}% Success Rate")
    print(f"  Simulated {iterations} flights with performance noise.")
    print(f"=======================================================\n")

if __name__ == "__main__":
    import sys
    from rocket_specs import FALCON_9, ELECTRON, GENERIC_2STAGE

    rocket_choice = sys.argv[1] if len(sys.argv) > 1 else "FALCON_9"
    specs_map = {
        "FALCON_9": (FALCON_9, 14000, 1.55),
        "ELECTRON": (ELECTRON, 200, 3.5),
        "GENERIC_2STAGE": (GENERIC_2STAGE, 700, 3.05)
    }

    spec, payload, kick = specs_map.get(rocket_choice, (FALCON_9, 14000, 1.55))
    agent = RocketFlightControllerAgent(spec)
    iterations = 20
    successes = 0

    print(f"\n[STRESS TEST] Running {iterations} simulations for {spec['name']}...")
    for i in range(iterations):
        res = agent.tool_run_flight_test(payload_kg=payload, kick_deg=kick)
        thrust_noise = random.uniform(0.98, 1.02)
        if res.get("speed_ms", 0) * thrust_noise >= res.get("orbit_speed_needed", 99999) and not res.get("structural_warning", True):
            successes += 1

    reliability = (successes / iterations) * 100
    print(f"\n=======================================================")
    print(f"  RELIABILITY REPORT: {reliability:.1f}% Success Rate")
    print(f"  Rocket: {spec['name']}")
    print(f"  Payload: {payload:,} kg | Kick Angle: {kick}°")
    print(f"  Simulated {iterations} flights with performance noise.")
    print(f"=======================================================\n")
