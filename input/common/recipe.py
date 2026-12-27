"""
Shared CodeplugRecipe for the Anytone and OpenGD77 builds.

Makes the national 2 m calling channel the first channel of each highway (RT-) zone and the last channel of each region (R1-R8) zone, and orders each highway zone's FM and DMR channels together by location in the direction of travel.
"""
import csv
import os
import re
import shutil
from pathlib import Path

import attr
from dzcb import anytone_json
from dzcb import appdir
from dzcb import repeaterbook
from dzcb.model import Bandwidth, Power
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


def region_zones(prox_csv=None):
    """Zone names of the RepeaterBook region zones in prox.csv."""
    prox_csv = prox_csv or COMMON / "prox.csv"
    with Path(prox_csv).open(newline="") as f:
        return {r["Zone Name"] for r in csv.DictReader(f)}


def add_call_channel_to_region_zones(cache_dir, zones=None):
    """
    Make the calling channel the last channel of each region zone (prox.csv).
    Only the generated region zones get it: zones from the hand-maintained
    K7ABD inputs never define a region zone name, so they're untouched.
    """
    zones = region_zones() if zones is None else zones
    call = _call_row(cache_dir)
    for path in sorted(Path(cache_dir).glob("Analog__*.csv")):
        with path.open(newline="") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            rows = list(reader)
        present = [z for z in dict.fromkeys(r[ZONE] for r in rows) if z in zones]
        if not present:
            continue
        out = [r for r in rows if not (r[ZONE] in zones and r[CHANNEL_NAME] == CALL_CHANNEL)]
        for zone in present:
            last = max(i for i, r in enumerate(out) if r[ZONE] == zone)
            out.insert(last + 1, dict(call, **{ZONE: zone}))
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(out)


def purge_repeaterbook_data(output_root):
    """
    Delete the intermediate K7ABD files built from RepeaterBook data (and any API responses an older dzcb cached). Only the finished radio files are kept.
    """
    for cached in Path(appdir.user_cache_dir).glob("repeaters_*.json"):
        cached.unlink()
    for intermediate in Path(output_root).glob("*/cache/*.csv"):
        intermediate.unlink()


# Where the DMR sites in Digital-Others__Corridors.csv are: each is matched to
# a RepeaterBook export row (Callsign, Frequency, City) for its coordinates,
# or has its own Lat/Long (from a public source, never RepeaterBook)
DMR_SITES = COMMON / "dmr_sites.csv"
EXPORTS = COMMON / "repeaterbook"
NAME_FORMAT = "{Callsign} {Nearest City} {Landmark}"
# sort key per highway direction (zone names end in -N2S, -W2E, ...)
DIRECTIONS = {
    "N2S": lambda lat, lon: -lat,
    "S2N": lambda lat, lon: lat,
    "W2E": lambda lat, lon: lon,
    "E2W": lambda lat, lon: -lon,
}


def _coords(repeater):
    try:
        return float(repeater["Lat"]), float(repeater["Long"])
    except (KeyError, TypeError, ValueError):
        return None


def channel_positions(exports_dir=EXPORTS, dmr_sites=DMR_SITES, name_format=NAME_FORMAT):
    """
    Channel name -> (lat, long) for highway zone ordering: FM channels from
    the RepeaterBook exports (by their generated name), DMR sites from
    dmr_sites.csv. Coordinates stay in memory; nothing is written.
    """
    exports_dir = Path(exports_dir)
    pool = []
    if exports_dir.is_dir():
        for path in sorted(exports_dir.rglob("*.csv")):
            try:
                pool.extend(repeaterbook.iter_export_repeaters(path))
            except repeaterbook.RepeaterbookError:
                continue
    positions = {}
    for r in pool:
        where = _coords(r)
        if where:
            positions.setdefault(name_format.format(**r).strip(), where)
    # dzcb merges channels with identical RF settings, so a highway repeater
    # can appear under another file's name (e.g. an ACS channel); fall back
    # to its frequency pair, from the highway exports only
    routes_dir = exports_dir / "routes"
    if routes_dir.is_dir():
        by_rf = {}
        for path in sorted(routes_dir.glob("*.csv")):
            for r in repeaterbook.iter_export_repeaters(path):
                where = _coords(r)
                try:
                    rf = (round(float(r["Frequency"]), 4), round(float(r["Input Freq"] or r["Frequency"]), 4))
                except ValueError:
                    continue
                if where:
                    by_rf.setdefault(rf, set()).add(where)
        for rf, wheres in by_rf.items():
            if len(wheres) == 1:
                positions[rf] = next(iter(wheres))
    if Path(dmr_sites).is_file():
        with Path(dmr_sites).open(newline="") as f:
            for site in csv.DictReader(f):
                name = site["Channel Name"]
                if site.get("Lat") and site.get("Long"):
                    positions[name] = (float(site["Lat"]), float(site["Long"]))
                    continue
                city = (site.get("City") or "").strip().lower()
                for r in pool:
                    if repeaterbook.same_repeater(r, site["Callsign"], site["Frequency"]) and (
                        not city or r.get("Nearest City", "").strip().lower() == city
                    ):
                        where = _coords(r)
                        if where:
                            positions[name] = where
                            break
    return positions


