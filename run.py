import subprocess
import sys

# Run ETL
print("Running ETL...")
ret = subprocess.run([sys.executable, "main_etl.py"])
if ret.returncode != 0:
    print("ETL failed! Exiting.")
    sys.exit(1)

# Launch Streamlit (non-blocking)
print("Launching Streamlit dashboard...")
subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app/app.py"])
print("Streamlit launched. Check your browser at http://localhost:8501")