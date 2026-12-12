#!/usr/bin/env python3
"""Run every radio's generate.py (input/*/generate.py)."""
from pathlib import Path
import subprocess
import sys

cp_dir = Path(__file__).parent

for genpy in sorted(cp_dir.glob("*/generate.py")):
    subprocess.check_call([sys.executable, str(genpy)])