def lead_count(zone_name, leads_csv=None):
    """2m-Call plus the zone's pinned leads: the fixed block at the top."""
    leads_csv = leads_csv or COMMON / "leads.csv"
    with Path(leads_csv).open(newline="") as f:
        return 1 + sum(1 for r in csv.DictReader(f) if r["Zone Name"] == zone_name)


def _rf(ch):
    try:
        return (round(float(ch.frequency), 4), round(float(ch.transmit_frequency), 4))
    except (AttributeError, TypeError, ValueError):
        return None


def position_of(ch, positions):
    return positions.get(ch.name) or positions.get(_rf(ch))


def order_by_location(channels, key, positions, fixed):
    """
    Keep the first `fixed` channels, then sort the rest by key(lat, long).
    A channel without a position keeps its place after the previous channel
    of the same kind (analog or digital) in the original order. Repeats of
    a channel (dzcb merges identical RF settings) are dropped.
    """
    unique = []
    for ch in channels:
        if all(ch is not u for u in unique):
            unique.append(ch)
    head, rest = unique[:fixed], unique[fixed:]
    last = {}
    keyed = []
    for ix, ch in enumerate(rest):
        kind = type(ch).__name__
        where = position_of(ch, positions)
        k = key(*where) if where else last.get(kind, float("-inf"))
        last[kind] = k
        keyed.append((k, ix, ch))
    return tuple(head + [ch for _, _, ch in sorted(keyed, key=lambda t: (t[0], t[1]))])


def order_route_zones(codeplug, positions=None, zones=None):
    """Return codeplug with each RT- zone (and its scan list) in location order."""
    positions = channel_positions() if positions is None else positions
    zones = route_zones() if zones is None else zones
    missing = set()

    def reorder(name, channels):
        key = DIRECTIONS.get(name.rsplit("-", 1)[-1])
        if name not in zones or key is None:
            return channels
        fixed = lead_count(name)
        missing.update(
            ch.name for ch in channels[fixed:] if position_of(ch, positions) is None
        )
        return order_by_location(channels, key, positions, fixed)

    new_zones = [
        attr.evolve(
            z,
            channels_a=reorder(z.name, z.channels_a),
            channels_b=reorder(z.name, z.channels_b),
        )
        for z in codeplug.zones
    ]
    new_scanlists = [
        attr.evolve(sl, channels=reorder(sl.name, tuple(sl.channels)))
        for sl in codeplug.scanlists
    ]
    if missing:
        import logging

        logging.getLogger(__name__).warning(
            "No location for %s highway channel(s), kept in list order: %s",
            len(missing),
            ", ".join(sorted(missing)),
        )
    return attr.evolve(codeplug, zones=new_zones, scanlists=new_scanlists)


def short_name(ch):
    """The part of a channel's name to keep on a radio with short names: the ACS code, a data code with its frequency in kHz, or the name without its frequency."""
    acs = re.match(r"([VUT]\d\d\w+|H\d\w+)-", ch.name)
    if acs:
        return acs.group(1)
    data = re.match(r"(D\d\d)-", ch.name)
    if data:
        return "{} {:.0f}".format(data.group(1), ch.frequency * 1000)
    for prefix in ("BizC ", "Mt Rain "):
        if ch.name.startswith(prefix):
            return ch.name[len(prefix):]
    return re.sub(r"\s+\d{3}\.\d+$", "", ch.name).replace(" / ", "/")


# amateur bands the radios transmit on, MHz
TRANSMIT_BANDS = ((144, 148), (222, 225), (420, 450))


def check_transmit(json_dir):
    """Stop the build if a channel could transmit outside the amateur bands: GMRS, marine, NIFOG and the like are receive only (PTT Prohibit, "OVIE" in the JSON)."""
    transmitting = []
    for ch in anytone_json.read_json_records(Path(json_dir) / anytone_json.CHANNELS_JSON):
        if int(ch["ID"]) >= anytone_json.VFO_FIRST_ID or ch["OVIE"] == "1":
            continue
        shift = {"0": 0, "1": 1, "2": -1}[ch["Dup"]] * float(ch["Offset_Fre"])
        transmitting.append((ch["Name"], float(ch["RX_Fre"]) + shift))
    stop_if_outside_bands(json_dir, transmitting)


