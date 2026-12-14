"""
Shared CodeplugRecipe for the Anytone and OpenGD77 builds.

Adds the national 2 m calling channel to every analog zone, including the
RepeaterBook region zones dzcb generates at build time.
"""
import csv
import os
import shutil
from pathlib import Path

from dzcb import appdir
from dzcb.recipe import CodeplugRecipe

COMMON = Path(__file__).parent

# generate_all.py sets this so the second radio's build reuses the first
# one's RepeaterBook responses, then purges once at the end
DEFER_PURGE_ENV = "KD7DGF_DEFER_REPEATERBOOK_PURGE"

# Defined once in Analog__Ham_Simplex_Channels.csv and copied into each
# highway zone, so they share one channel memory
CALL_SOURCE = "Analog__Ham_Simplex_Channels.csv"
CALL_CHANNEL = "2m-Call 146.520"
ZONE = "Zone"
CHANNEL_NAME = "Channel Name"


def _call_row(cache_dir):
    with (Path(cache_dir) / CALL_SOURCE).open(newline="") as f:
        for row in csv.DictReader(f):
            if row[CHANNEL_NAME] == CALL_CHANNEL:
                return row
    raise ValueError("{} not found in {}".format(CALL_CHANNEL, CALL_SOURCE))


def route_zones(routes_csv=None):
    """Zone names of the highway zones in routes.csv."""
    routes_csv = routes_csv or COMMON / "routes.csv"
    with Path(routes_csv).open(newline="") as f:
        return {r["Zone Name"] for r in csv.DictReader(f)}


def add_call_channel_to_route_zones(cache_dir, zones=None):
    """
    Make the calling channel the first channel of each highway zone
    (routes.csv), so it's the zone's default A/B channel while traveling.
    Other zones don't get it; it lives in Ham Simplex.
    """
    zones = route_zones() if zones is None else zones
    call = _call_row(cache_dir)
    for path in sorted(Path(cache_dir).glob("Analog__*.csv")):
        with path.open(newline="") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            rows = list(reader)
        out = []
        done = set()
        for row in rows:
            zone = row[ZONE]
            if zone in zones and zone not in done:
                done.add(zone)
                out.append(dict(call, **{ZONE: zone}))
            if zone in zones and row[CHANNEL_NAME] == CALL_CHANNEL:
                continue
            out.append(row)
        if not done:
            continue
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(out)


def purge_repeaterbook_data(output_root):
    """
    Delete RepeaterBook API responses and the intermediate K7ABD files built
    from them. RepeaterBook's terms limit retention to the build itself; only
    the finished radio files are kept.
    """
    for cached in Path(appdir.user_cache_dir).glob("repeaters_*.json"):
        cached.unlink()
    for intermediate in Path(output_root).glob("*/cache/*.csv"):
        intermediate.unlink()


class Recipe(CodeplugRecipe):
    def source(self):
        # dzcb never empties its cache, so K7ABD files from earlier builds
        # (renamed zones, RepeaterBook regions) would leak into this one
        for stale in Path(self.cache_dir).glob("*.csv"):
            stale.unlink()
        super().source()
        add_call_channel_to_route_zones(self.cache_dir)

    def anytone(self):
        # a build without RepeaterBook regions writes no GPSRoaming.CSV, so
        # remove one left by an earlier build rather than ship stale points
        for stale in Path(self.output_dir).glob("anytone/*/GPSRoaming.CSV"):
            stale.unlink()
        # drop folders for CPS formats this build no longer writes, so an old
        # format can't be imported by mistake
        if isinstance(self.output_anytone, (list, tuple)):
            for folder in Path(self.output_dir).glob("anytone/*"):
                if folder.is_dir() and folder.name not in self.output_anytone:
                    shutil.rmtree(folder)
        super().anytone()

    def generate(self, output_dir):
        try:
            super().generate(output_dir)
        finally:
            if not os.environ.get(DEFER_PURGE_ENV):
                purge_repeaterbook_data(Path(output_dir).parent)


def recipe(**kwargs):
    """CodeplugRecipe with the inputs both builds share."""
    shared = dict(
        source_pnwdigital=True,
        source_seattledmr=True,
        source_default_k7abd=False,
        source_k7abd=[COMMON / "k7abd"],
        source_repeaterbook_proximity=COMMON / "prox.csv",
        # highway zones from exports in repeaterbook/routes/, in direction of travel
        source_repeaterbook_routes=COMMON / "routes.csv",
        # RT- zones: FM repeaters from routes.csv, then the DMR sites in
        # Digital-Others__Corridors.csv with the same zone name
        merge_zones=True,
        # repeaters pinned first in a region or highway zone (local knowledge)
        repeaterbook_leads=COMMON / "leads.csv",
        repeaterbook_states=["washington", "oregon", "idaho"],
        repeaterbook_name_format="{Callsign} {Nearest City} {Landmark}",
        # git-ignored Custom CSV exports, used only when no API token is set
        repeaterbook_exports=COMMON / "repeaterbook",
        scanlists_json=COMMON / "scanlists.json",
        exclude=COMMON / "exclude.csv",
        order=COMMON / "order.csv",
        replacements=COMMON / "replacements.csv",
    )
    shared.update(kwargs)
    return Recipe(**shared)
