#!/usr/bin/env python3
"""
Anytone AT-D578UV III Plus (CPS 1.21), AT-D878UVII Plus (CPS 4.00) and AT-D890UV (CPS 1.05).

Inputs are shared with OpenGD77 in ../common. RepeaterBook region zones are only
built when DZCB_REPEATERBOOK_TOKEN and DZCB_REPEATERBOOK_UA are set (see README).
"""
from pathlib import Path
import os

from dzcb.recipe import CodeplugRecipe

cp_dir = Path(__file__).parent
common = cp_dir.parent / "common"
output = Path(os.environ.get("OUTPUT") or (cp_dir / ".." / ".." / "OUTPUT"))

CodeplugRecipe(
    source_pnwdigital=True,
    source_seattledmr=True,
    source_default_k7abd=False,
    source_k7abd=[common / "k7abd"],
    source_repeaterbook_proximity=common / "prox.csv",
    repeaterbook_states=["washington", "oregon", "idaho"],
    repeaterbook_name_format="{Callsign} {Nearest City} {Landmark}",
    scanlists_json=common / "scanlists.json",
    exclude=common / "exclude.csv",
    order=common / "order.csv",
    replacements=common / "replacements.csv",
    output_anytone=["578_1_21", "878_4_00", "890_1_05"],
    anytone_talkgroup_metadata=True,
    anytone_gps_roaming=True,
    output_dmrconfig=False,
    output_farnsworth=False,
    output_gb3gf=False,
).generate(output / cp_dir.name)
