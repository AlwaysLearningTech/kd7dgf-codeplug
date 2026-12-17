#!/usr/bin/env python3
"""
Anytone AT-D578UV III Plus (CPS 1.22), AT-D878UVII Plus (CPS 4.00) and AT-D890UV (CPS 1.06).

Inputs are shared with OpenGD77 in ../common. RepeaterBook region zones are only
built when DZCB_REPEATERBOOK_TOKEN and DZCB_REPEATERBOOK_UA are set (see README).

KD7DGF_ANYTONE_JSON_BASE names an 890 CPS 1.06 JSON export (a folder with a .LSTJ
file) whose settings go into a JSON codeplug next to the CSVs. It holds the
radio's own settings, so keep it outside the repo; unset, no JSON is written.
"""
from pathlib import Path
import os
import sys

cp_dir = Path(__file__).parent
sys.path.insert(0, str(cp_dir.parent / "common"))
from recipe import recipe  # noqa: E402

output = Path(os.environ.get("OUTPUT") or (cp_dir / ".." / ".." / "OUTPUT"))
json_base = os.environ.get("KD7DGF_ANYTONE_JSON_BASE")
if json_base and not Path(json_base).is_dir():
    print("KD7DGF_ANYTONE_JSON_BASE {} is not a folder; no JSON codeplug".format(json_base))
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
