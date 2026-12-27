#!/usr/bin/env python3
"""
CHIRP files for the Baofeng and Radioddity radios, from the same inputs as the Anytone build.

K6: the ham radio. Memory numbers follow the ACS codes (V24 is 124, U24 is 224); it transmits on the amateur bands only.
UV-5G Plus, UV-5G, UV-9G: the GMRS radios. They transmit on GMRS only.

Each radio's CSV here says which zones go in which memories.
"""
from pathlib import Path
import csv
import logging
import math
import os
import sys

import attr
from dzcb import chirp
from dzcb.model import AnalogChannel, Zone

cp_dir = Path(__file__).parent
sys.path.insert(0, str(cp_dir.parent / "common"))
from recipe import COMMON, EXPORTS, Recipe, gmrs_may_transmit, recipe, short_name  # noqa: E402

output = Path(os.environ.get("OUTPUT") or (cp_dir / ".." / ".." / "OUTPUT"))
logger = logging.getLogger("dzcb.baofeng")

# GMRS repeaters are listed from the nearest out
CENTERS = {"GMRS Seattle": (47.61, -122.33), "GMRS Spokane": (47.66, -117.43)}
UHF_VHF = ((136, 174), (400, 520))
# short names of the GMRS repeaters: a city, or the landmark where a city has several
gmrs_names = {}


def city_positions():
    """City -> (lat, long) from the Census Bureau's list of Washington places (and USGS names for four it lacks): RepeaterBook's GMRS export has no coordinates."""
    with (cp_dir / "wa_places.csv").open(newline="", encoding="utf-8") as f:
        return {r["City"].lower(): (float(r["Lat"]), float(r["Long"])) for r in csv.DictReader(f)}


def gmrs_zones():
    """The GMRS repeaters of the RepeaterBook GMRS export(s), as a zone per center."""
    repeaters = []
    for path in sorted(EXPORTS.glob("*.csv")):
        if chirp.is_gmrs_export(path):
            repeaters += chirp.repeaterbook_gmrs(path)
    if not repeaters:
        logger.warning("No GMRS export in %s; the GMRS radios get only the ACS repeaters", EXPORTS)
        return []
    cities = [city for _, city, _ in repeaters]
    for ch, city, landmark in repeaters:
        gmrs_names[ch._uid] = landmark if landmark and cities.count(city) > 1 else city
    positions = city_positions()
    unknown = sorted({city for city in cities if city.lower() not in positions})
    if unknown:
        logger.warning("No position for %s; listed after the other GMRS repeaters", ", ".join(unknown))

    def distance(city, center):
        if city.lower() not in positions:
            return math.inf
        lat, lon = positions[city.lower()]
        return math.hypot(lat - center[0], (lon - center[1]) * math.cos(math.radians(center[0])))

    zones = []
    for name, center in CENTERS.items():
        ordered = []
        for ch, _, _ in sorted(repeaters, key=lambda r: distance(r[1], center)):
            # one memory does for repeaters set up the same; it's named for the nearest
            if ch not in ordered:
                ordered.append(ch)
        zones.append(Zone(name=name, channels_a=ordered, channels_b=ordered))
    return zones


def airband_zone():
    with (COMMON / "am_airband.csv").open(newline="", encoding="utf-8-sig") as f:
        channels = [
            AnalogChannel(name=r["Name"].strip(), frequency=r["Frequency"], rx_only=True)
            for r in csv.DictReader(f)
            if r["Zone"].strip()
        ]
    return Zone(name="Airband", channels_a=channels, channels_b=channels)


class BaofengRecipe(Recipe):
    def build_codeplug(self):
        super().build_codeplug()
        extra = gmrs_zones() + [airband_zone()]
        self._codeplug = attr.evolve(
            self._codeplug,
            zones=list(self._codeplug.zones) + extra,
            channels=list(self._codeplug.channels) + [ch for zone in extra for ch in zone.unique_channels],
        )


def short(ch):
    return gmrs_names.get(ch._uid) or short_name(ch)


def gmrs_radio(name, last, name_max, upper=False, first=1):
    return chirp.Radio(
        name=name,
        layout=cp_dir / (name.lower() + ".csv"),
        locations=(first, last),
        ranges=UHF_VHF,
        name_max=name_max,
        upper=upper,
        rename=short,
        may_transmit=gmrs_may_transmit,
    )


# memory counts, name lengths and bands as CHIRP's drivers give them
recipe(
    BaofengRecipe,
    output_anytone=False,
    output_dmrconfig=False,
    output_farnsworth=False,
    output_gb3gf=False,
    digital_contacts_states=None,
    output_chirp=[
        chirp.Radio(
            name="K6",
            layout=cp_dir / "k6.csv",
            locations=(1, 999),
            ranges=((108, 174), (200, 260), (400, 600)),
            name_max=12,
            rename=short,
        ),
        gmrs_radio("UV-5G-Plus-Seattle", 1000, 12),
        gmrs_radio("UV-5G-Plus-Spokane", 1000, 12),
        gmrs_radio("UV-5G-Seattle", 127, 7, upper=True),
        gmrs_radio("UV-5G-Spokane", 127, 7, upper=True),
        gmrs_radio("UV-9G-Kids", 127, 7),
    ],
).generate(output / cp_dir.name)
