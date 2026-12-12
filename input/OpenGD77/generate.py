#!/usr/bin/env python3
"""
OpenGD77 (GB3GF CSV import) and dmrconfig, from the same inputs as the Anytone build.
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
    output_anytone=False,
    output_dmrconfig=True,
    output_farnsworth=False,
    output_gb3gf=True,
).generate(output / cp_dir.name)
