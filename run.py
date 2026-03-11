import subprocess
import sys

print("Launching Streamlit dashboard...")

subprocess.Popen([
    sys.executable,
    "-m",
    "streamlit",
    "run",
    "app/app.py"
])

print("Streamlit started at http://localhost:8501")