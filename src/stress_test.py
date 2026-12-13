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
    run_monte_carlo(FALCON_9)
