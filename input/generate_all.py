#!/usr/bin/env python3
"""Run every radio's generate.py (input/*/generate.py), then purge RepeaterBook data."""
from pathlib import Path
import os
import subprocess
import sys

cp_dir = Path(__file__).parent
sys.path.insert(0, str(cp_dir / "common"))
from recipe import DEFER_PURGE_ENV, purge_repeaterbook_data  # noqa: E402

output = Path(os.environ.get("OUTPUT") or (cp_dir / ".." / "OUTPUT"))
# each build adds a log; keep the last few
KEEP_LOGS = 5
for folder in output.glob("*"):
    for old in sorted(folder.glob("dzcb.*.log"))[:-KEEP_LOGS]:
        old.unlink()
env = dict(os.environ, **{DEFER_PURGE_ENV: "1"})
try:
    for genpy in sorted(cp_dir.glob("*/generate.py")):
        subprocess.check_call([sys.executable, str(genpy)], env=env)
finally:
    purge_repeaterbook_data(output)