def check_transmit_uvpro(csv_dir):
    """The same check for the UV-Pro's group files (tx_dis, "receive only")."""
    for path in sorted(Path(csv_dir).rglob("*.csv")):
        with path.open(newline="", encoding="utf-8-sig") as f:
            rows = [r for r in csv.DictReader(f) if r["title"] and r["tx_dis(0=OFF/1=ON)"] != "1"]
        stop_if_outside_bands(path, [(r["title"], int(r["tx_freq"]) / 1e6) for r in rows])


# where a GMRS radio may transmit (47 CFR 95.1763), in kHz: 462.5500-462.7250 simplex, 467.5500-467.7250 into a repeater, and 467.5625-467.7125 at half a watt, narrow
GMRS_MAIN = {462550 + 25 * n for n in range(8)}
GMRS_INTERSTITIAL = {462562.5 + 25 * n for n in range(7)}
GMRS_LOW_POWER = {khz + 5000 for khz in GMRS_INTERSTITIAL}


def gmrs_may_transmit(ch):
    """For the GMRS radios: transmit on GMRS channels, which the shared data marks receive only for the ham radios, and nowhere else."""
    rx, tx = round(ch.frequency * 1000, 1), round(ch.transmit_frequency * 1000, 1)
    if rx in GMRS_LOW_POWER:
        return rx == tx and ch.bandwidth is Bandwidth._125 and ch.power is Power.LOW
    if rx in GMRS_MAIN:
        return tx in (rx, rx + 5000)
    return rx in GMRS_INTERSTITIAL and rx == tx


def check_transmit_chirp(path, gmrs=False):
    """Stop the build if a CHIRP file could transmit outside its service: the amateur bands, or GMRS for a GMRS radio."""
    transmitting = []
    with Path(path).open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["Duplex"] == "off":
                continue
            rx, offset = float(r["Frequency"]), float(r["Offset"])
            tx = offset if r["Duplex"] == "split" else rx + {"": 0, "+": offset, "-": -offset}[r["Duplex"]]
            transmitting.append((r["Name"], tx))
            if gmrs and round(tx * 1000, 1) in GMRS_LOW_POWER and (r["Mode"], r["Power"]) != ("NFM", "0.5W"):
                raise ValueError("{}: {} must be narrow and low power".format(path, r["Name"]))
    if gmrs:
        allowed = GMRS_MAIN | GMRS_INTERSTITIAL | GMRS_LOW_POWER | {khz + 5000 for khz in GMRS_MAIN}
        wrong = ["{} ({:.4f} MHz)".format(name, tx) for name, tx in transmitting if round(tx * 1000, 1) not in allowed]
        if wrong:
            raise ValueError("{}: channels can transmit outside GMRS: {}".format(path, ", ".join(wrong)))
    else:
        stop_if_outside_bands(path, transmitting)


def stop_if_outside_bands(where, transmitting):
    wrong = [
        "{} ({:.4f} MHz)".format(name, tx)
        for name, tx in transmitting
        if not any(low <= tx <= high for low, high in TRANSMIT_BANDS)
    ]
    if wrong:
        raise ValueError("{}: channels can transmit outside the amateur bands: {}".format(where, ", ".join(wrong)))


class Recipe(CodeplugRecipe):
    def build_codeplug(self):
        super().build_codeplug()
        # FM (RepeaterBook) and DMR (PNWDigital) channels by location along
        # each highway, after 2m-Call and the pinned leads
        self._codeplug = order_route_zones(self._codeplug)

    def source(self):
        # dzcb never empties its cache, so K7ABD files from earlier builds
        # (renamed zones, RepeaterBook regions) would leak into this one
        for stale in Path(self.cache_dir).glob("*.csv"):
            stale.unlink()
        super().source()
        add_call_channel_to_route_zones(self.cache_dir)
        add_call_channel_to_region_zones(self.cache_dir)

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
        json_dirs = sorted(p for p in Path(self.output_dir).glob("anytone_json/*") if p.is_dir())
        for folder in json_dirs:
            check_transmit(folder)
        # anytone_json_only leaves no CSV codeplug folders behind
        csv_root = Path(self.output_dir) / "anytone"
        if json_dirs and csv_root.is_dir() and not any(p.is_dir() for p in csv_root.iterdir()):
            shutil.rmtree(csv_root)

    def uvpro(self):
        super().uvpro()
        check_transmit_uvpro(Path(self.output_dir) / "uvpro")

    def chirp(self):
        super().chirp()
        for radio in self.output_chirp:
            check_transmit_chirp(Path(self.output_dir) / "chirp" / (radio.name + ".csv"), gmrs=radio.may_transmit is gmrs_may_transmit)

    def generate(self, output_dir):
        try:
            super().generate(output_dir)
        finally:
            if not os.environ.get(DEFER_PURGE_ENV):
                purge_repeaterbook_data(Path(output_dir).parent)


