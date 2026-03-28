#!/usr/bin/env python
"""
Simple script to run the Streamlit application.
"""
import subprocess
import sys

if __name__ == "__main__":
    subprocess.run([sys.executable, "-m", "streamlit", "run", "streamlit_app.py"])

