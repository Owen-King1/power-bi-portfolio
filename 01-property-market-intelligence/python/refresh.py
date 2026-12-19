"""Run all collectors, then build and verify the local Power BI files."""
from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    for script in ("fetch_hpi", "fetch_bank_rate", "fetch_ons", "build_data", "verify_data"):
        print(f"Running {script}", flush=True)
        subprocess.run([sys.executable, str(Path(__file__).with_name(script + ".py"))], check=True)
