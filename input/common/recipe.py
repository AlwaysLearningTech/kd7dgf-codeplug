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

# Defined once in Analog__Ham_Simplex_Channels.csv and copied into every
# other analog zone, so all zones share one channel memory
CALL_SOURCE = "Analog__Ham_Simplex_Channels.csv"
CALL_CHANNEL = "2m-Call 146.520"
ZONE = "Zone"
CHANNEL_NAME = "Channel Name"
TX_PROHIBIT = "TX Prohibit"


def _call_row(cache_dir):
    with (Path(cache_dir) / CALL_SOURCE).open(newline="") as f:
        for row in csv.DictReader(f):
            if row[CHANNEL_NAME] == CALL_CHANNEL:
                return row
    raise ValueError("{} not found in {}".format(CALL_CHANNEL, CALL_SOURCE))


def _all_radios(row):
    """False for 1.25 m, which the 878 and 890 can't tune and drop."""
    try:
        rx = float(row["RX Freq"])
    except (KeyError, ValueError):
        return False
    return not 219 <= rx <= 225


def lead_counts(prox_csv=None):
    """Zone name -> its prox.csv Lead (help-first repeaters at the top)."""
    prox_csv = prox_csv or COMMON / "prox.csv"
    with Path(prox_csv).open(newline="") as f:
        return {
            r["Zone Name"]: int(r.get("Lead") or 0) for r in csv.DictReader(f)
        }


def add_call_channel_to_analog_zones(cache_dir, leads=None):
    """
    Insert the calling channel near the top of every analog zone that can
    transmit: after the zone's lead block (prox.csv Lead, default 1 channel),
    and after at least one channel every radio can tune (anything but 1.25 m).

    Zones where every channel is TX Prohibit (NOAA Wx, GMRS and the other
    receive-only zones) are left alone.

    Not first: Anytone uses a zone's first channel as its default A/B
    channel, and scan lists keep only their first 50 members, so a position
    near the top keeps each zone's own default (its best help-first
    repeater) while staying inside the scan list.
    """
    leads = leads or {}
    call = _call_row(cache_dir)
    for path in sorted(Path(cache_dir).glob("Analog__*.csv")):
        with path.open(newline="") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            rows = list(reader)
        has_call = {r[ZONE] for r in rows if r[CHANNEL_NAME] == CALL_CHANNEL}
        transmits = {
            r[ZONE] for r in rows if (r.get(TX_PROHIBIT) or "").strip().lower() != "on"
        }
        positions = {}
        for ix, row in enumerate(rows):
            zone = row[ZONE]
            if zone not in has_call and zone in transmits:
                positions.setdefault(zone, []).append(ix)
        # after the lead block; the 878 and 890 drop 1.25 m, so keep going
        # until a channel every radio can tune is above the call channel
        anchors = {}
        for zone, ixs in positions.items():
            k = min(max(leads.get(zone, 1), 1), len(ixs)) - 1
            while k < len(ixs) - 1 and not any(_all_radios(rows[i]) for i in ixs[: k + 1]):
                k += 1
            anchors[zone] = ixs[k]
        after = {ix: zone for zone, ix in anchors.items()}
        out = []
        for ix, row in enumerate(rows):
            out.append(row)
            if ix in after:
                out.append(dict(call, **{ZONE: after[ix]}))
        with path.open("w", newline="") as f:
            csvw = csv.DictWriter(f, fieldnames, restval="", extrasaction="ignore")
            csvw.writeheader()
            csvw.writerows(out)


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
        add_call_channel_to_analog_zones(self.cache_dir, leads=lead_counts())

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
