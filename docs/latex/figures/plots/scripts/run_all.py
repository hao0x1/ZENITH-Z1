"""Redraw the two plots that have their data in this folder."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for name in ("plot_mtf02p_uart_debug.py", "plot_structural_loads.py"):
    subprocess.run([sys.executable, str(HERE / name)], check=True)
