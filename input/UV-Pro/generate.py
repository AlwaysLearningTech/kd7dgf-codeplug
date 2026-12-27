#!/usr/bin/env python3
"""
BTECH UV-Pro: a CSV per channel group for the BTECH UV Programmer app (HTCommander reads them too), from the same inputs as the Anytone build.

groups.csv says which zones and channels go in which of the six groups; rows without a slot make files to swap in.
"""
from pathlib import Path
import os
import sys

cp_dir = Path(__file__).parent
sys.path.insert(0, str(cp_dir.parent / "common"))
from recipe import recipe, short_name  # noqa: E402

output = Path(os.environ.get("OUTPUT") or (cp_dir / ".." / ".." / "OUTPUT"))

APRS = 144.39


def short(ch):
    """The shared short name; the radio (0.9.3 and later) shows the frequency beside the name."""
    if ch.frequency == APRS:
        return "APRS"  # HTCommander looks for a channel with exactly this name
    return short_name(ch)


recipe(
    output_anytone=False,
    output_dmrconfig=False,
    output_farnsworth=False,
    output_gb3gf=False,
    digital_contacts_states=None,
    output_uvpro=cp_dir / "groups.csv",
    uvpro_rename=short,
    uvpro_last_channel=APRS,
).generate(output / cp_dir.name)
