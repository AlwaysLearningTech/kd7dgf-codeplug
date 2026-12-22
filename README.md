# kd7dgf-codeplug

Codeplugs for the Anytone AT-D578UV III Plus, AT-D878UVII Plus and AT-D890UV (plus OpenGD77), built with a fork of [dzcb](https://github.com/AlwaysLearningTech/dzcb) pinned in `tox.ini`. What's in the codeplug and why: [docs/reference.md](docs/reference.md).

## 1. Build

You need, once: Python 3, `pip install tox`, and your saved RepeaterBook search (WA/OR/ID, open, on-air) exported as **Custom CSV** into `input/common/repeaterbook/` (any file name, e.g. `PNW-all.csv`; git-ignored). Re-export it now and then to refresh the region zones. Which columns to include: [reference](docs/reference.md#making-the-exports).

```bash
tox        # or, with dzcb installed: python3 input/generate_all.py
```

Output goes to `OUTPUT/` (git-ignored). Check for problems with `grep -E "WARNING|ERROR" OUTPUT/*/dzcb.*.log`.

- Don't source `.env.old` (the RepeaterBook API token): the website export is all the build needs.
- Without the RepeaterBook export the build still works but has no R1–R25 region zones (that's the public GitHub build).
- A local build includes the DMR/NXDN contact lists. `KD7DGF_DIGITAL_CONTACTS=0 tox` leaves them out.

## 2. Load a radio

Use the JSON codeplug: it carries channels, zones, scan lists, talkgroups, contacts **and the radio's settings**, so one import does almost everything. The few extra CSVs cover CPS bugs and gaps.

**Every radio, every time**

1. Read the radio in CPS, then save that codeplug (`.LST`) so you can go back.
2. Import the JSON folder (table below), then that radio's extra CSVs.
3. Spot-check: R1 Seattle starts with PSRG (WW7PSR 146.960); GPS Roaming radii aren't 0; Alert Tone frequencies aren't 0; Radio ID 1 is your DMR ID.
4. Write to the radio, then save the new `.LST` and a CSV + JSON export in OneDrive, named with the CPS version and date.

| Radio | CPS | Import JSON from `OUTPUT/Anytone/anytone_json/` | Then import from `OUTPUT/Anytone/anytone/` |
| --- | --- | --- | --- |
| 578 | 1.22 | `578_1_22/` | `578_1_22/DigitalContactList.CSV` (its JSON has no contact table) |
| 878 | 4.01b | `878_4_01/` | `878_4_00/GPSRoaming.CSV` (the JSON import zeroes some radii). If Alert Tone frequencies show 0 (they did on 2026-12-20), also `AlertTone.CSV` from the `4_01b Initial` export |
| 890 | 1.06c | `890_1_06/` | `890_1_05/GPSRoaming.CSV` (radii) and `890_1_05/FM.CSV` (station names). If Alert Tone frequencies show 0, also `AlertTone.CSV` from the `1.06 Initial` export |

The CSV-only route still works: import all the CSVs in the radio's `anytone/` folder together. It doesn't set the radio's settings.

**Once per radio** (the build doesn't set these)

- Talker Alias **off** and Group Call Hang Time **1000 ms** (PNWDigital).
- 878 only: SMS Format **DMR**. Its CPS 4.01 beta exports `Cur_Opt_Ex.json` empty, so the build can't set it (the 578 and 890 get it from the build).
- GPS **on**; GPS (zone) roaming **off** normally, because it disables the sub channel. Put it on a PF key for trips.

## 3. Change a radio setting

The JSON settings (Optional Settings, keys, APRS, band plan, …) live in `input/Anytone/settings/`. To change one, change it in CPS **after reading the radio**, write it, export JSON, then refresh and commit:

```bash
python -m dzcb.anytone_json settings --keep-shared "<CPS JSON export folder>" input/Anytone/settings
```

- Settings that should match on every radio (TX preamble 300 ms, Last Caller call sign, Digital Monitor double slot, Time Display off, Key Tone and Startup Sound off, SMS Format DMR, GPS on, MEM Zone A/B on the first zone, ACS - UHF) are set by the build from `ANYTONE_OPTIONS` in `input/common/recipe.py`, whatever the exports say. Change them there, not in CPS.
- The export must come from a radio read. An export from a CPS that never read a radio has every option zero and band plan 0; importing it changes the radio's band plan, and CPS then won't write to the radio. dzcb refuses such an export.
- All three radios are on band plan 14. The build never changes the band plan: it comes from these settings, and the build only leaves out channels a radio can't tune.
- If the export renames the index file, put the old name back (`D878UV/4_01-JSON.LSTJ`, `D890UV/1_06-JSON.LSTJ`).
- Settings that point at a zone or channel by position (start-up zone, APRS channel) need checking after zones are added or reordered.

## 4. Change channels and zones

Edit only `input/common/`:

| To change | Edit |
| --- | --- |
| A hand-made zone (ACS, MST, simplex, NOAA, RX-only, Seattle DMR+) | `k7abd/<file>.csv` (K7ABD format; names ≤ 16 characters, saved as UTF-8 without BOM) |
| Region zones R1–R25 (center, radius) | `prox.csv` |
| Highway zones RT-… | `routes.csv`, `dmr_sites.csv` |
| Which repeaters a region or highway zone starts with | `leads.csv` |
| PNWDigital / SeattleDMR feed zones | `exclude.csv`, `order.csv`, `replacements.csv` (never copy feed rows in) |
| Zone order | `order.csv` (ACS zones first, then the regions; GPS roaming points are numbered from the final order at build time) |
| Zone default channel, APRS channel options, DMR friends | `recipe.py` (`ZONE_DEFAULTS`, `APRS_OVERRIDES`, `FRIENDS`) |
| FM broadcast and airband memories | `fm_broadcast.csv`, `am_airband.csv` |

## Rules

- RepeaterBook data is for your own radios only: never commit, share or publish the exports, `OUTPUT/`, or a codeplug built from them. Data courtesy of [RepeaterBook.com](https://www.repeaterbook.com).
- Contact lists (RadioID/FCC names) stay local; the public build leaves them out.
- Never commit `.env` or `.env.old`.

## Pending

- **Backlog: 890 NXDN.** The radio switches between NXDN and DMR mode as a whole; an NXDN channel is a D-Digital channel with RAN (EnRan/DeRan) and the NXDN talkgroup's 0-based list position (NxdnIdNum), talkgroups in `PrivateContacts.json` (from the 1_06c 2026.12.20c export: KB7SIK 444.925, RAN 10, World Wide 65000, zone NXDN). Talkgroups to come from the public G4KLX NXDN host list, not RepeaterBook.
- **Seattle DMR+:** talkgroups and timeslots are placeholders until each trustee confirms. W7WWI East Tiger 442.025 is left out (it collides with Seattle/Cap Hill).
- **WW7MST:** the NW Hospital and Tacoma General repeaters are down; T44MST and the hospital channels wait on the members site.
- **Idaho** EAS FM stations aren't in `fm_broadcast.csv` yet.
- **Never import `OptionalSetting.CSV`**: it can corrupt the codeplug, and CPS's own export of it writes 0 for about half the settings. The JSON carries Optional Settings in `option.json` and `Cur_Opt_Ex.json`.
- **CPS JSON import bugs** (not build problems; the JSON dzcb writes has the right values): GPS roaming radii zeroed (890: all; 878: about half) and alert tone frequencies zeroed (890, 878). That's why the extra CSVs are imported.
- **878:** the first JSON import (2026-12-20) failed on the band plan; fixed, since its settings now come from the 4.01b radio read. The CSV-only route is untested.
- **OpenGD77** columns haven't been checked against a current OpenGD77 CPS export.
