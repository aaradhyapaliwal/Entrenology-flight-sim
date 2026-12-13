"""
local_agent.py - A free, local, agentic loop that uses your simulation tools.
"""
from optimizer import simulate_orbit, find_optimal_kick

def run_agent(task_description):
    print(f"--- Agent Task: {task_description} ---")

    if "optimize" in task_description.lower():
        payload = 750
        if "900" in task_description: payload = 900
        print(f"Agent: I see an optimization task for {payload}kg. Running grid search...")
        best_kick = find_optimal_kick(payload=payload)

        # FIX: Check if we actually found a result before trying to print it
        if best_kick is not None:
            print(f"Agent complete: Optimal angle found is {best_kick:.3f}°")
        else:
            print("Agent complete: FAILED. The payload is too heavy for this rocket design.")
            print("Agent suggestion: Consider increasing fuel capacity or reducing payload.")

    elif "simulate" in task_description.lower() or "check" in task_description.lower():
        payload = 900 if "900" in task_description else 750
        print(f"Agent: I see a simulation task for {payload}kg. Running test...")
        v, h, success = simulate_orbit(kick=3.05, payload=payload)
        status = "SUCCESS" if success else "FAILED"
        print(f"Agent complete: Simulation result for 3.05° kick: {status} (Velocity: {v:.1f} m/s)")
    else:
        print("Agent: I don't know how to do that yet.")

if __name__ == "__main__":
    run_agent("optimize for 900kg")