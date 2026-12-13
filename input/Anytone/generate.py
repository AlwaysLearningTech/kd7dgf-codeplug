#!/usr/bin/env python3
"""
Anytone AT-D578UV III Plus (CPS 1.22), AT-D878UVII Plus (CPS 4.00) and AT-D890UV (CPS 1.05).

Inputs are shared with OpenGD77 in ../common. RepeaterBook region zones are only
built when DZCB_REPEATERBOOK_TOKEN and DZCB_REPEATERBOOK_UA are set (see README).
"""
from pathlib import Path
import os
import sys

cp_dir = Path(__file__).parent
sys.path.insert(0, str(cp_dir.parent / "common"))
from recipe import recipe  # noqa: E402

output = Path(os.environ.get("OUTPUT") or (cp_dir / ".." / ".." / "OUTPUT"))

recipe(
    output_anytone=["578_1_22", "878_4_00", "890_1_05"],
    anytone_talkgroup_metadata=True,
    anytone_gps_roaming=True,
    output_dmrconfig=False,
    output_farnsworth=False,
    output_gb3gf=False,
).generate(output / cp_dir.name)
