"""Regenerate all ZENITH Z1 analysis plots (PDF + PNG)."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = [
    "plot_printed_kit_mass.py",
    "plot_mtf02p_uart_debug.py",
    "plot_propulsion_twr.py",
    "plot_structural_loads.py",
    "plot_rail_fit_dovetail.py",
]

for name in SCRIPTS:
    print(f"\n=== Running {name} ===")
    subprocess.run([sys.executable, str(HERE / name)], check=True)

print("\nAll 5 analysis plots regenerated successfully.")
