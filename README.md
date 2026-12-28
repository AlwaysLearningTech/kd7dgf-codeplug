# kd7dgf-codeplug

Codeplugs for the Anytone AT-D578UV III Plus, AT-D878UVII Plus and AT-D890UV, the BTECH UV-Pro, the Baofeng K6 and GMRS handhelds (through CHIRP) and OpenGD77, built with a fork of [dzcb](https://github.com/AlwaysLearningTech/dzcb) pinned in `tox.ini`. What's in the codeplug and why: [docs/reference.md](docs/reference.md).

## 1. Build

You need, once: Python 3, `pip install tox`, and your saved RepeaterBook search (WA/OR/ID, open, on-air) exported as **Custom CSV** into `input/common/repeaterbook/` (any file name, e.g. `PNW-all.csv`; git-ignored). For the GMRS radios, put RepeaterBook's GMRS export for Washington (CHIRP format) in the same folder. Re-export now and then to refresh. Which columns to include: [reference](docs/reference.md#making-the-exports).

```bash
tox        # or, with dzcb installed: python3 input/generate_all.py
```

Output goes to `OUTPUT/` (git-ignored). Check for problems with `grep -E "WARNING|ERROR" OUTPUT/*/dzcb.*.log` (the RepeaterBook "for your own use only" warning is normal). A channel that would transmit outside the amateur bands (or outside GMRS, on the GMRS radios) is kept with transmit turned off; one the radio can't tune is left out of that radio's files.

- Without the RepeaterBook export the build still works but has no R1–R25 region zones (that's the public GitHub build).
- A local build includes the DMR/NXDN contact lists. `KD7DGF_DIGITAL_CONTACTS=0 tox` leaves them out.

## 2. Load a radio

Each radio has one folder in `OUTPUT/Anytone/anytone_json/`. The JSON carries channels, zones, scan lists, talkgroups, contacts **and the radio's settings**. Its `csv/` subfolder holds only the tables the CPS JSON import gets wrong or can't carry, so import those after it, every time. That makes one JSON import and one CSV import.

| Radio | CPS | 1. Import the JSON | 2. Then import the CSVs |
| --- | --- | --- | --- |
| 578 | 1.22 | `578_1_22/export.LSTJ` | `578_1_22/csv/578_1_22.LST` |
| 878 | 4.01b | `878_4_01/4_01-JSON.LSTJ` | `878_4_01/csv/878_4_01.LST` |
| 890 | 1.06c | `890_1_06/1_06-JSON.LSTJ` | `890_1_06/csv/890_1_06.LST` |

The `.LST` lists only the files in that `csv/` folder. If CPS doesn't accept the short list, pick the files one by one in the import window instead, the zone file first.

**Every radio, every time**

1. Turn GPS and APRS transmit off on the radio, connect the cable, read it in CPS, and save that codeplug (`.LST`) so you can go back.
2. Import the JSON, then the CSVs (table above).
3. Export JSON + CSV to OneDrive, named with the CPS version and date, and check it before writing to the radio:

   ```bash
   .tox/py3/bin/python -m dzcb.anytone_json check OUTPUT/Anytone/anytone_json/<radio> "<export folder>"
   ```

   No zone may be listed as having kept old channels. Normal leftovers: `GCall_List`, `Tone5Info` ToneLong, `alert_Information` DigiChan, `Work_Zone2`, and on the 890 `PrivateRxContacts` (CPS drops the first NXDN contact), `PrivateContacts` (your own NXDN talkgroups), `AmChannelList_CH_Scan` and `MainState`.
4. Write to the radio.

**878 only:** set SMS Format to **DMR** by hand. Its CPS 4.01 beta exports `Cur_Opt_Ex.json` empty, so the build can't set it.

Once per radio, look that Talker Alias is **off** and Group Call Hang Time is **1000 ms** (PNWDigital). The settings carry both.

GPS (zone) roaming stays **off** normally, because it disables the sub channel. Put it on a PF key for trips.

### BTECH UV-Pro

Files are in `OUTPUT/UV-Pro/uvpro/`, one per channel group (30 channels, APRS always in slot 30). `1-ACS-RPT`, `2-ACS-SMPLX` and `5-ACS-DATA` go in groups 1, 2 and 5. Groups 3, 4 and 6 are for files from `swap/`: a region, a highway, airband or a receive-only list such as ferries or Amtrak.

1. Back up first: in HTCommander, **Help > Radio Backup**; or share the channel groups from the BTECH UV Programmer app.
2. Import each CSV into its group with the BTECH app and name the group. HTCommander opens the same files, and you drag the channels into the radio.
3. After importing a region with a DCS repeater (for example `WA7FW Fed3` in R3 South King), check that the tone arrived. HTCommander ignores a DCS tone as written (`172N`), so set it by hand there. Groups 1, 2 and 5 have none.

Settings and firmware: [reference](docs/reference.md#btech-uv-pro).

### Baofeng and Radioddity (CHIRP)

Files are in `OUTPUT/Baofeng/chirp/`:

| File | Radio | Transmits on |
| --- | --- | --- |
| `K6.csv` | Baofeng K6 (supported, not in use now) | ham bands |
| `UV-5G-Plus-Seattle.csv`, `UV-5G-Plus-Spokane.csv` | Radioddity UV-5G Plus | GMRS |
| `UV-5G-Seattle.csv`, `UV-5G-Spokane.csv` | Radioddity UV-5G | GMRS |
| `UV-9G-Kids.csv` | Baofeng UV-9G | GMRS 1–14 |

1. In CHIRP, download from the radio and save the image, so you can go back.
2. Select all memories and delete them. An import only replaces the memories it fills, so old channels stay otherwise.
3. **File > Import** the CSV, then upload.

Never import RepeaterBook's GMRS file straight into CHIRP: it leaves `Duplex` blank, so the radio would transmit on the repeater's output. The build corrects that.

## 3. Change a radio setting

The JSON settings (Optional Settings, keys, APRS, band plan, …) live in `input/Anytone/settings/`. To change one, change it in CPS **after reading the radio**, write it, export JSON, then refresh and commit:

```bash
.tox/py3/bin/python -m dzcb.anytone_json settings --keep-shared "<CPS JSON export folder>" input/Anytone/settings
```

- Settings that should match on every radio (TX preamble 300 ms, Last Caller call sign, Digital Monitor double slot, Time Display off, Key Tone and Startup Sound off, SMS Format DMR, GPS on, MEM Zone A/B on the first zone, ACS - UHF, and a few display and call-hold options you had set the same by hand) are set by the build from `ANYTONE_OPTIONS` in `input/common/recipe.py`, whatever the exports say. Change them there, not in CPS.
- The export must come from a radio read. An export from a CPS that never read a radio has every option zero and band plan 0; importing it changes the radio's band plan, and CPS then won't write to the radio. dzcb refuses such an export.
- GPS and APRS are off in a radio read only to keep the radio from transmitting on the programming cable, so the build ignores that and turns GPS on.
- Don't refresh from a freshly initialized radio: it has factory settings, including the APRS call sign BG6LKK. Look at the diff before committing.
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
| UV-Pro groups (which zones, which slot, scanned or not) | `../UV-Pro/groups.csv` |
| CHIRP radios (which zones, which memories, scanned or not) | `../Baofeng/<radio>.csv` |
| FM broadcast and airband memories | `fm_broadcast.csv`, `am_airband.csv` |

## Rules

- RepeaterBook data is for your own radios only: never commit, share or publish the exports, `OUTPUT/`, or a codeplug built from them. Data courtesy of [RepeaterBook.com](https://www.repeaterbook.com).
- Contact lists (RadioID/FCC names) stay local; the public build leaves them out.
- Never commit `.env.old`.

## Pending

- **Backlog: 890 NXDN.** The radio switches between NXDN and DMR mode as a whole; an NXDN channel is a D-Digital channel with RAN (EnRan/DeRan) and the NXDN talkgroup's 0-based list position (NxdnIdNum), talkgroups in `PrivateContacts.json` (from the 1_06c 2026.12.20c export: KB7SIK 444.925, RAN 10, World Wide 65000, zone NXDN). Talkgroups to come from the public G4KLX NXDN host list, not RepeaterBook.
- **Seattle DMR+:** talkgroups and timeslots are placeholders until each trustee confirms. W7WWI East Tiger 442.025 is left out (it collides with Seattle/Cap Hill).
- **WW7MST:** the NW Hospital and Tacoma General repeaters are down; T44MST and the hospital channels wait on the members site.
- **Idaho** EAS FM stations aren't in `fm_broadcast.csv` yet.
- **Never import `OptionalSetting.CSV`**: it can corrupt the codeplug, and CPS's own export of it writes 0 for about half the settings. The JSON carries Optional Settings in `option.json` and `Cur_Opt_Ex.json`.
- **CPS JSON import bugs** (the JSON dzcb writes has the right values): a zone that was longer before keeps its old last channels (42 zones on the 890, 14 on the 878, 2026-12-22); GPS roaming radii and minutes are lost; alert tone frequencies are lost. The CSVs in `csv/` are there for these. GPSRoaming and AlertTone are confirmed fixes. The zone CSV is **not confirmed yet**: run the check in step 3. If zones still show extra channels, delete all zones in CPS before importing.
- **UV-Pro**: the CSVs haven't been imported into the radio yet. To confirm: the DCS form (`172N`), 10-character names, the `Empty` fillers, and AM channels.
- **CHIRP radios**: the CSVs load without errors in CHIRP's drivers for these radios, but haven't been uploaded to one.
- **Backlog: more GMRS sources.** A myGMRS export (it covers Oregon and Idaho too).
- **Backlog: RepeaterBook API and GPX.** The [API](https://www.repeaterbook.com/wiki/doku.php?id=api) has GMRS (`stype=gmrs`) but needs an approved token first, and responses can't be kept beyond the immediate job without written approval. [GPX](https://www.repeaterbook.com/wiki/doku.php?id=gpx) gives waypoints, which would supply the coordinates the GMRS export lacks; check an exported file for its fields.
- **OpenGD77** columns haven't been checked against a current OpenGD77 CPS export.
