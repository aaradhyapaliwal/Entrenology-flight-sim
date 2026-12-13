"""
dashboard.py - Mission Control Dashboard (Advanced Edition).
Features: Rocket selection, console output window, and simulation reporting.
"""
import tkinter as tk
from tkinter import messagebox, scrolledtext
import subprocess
import threading
import os

class MissionControlDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Entrenology Mission Control v2.0")
        self.root.geometry("600x500")

        tk.Label(root, text="Rocket Sim Mission Control", font=("Arial", 16, "bold")).pack(pady=10)

        # 1. Rocket Selection
        tk.Label(root, text="Select Vehicle:").pack()
        self.rocket_var = tk.StringVar(value="FALCON_9")
        self.rocket_menu = tk.OptionMenu(root, self.rocket_var, "FALCON_9", "ELECTRON", "GENERIC_2STAGE")
        self.rocket_menu.pack()

        # 2. Controls
        button_frame = tk.Frame(root)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="Launch Animation", command=self.run_animate).grid(row=0, column=0, padx=5)
        tk.Button(button_frame, text="Run Agent Analysis", command=self.run_agent).grid(row=0, column=1, padx=5)
        tk.Button(button_frame, text="Run Stress Test", command=self.run_stress).grid(row=0, column=2, padx=5)

        # 3. Console Feedback Window
        tk.Label(root, text="Mission Logs:").pack()
        self.console = scrolledtext.ScrolledText(root, width=70, height=15, state='disabled')
        self.console.pack(pady=5)

        tk.Button(root, text="Exit", bg="red", fg="white", command=root.quit).pack(pady=10)

    def log(self, text):
        self.console.config(state='normal')
        self.console.insert(tk.END, text + "\n")
        self.console.see(tk.END)
        self.console.config(state='disabled')

    def run_script(self, script_name):
        selected_vehicle = self.rocket_var.get()
        self.log(f"--- Executing {script_name} for {selected_vehicle} ---")
        try:
            # Get the exact absolute directory where dashboard.py lives
            current_dir = os.path.dirname(os.path.abspath(__file__))
            script_path = os.path.join(current_dir, script_name)

            # Pass the selected vehicle to the script
            process = subprocess.Popen(
                ["python", script_path, selected_vehicle],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
            )
            stdout, stderr = process.communicate()
            self.log(stdout + stderr)
        except Exception as e:
            self.log(f"Error: {str(e)}")

    def run_animate(self):
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            script_path = os.path.join(current_dir, "rocket_animate.py")
            # Pass the selected rocket to the script as a command-line argument
            subprocess.Popen(["python", script_path, self.rocket_var.get()])
            self.log(f"Animation window opened for {self.rocket_var.get()}.")
        except Exception as e:
            self.log(f"Error opening animation: {str(e)}")

    def run_agent(self):
        threading.Thread(target=lambda: self.run_script("mission_agent.py")).start()

    def run_stress(self):
        threading.Thread(target=lambda: self.run_script("stress_test.py")).start()

if __name__ == "__main__":
    root = tk.Tk()
    app = MissionControlDashboard(root)
    root.mainloop()
