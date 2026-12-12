#!/usr/bin/env python3
"""
OpenGD77 (GB3GF CSV import) and dmrconfig, from the same inputs as the Anytone build.
"""
from pathlib import Path
import os
import sys

cp_dir = Path(__file__).parent
sys.path.insert(0, str(cp_dir.parent / "common"))
from recipe import recipe  # noqa: E402

output = Path(os.environ.get("OUTPUT") or (cp_dir / ".." / ".." / "OUTPUT"))

recipe(
    output_anytone=False,
    output_dmrconfig=True,
    output_farnsworth=False,
    output_gb3gf=True,
).generate(output / cp_dir.name)
