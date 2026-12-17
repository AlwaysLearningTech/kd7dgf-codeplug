#!/usr/bin/env python3
"""
Anytone AT-D578UV III Plus (CPS 1.22), AT-D878UVII Plus (CPS 4.00) and AT-D890UV (CPS 1.06).

Inputs are shared with OpenGD77 in ../common. RepeaterBook region zones are only
built when DZCB_REPEATERBOOK_TOKEN and DZCB_REPEATERBOOK_UA are set (see README).

The 890 and 578 JSON codeplugs take their settings from settings/: settings/common
for what the radios share, plus a folder per model (kept from CPS exports with
`python -m dzcb.anytone_json settings`, see README). KD7DGF_ANYTONE_JSON_BASE
overrides that folder.
"""
from pathlib import Path
import os
import sys

cp_dir = Path(__file__).parent
sys.path.insert(0, str(cp_dir.parent / "common"))
from recipe import recipe  # noqa: E402

output = Path(os.environ.get("OUTPUT") or (cp_dir / ".." / ".." / "OUTPUT"))
json_base = Path(os.environ.get("KD7DGF_ANYTONE_JSON_BASE") or (cp_dir / "settings"))
if not json_base.is_dir():
    print("{} is not a folder; no JSON codeplug".format(json_base))
    json_base = None

recipe(
    output_anytone=["578_1_22", "878_4_00", "890_1_05"],
    anytone_talkgroup_metadata=True,
    anytone_gps_roaming=True,
    anytone_json_base=json_base,
    output_dmrconfig=False,
    output_farnsworth=False,
    output_gb3gf=False,
).generate(output / cp_dir.name)
