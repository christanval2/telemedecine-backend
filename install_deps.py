#!/usr/bin/env python
import subprocess
import sys

result = subprocess.run(
    [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
    cwd=r"C:\Users\steve 23\Downloads\cameradoc_backend (1)\cameradoc_backend"
)
sys.exit(result.returncode)