# RadioID DMR/NXDN users in these states, with names from the FCC, become the
# radios' digital contact lists. The lists hold people's names and cities, so
# they are built locally and in the encrypted build-full job only, never in
# the public CI build or its release ZIP.
CONTACT_STATES = ("WA", "OR", "ID", "MT", "AK")
CONTACTS_ENV = "KD7DGF_DIGITAL_CONTACTS"


def contacts_enabled():
    """On locally; in CI only when the job sets KD7DGF_DIGITAL_CONTACTS=1."""
    default = "0" if os.environ.get("CI") else "1"
    return os.environ.get(CONTACTS_ENV, default).strip().lower() in ("1", "true", "yes")


# The 144.390 APRS channels (APRS, D02-APRS) decode APRS and stay out of roaming, as set by hand on the 890 (12-20 export). On the 890 they also transmit only when the channel is free and mute the analog APRS audio; the 578 and 878 have no "Channel Free" for analog channels (their analog busy lock is Off/Repeater/Busy, untested), so they're left alone there. Columns a model lacks are skipped.
APRS_OVERRIDES = (
    {
        "frequency": 144.39,
        "set": {"APRS RX": "On", "Exclude channel from roaming": "1"},
    },
    {
        "frequency": 144.39,
        "models": ["890"],
        "set": {"Busy Lock/TX Permit": "Channel Free", "Ana APRS Mute": "1"},
    },
)
# The channel each zone starts on, as both its A (main) and B (sub) channel, from the zones set by hand on the 890 (2026-12-20c export). PNWDigital zones would otherwise start on Audio Test 2, their first channel alphabetically; every PNWDigital site has Local 1. The first matching rule wins; other zones start on their first channel.
ZONE_DEFAULTS = (
    {"zone": "ACS - Data$", "channel": "D02-APRS"},
    {"zone": "Seattle/(Central|North|West)$", "channel": "Seattle 1 "},
    {"zone": "Sea W Tiger2 V$", "channel": "Metro 2 "},
    {"zone": ".*", "channel": "Local 1 "},
)
# Optional Settings set the same on every Anytone JSON codeplug (option.json keys; values as CPS stores them, checked against the radios' exports and NeonPlug's 890 settings map)
ANYTONE_OPTIONS = {
    "Preamble": "5",  # TX preamble duration 300 ms (60 ms steps)
    "LastCallDis": "2",  # Last Caller: call sign
    "DigiMoni": "2",  # Digital Monitor: double slot
    "DateDisKind": "0",  # Time Display: off
    "Beep": "0",  # Key Tone: off
    "Boot_Sound": "0",  # Startup Sound: off
    "SmsFormat": "2",  # SMS Format: DMR (as the 878 exported it after DMR was picked); in Cur_Opt_Ex.json, which the 878's CPS 4.01 beta leaves empty, so set it by hand there
    "Gps": "1",  # GPS receiver on (APRS position, GPS roaming); radios are read with GPS and APRS off, so nothing transmits on the programming cable: off in an export isn't a preference
    # as set by hand on all three radios
    "DSP": "0",
    "RMV1": "0",
    "RMV2": "0",
    "FM_VFO": "0",
    "AutoBKLightTime": "0",
    "GroupTalkHold": "1",
    "ChanNumDisKind": "1",
    # MEM Zone A/B: the zone each side (A main, B sub) was last on, saved by the radio; zone numbers move between builds, so start both on the first zone (ACS - UHF)
    "Work_Zone1": "0",
    "Work_Zone2": "0",
}
# Marked as friends in the JSON codeplugs' digital contact lists
FRIENDS = ("KM7ADN",)


def recipe(cls=Recipe, **kwargs):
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
        # git-ignored website Custom CSV exports
        repeaterbook_exports=COMMON / "repeaterbook",
        scanlists_json=COMMON / "scanlists.json",
        exclude=COMMON / "exclude.csv",
        order=COMMON / "order.csv",
        replacements=COMMON / "replacements.csv",
        digital_contacts_states=CONTACT_STATES if contacts_enabled() else None,
        # 2m-Call is the last channel of each region zone; where a region's scan
        # list is cut to the radio's 50 channels, it takes slot 50
        anytone_scanlist_keep=(CALL_CHANNEL,),
        anytone_channel_overrides=APRS_OVERRIDES,
        anytone_zone_defaults=ZONE_DEFAULTS,
        # FM radio memories: the EAS monitoring-source (Local Primary) FM stations of each region, from the state EAS plans
        anytone_fm_broadcast=COMMON / "fm_broadcast.csv",
        # AM airband memories and zones (890; the 578 gets the memories, the first 100)
        anytone_am_airband=COMMON / "am_airband.csv",
        anytone_options=ANYTONE_OPTIONS,
        digital_contacts_friends=FRIENDS,
    )
    shared.update(kwargs)
    return cls(**shared)
