#!/usr/bin/env python3
"""
BTECH UV-Pro: a CSV per channel group for the BTECH UV Programmer app (HTCommander reads them too), from the same inputs as the Anytone build.

groups.csv says which zones and channels go in which of the six groups; rows without a slot make files to swap in.
"""
from pathlib import Path
import os
import re
import sys

cp_dir = Path(__file__).parent
sys.path.insert(0, str(cp_dir.parent / "common"))
from recipe import recipe  # noqa: E402

output = Path(os.environ.get("OUTPUT") or (cp_dir / ".." / ".." / "OUTPUT"))

APRS = 144.39


def short(ch):
    """The part of a channel's name worth keeping in 10 characters: ACS code, or the name without its frequency. The radio (0.9.3 and later) shows the frequency beside the name."""
    if ch.frequency == APRS:
        return "APRS"  # HTCommander looks for a channel with exactly this name
    name = ch.name
    data = re.match(r"(D\d\d)-", name)
    if data:
        return "{} {:.0f}".format(data.group(1), ch.frequency * 1000)
    acs = re.match(r"([VU]\d\d\w+|H\d\w+)-", name)
    if acs:
        return acs.group(1)
    for prefix in ("BizC ", "Mt Rain "):
        if name.startswith(prefix):
            return name[len(prefix):]
    return re.sub(r"\s+\d{3}\.\d+$", "", name).replace(" / ", "/")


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
