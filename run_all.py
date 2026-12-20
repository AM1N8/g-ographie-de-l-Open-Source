#!/usr/bin/env python3
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

def main():
    for script in ("prepare_data.py", "explore.py"):
        print(f"\n--- {script} ---", flush=True)
        subprocess.run([sys.executable, str(ROOT / "scripts" / script)], cwd=ROOT, check=True)

    print("\nDonnées et exploration :", ROOT / "outputs")
    print("Pour la carte, ouvrir le projet QGIS et suivre QGIS_MANUEL.md.")

if __name__ == "__main__":
    main()
