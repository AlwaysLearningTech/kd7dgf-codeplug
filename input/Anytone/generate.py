#!/usr/bin/env python3
"""
Anytone AT-D578UV III Plus (CPS 1.22), AT-D878UVII Plus (CPS 4.01b) and AT-D890UV (CPS 1.06).

Inputs are shared with OpenGD77 in ../common. RepeaterBook region zones are only
built from a website export in ../common/repeaterbook (see README).

The JSON codeplugs take their settings from settings/: settings/common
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
    # the JSON codeplugs replace the CSV ones; the CSVs still needed are in anytone_json/<model>/csv
    anytone_json_only=True,
    output_dmrconfig=False,
    output_farnsworth=False,
    output_gb3gf=False,
).generate(output / cp_dir.name)
