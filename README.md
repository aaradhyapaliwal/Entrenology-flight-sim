# 🚀 Entrenology: Advanced Aerospace Mission Control & Simulation Framework

Entrenology is a professional, modular Python-based aerospace simulation and mission control framework. It combines numerical orbital mechanics, real-time visual telemetry, autonomous decision-making agents, and probabilistic reliability stress-testing into a single unified desktop application.

---

## 🏗️ Project Architecture

The project is structured cleanly inside the `src/` directory, decoupling physics from the GUI and automation layers:

```text
entrenology/
│
├── src/
│   ├── __init__.py           # Package initializer
│   ├── rocket_specs.py       # DNA database of launch vehicles (Falcon 9, Electron, Generic)
│   ├── ascent.py             # Core 2D physics engine (numerical integration & gravity turns)
│   ├── optimizer.py          # Grid-search optimizer for optimal launch kick angles
│   ├── mission_agent.py      # Autonomous mission control agent (Max-Q monitoring & abort logic)
│   ├── stress_test.py        # Monte Carlo simulator for reliability & structural stress analysis
│   ├── rocket_animate.py     # Matplotlib-based real-time trajectory & telemetry visualizer
│   └── dashboard.py          # Master Tkinter GUI orchestrating all subsystems
│
└── README.md
```

---

## 🔬 Core Features & Modules

### 1. Rocket DNA Library (`rocket_specs.py`)
Houses the physical specifications, dry masses, multi-stage fuel capacities, engine thrust ratings, specific impulse ($I_{sp}$), drag coefficients ($C_d$), and reference areas for multiple launch vehicles:
*   **SpaceX Falcon 9** (Heavy-lift class)
*   **Rocket Lab Electron** (Small-sat launch vehicle)
*   **Generic Two-Stage Vehicle** (Customizable baseline)

### 2. Physics & Trajectory Engine (`ascent.py`)
Implements a 2D numerical integration scheme using Euler stepping over an inverse-square gravitational field:
*   Dynamic atmospheric density modeling ($\rho = \rho_0 e^{-h/H}$)
*   Aerodynamic drag calculations ($D = \frac{1}{2} \rho v^2 C_d A$)
*   Continuous mass depletion via the Tsiolkovsky rocket equation and multi-stage separation triggers.

### 3. Autonomous Mission Control Agent (`mission_agent.py`)
Acts as an autonomous flight director using a simplified **ReAct** (Reason + Act) loop:
*   Monitors structural loading (**Max-Q** - Maximum Dynamic Pressure) in real-time.
*   **Abort Protocol:** Instantly aborts missions if aerodynamic stress exceeds critical structural safety thresholds ($Q > 85,000\text{ Pa}$).
*   Evaluates payload capacities and automatically searches for optimal launch kick angles.

### 4. Probabilistic Stress Testing (`stress_test.py`)
Performs **Monte Carlo simulations** to evaluate rocket reliability under real-world stochastic conditions (e.g., introducing a 2% random thrust variation per trial) to compute success probabilities and failure modes.

### 5. Real-Time Telemetry & Animation (`rocket_animate.py`)
Renders smooth visual simulations of ascending rockets:
*   Dynamic axis scaling based on the selected vehicle.
*   Live status indicators (**ASCENDING**, **ORBITING**, **CRASHED**, **ABORTED**).
*   Real-time speed, altitude, and downrange tracking.

### 6. Mission Control GUI Dashboard (`dashboard.py`)
A master multi-threaded desktop interface built using `tkinter`:
*   Vehicle selector dropdown menu.
*   Interactive buttons to trigger animations, agent analyses, and stress tests asynchronously (keeping the UI responsive).
*   Built-in logging console to capture real-time telemetry data and agent outputs.

---

## 🚀 Installation & Setup

### Prerequisites
*   Python 3.8 or higher
*   `matplotlib` (for visual simulations)

### Quick Start
1. Clone the repository:
   ```bash
   git clone https://github.com/your-username/entrenology.git
   cd entrenology
   ```
2. Install dependencies:
   ```bash
   pip install matplotlib
   ```
3. Launch the Mission Control Dashboard:
   ```bash
   python src/dashboard.py
   ```

---

## 🕹️ How to Use the Dashboard

1. **Select Vehicle:** Choose your desired rocket model (Falcon 9, Electron, etc.) from the dropdown menu.
2. **Launch Animation:** Opens the live visualizer window showing real-time trajectory graphs, velocity, altitude, and flight statuses.
3. **Run Agent Analysis:** Dispatches the autonomous mission agent to verify payload safety limits and optimize trajectory profiles.
4. **Run Stress Test:** Executes the Monte Carlo reliability trial suite, streaming statistical outputs directly into the dashboard console.

---

## 📜 License
This project is open-source and available under the MIT License.
