# kd7dgf-codeplug reference

What the build puts in each codeplug and why. The steps to build and load are in the [README](../README.md).

## Radios and outputs

| Radio | CPS | Output |
| --- | --- | --- |
| AT-D578UV III Plus | 1.22 (firmware 2.09) | `OUTPUT/Anytone/anytone_json/578_1_22/` (includes 1.25 m) |
| AT-D878UVII Plus | 4.01b | `OUTPUT/Anytone/anytone_json/878_4_01/` (2 m / 70 cm only) |
| AT-D890UV | 1.06c | `OUTPUT/Anytone/anytone_json/890_1_06/` (2 m / 70 cm only) |
| OpenGD77 | — | `OUTPUT/OpenGD77/gb3gf/opengd77/` (CSV import) and `OUTPUT/OpenGD77/dmrconfig/` (`.conf` per radio) |

Each Anytone folder is a JSON codeplug, with a `csv/` subfolder for the few tables to import after it. The build makes a full CSV codeplug first and converts it, then drops it (`anytone_json_only` in `input/Anytone/generate.py`; remove that line to keep the full CSVs in `OUTPUT/Anytone/anytone/`). dzcb can also write CSVs for older CPS versions (`578_1_11`, `578_1_21`, `868_1_39`, `878_1_21`): add one to `output_anytone` in the same file.

Why each CSV is still needed:

| CSV | Radios | Why |
| --- | --- | --- |
| `Zone.CSV`, `DMRZone.CSV` | all | The JSON import overwrites a zone only as far as the new channel list goes. If the zone in the radio was longer, its old last channels stay and now point at unrelated channels. Not confirmed yet that this CSV clears them. |
| `GPSRoaming.CSV` | all | The JSON import loses radii above 32,767 m and the hundredths of a minute. |
| `AlertTone.CSV` | 878, 890 | The JSON import loses the tone frequencies. Written from the shared settings (`settings/common/ToneTip_*.json`). The 578's CPS has no such CSV. |
| `FM.CSV` | 890 | The JSON has no FM station names. |
| `DigitalContactList.CSV` | 578 | Its JSON has no contact table. |

Talkgroups get State/Country/Remarks from Brandmeister when the Brandmeister talkgroup with that ID has a matching name. The 578 and 890 hold 16 GPS roaming points, the 878 32. A roaming radius is at most 65,535 m (40.7 mi): the radio stores it in 16 bits. A bigger region gets two (or more) points of that radius, each centered on a cluster of the region's repeaters.

**Digital contacts.** Local builds also write the DMR contact list (578/878: `DigitalContactList.CSV`, 890: `DMRDigitalContactList.CSV`) and the 890's NXDN list (`NXDigitalContactList.CSV`): every RadioID user in WA, OR, ID, MT and AK (`CONTACT_STATES` in `input/common/recipe.py`). RadioID usually has only a first name, so the build fills in missing names from the FCC amateur license database (licenses held by individuals: the active one, else the newest expired one). About 40 contacts keep a single name: club and other non-individual licenses, and callsigns the FCC doesn't have. Names longer than the radio's 16 characters become first name and last initial. The lists hold people's names and cities, so the public CI build and its release ZIP leave them out (`KD7DGF_DIGITAL_CONTACTS`). The downloads are cached by dzcb (RadioID for a day, the FCC's 190 MB file for a week).

**FM radio memories.** `input/common/fm_broadcast.csv` lists the FM stations the state EAS plans name as monitoring sources (Local Primary stations), grouped by area, Washington first. They are for emergency information, not entertainment: Washington from WA-PAWS Tab C5B (2021-09-14); Portland-Vancouver, the Columbia Gorge, Eugene/Corvallis, Bend and Roseburg from the Oregon State EAS Plan v15 (2018). Salem's and Medford's Local Primaries are TV stations, so those areas rely on KOPB 91.5 and KWRZ 105.3. Idaho's stations aren't in yet. The 890 shows the names. The 578 and 878 have no FM name column, so they get the frequencies only. The radios have no AM broadcast band, so AM-only sources such as the state PEP KIRO 710 are reached through their FM partners (KIRO-FM 97.3 monitors 710).

**AM airband.** `input/common/am_airband.csv` holds the airband memories by zone (890: memories and zones; 578: memories only, the first 100; the 878 has no airband tables). It starts with an Emergency zone: VHF and UHF guard (121.5, 243.0), the SAR on-scene frequency 123.1, and helicopter air-to-air 123.025, all scanned. Your Sea-Tac, Boeing Field, Renton, seaplane and airline channels follow, and Renton now has its own zone. Names must be unique, because the CPS zone table lists members by name: repeated names became name plus frequency (`SEA App 123.9`, `B FltTst 227.8`). A channel with no zone stays a memory only. The 578 leaves out the last one (S50 CTAF).

**NOAA and the state relay.** The NOAA Wx channels use the NWS numbers (WX1 162.550 … WX7 162.525). Seattle (KHB60) and Portland (KIG98) are both WX1. `RX NIFOG/MutAid` also has `WA SRN 155.475`, a receive-only channel with no tone for the Washington State Relay Network, which carries state EAS traffic to broadcasters. `VLAW-31` on the same frequency stays at 156.7, per NIFOG.

**JSON codeplugs (578, 878, 890).** 578 CPS 1.22, 878 CPS 4.01 (beta) and 890 CPS 1.06 can import and export a codeplug as JSON, which also carries the radio's settings (Optional Settings, keys, APRS, airband zones, Radio IDs, ...). Every build writes `anytone_json/578_1_22/`, `anytone_json/878_4_01/` and `anytone_json/890_1_06/`: each radio's settings from `input/Anytone/settings/` with this build's channels, zones, scan lists, talkgroups and GPS roaming, so one import loads everything and nothing has to be merged by hand. The settings folder holds your callsign, DMR ID and NXDN ID (public on RadioID anyway) and no repeater or contact data.

The settings are shared between the radios: `settings/common/` holds the 49 files that are the same on every radio (DTMF, 2/5-tone, alert tones, SMS, Radio IDs, most APRS tables, ...), and `settings/D578UV/`, `settings/D878UV/` and `settings/D890UV/` hold only what differs: Optional Settings (the two models have different settings, and you set some differently, such as the APRS SSID and icon), keys, airband and FM lists, VFOs, and the 890's NXDN, MDC and AM zone tables.

To change a setting: change it in CPS on one radio, export JSON, then refresh the folder and commit it:

```sh
.tox/py3/bin/python -m dzcb.anytone_json settings --keep-shared "<CPS JSON export folder>" input/Anytone/settings
```

That keeps only the settings: the tables the build generates (channels except the VFOs, zones, scan lists, talkgroups, GPS roaming) and contact lists are left out. The other radios' settings stay, and the split into `common/` and model folders is redone: a shared file you change on one radio moves into the model folders until the other radios have it too, so export from each radio after changing a shared setting. Some settings point at a zone or channel by position (start-up zone, A/B zone, APRS channel), so check them after zones are added or reordered. To bring a radio in line with the others, add `--keep-shared`: files already in `common/` keep the shared version, not the export's (the 878's settings come from its 4.01b export "2026.12.22 Fixed", refreshed that way, with your APRS call sign, path and icon put back). The 878 and 890 JSON codeplugs include the DMR contact list (`RxContacts.json`); the 578's JSON has no contact table, so import its contact CSV. The 890's JSON has the NXDN contacts too. Contacts in `FRIENDS` (`input/common/recipe.py`) are marked as friends in the JSON contact lists. Refresh the 878 and 890 with `--keep-shared` while the CPS JSON import bug lasts (see Pending in the README): a radio that was loaded from JSON exports its alert tone frequencies as 0, and `--keep-shared` keeps the good shared copies. Settings only one radio has stay in its folder: the 890's alert channel settings and its 5-tone long-tone duration (70, the 890's own value) are in `settings/D890UV/`.

## Zones

| Zones | Source |
| --- | --- |
| R1 Seattle … R25 Pocatello/IF | RepeaterBook, analog-capable, 25 non-overlapping regions in WA, OR and ID, at most 50 channels each (local builds only) |
| ACS - UHF, ACS - VHF, ACS - 1.25m, ACS - Narrow, ACS - Data | `Analog__W7ACS.csv`, from the ACS ICS-217A (2025-09-17), by band. 6 m data channels are in the file but no radio here tunes them, so the build drops them; the 878 and 890 also drop ACS - 1.25m |
| WW7MST | `Analog__WW7MST.csv` |
| Seattle/*, Sea *, Bellevu/Cougar*, statewide sites | PNWDigital and SeattleDMR feeds |
| Seattle DMR+ | `Digital-Others__Seattle-DMR-Extra.csv`, DMR repeaters not in either feed, cross-checked against RadioID's repeater list (2026-12-16) |
| RT-I5-N2S, RT-I90-W2E, RT-US2-W2E, RT-US12-W2E, RT-I82-W2E, RT-US395-N2S, RT-I84-W2E | Highway zones, `RT-<highway>-<direction>`, analog and DMR together: 2m-Call, pinned leads, the RepeaterBook highway export's wide-coverage FM repeaters in direction of travel (only in builds with website exports), and the PNWDigital sites for that highway from `Digital-Others__Corridors.csv` on the wide-area talkgroup (I-5 1 on I-5, Washington 1 elsewhere), FM and DMR together ordered by location in the direction of travel. US-12 and I-84 have no DMR sites yet. |
| Ham Simplex, NOAA Wx, Beachnet | `k7abd/` |
| RX NIFOG/MutAid, RX NPS Rainier, RX GMRS/FRS/MURS, RX Business, RX Marine, RX WA Ferries, RX WA Amtrak, ACS - GMRS | receive only (TX Prohibit On) |

### Listening on ferries and trains

**RX WA Ferries.** `WSF Deck` is the deck-to-shore channel, listed as analog on [RadioReference](https://www.radioreference.com/db/aid/2299) (page dated October 2024). Bridges use marine 13 (ship to ship) and Seattle Traffic: 14 south of about Everett and Admiralty Inlet, 5A north of it ([33 CFR 161.12](https://www.law.cornell.edu/cfr/text/33/161.12)). 16 is distress and calling, 22 the Coast Guard. Ferry operations also has a talkgroup on WSDOT's [P25 trunked system](https://www.radioreference.com/db/sid/10705), which none of these radios can receive.

**RX WA Amtrak.** Channels are named by host and AAR channel number, as crews say them. Trains talk to the dispatcher, and trackside detectors report, on the road channel of the line they're on:

| Line | Road channel, in order |
| --- | --- |
| Cascades, Coast Starlight: Seattle to Portland | 70 to Tukwila, 87 to Tenino, 66 to Felida (north of Vancouver), 76 to Portland |
| Cascades: Seattle to the border | 70 to Edmonds, 76 to White Rock BC |
| Empire Builder: Seattle to Spokane | 70 to Edmonds, 76 to Everett, 66 to Latah Jct, 76 into Spokane |
| Empire Builder: Portland to Spokane | 76 to Washougal, 87 to Pasco, 89 in Pasco, 70 to Latah Jct, 76 into Spokane |
| Empire Builder: Spokane to Idaho | 76 to Sandpoint, then 54 |

`BNSF54` is also maintenance of way, and switching in Spokane. `AMTK23` is Seattle station services, `AMTK45` Seattle mechanical, `AMTK62` switching in Portland and Spokane, `AMTK16` low-power handhelds at Portland station. Sources: On Track On Line ([Cascades](https://on-track-on-line.com/amtfreq-casc.shtml), [Empire Builder](https://on-track-on-line.com/amtfreq-bldr.shtml)) and [RadioReference](https://www.radioreference.com/db/aid/9298); BNSF's 2011 Northwest Division timetable has the same channels for the lines checked. No source covers the Point Defiance Bypass (Tacoma to Nisqually) separately.

### GMRS

GMRS/FRS channels are receive only on the ham radios: they are not Part 95 certified. The [GMRS radios](#chirp-radios) transmit on them.

Each region starts with two lead repeaters, the ones most likely to have someone listening, for example in the middle of the night:

- **Pinned** repeaters in `input/common/leads.csv` come first (call sign and frequency per zone, e.g. PSRG in R1, WR7ADX in R12). They're local knowledge: RepeaterBook doesn't record how busy a repeater is. A pin works even if the repeater isn't in that zone's RepeaterBook data (it's taken from another export, or defined by the optional Input Frequency and tone columns), and pins work in the highway zones too, right after 2m-Call.
- The remaining lead slot goes to the best score: wide-area coverage and links to EchoLink/IRLP/AllStar count most, ARES/RACES/SKYWARN a little, minus 1 point per 10 miles from the region center. Only 2 m and 70 cm repeaters (every radio can tune them) and one per call sign and site.

The rest follow nearest first. The score is a hint, not a promise someone is monitoring; for a real emergency with phone service, call 911 first.

`2m-Call 146.520` is the first channel of every highway FM zone (`routes.csv`), so it's the default channel while traveling and is in those zones' scan lists. It's also the last channel of each region zone (R1–R25) and of its scan list: a scan list holds 50 channels, so in a region with more, the scan list is the zone's first 49 channels plus 2m-Call. Zones from the K7ABD inputs don't get it; it's also first in Ham Simplex and in the Mon Seattle and Mon MST scan lists. `input/common/recipe.py` adds it to the highway and region zones at build time from the Ham Simplex file; don't add it to other files by hand. Each build also clears dzcb's cache folder so files from earlier builds can't leak in.

## RepeaterBook exports

Builds use your saved multi-state RepeaterBook search, exported as Custom CSV into `input/common/repeaterbook/`. It's already filtered to open, on-air repeaters, and re-downloading it refreshes the regions. The build makes no RepeaterBook API requests: dzcb has the API turned off until RepeaterBook approves dzcb, and the website export is a better source here anyway (the API caps an export at 1000 listings and has no highway listings).

The exports are for your own personal, non-commercial use. No publication, sharing or redistribution of RepeaterBook data or of codeplugs built from it, so the public build and release ZIPs leave the regions out. Every build deletes its intermediate files in `OUTPUT/*/cache/` when it finishes, so only the finished radio files are kept.

Data courtesy of [RepeaterBook.com](https://www.repeaterbook.com).

### Making the exports

The regions are built locally from RepeaterBook's own website exports. Those are allowed for a logged-in member's personal, non-commercial use and may not be shared, so this route is local only: never commit the exports, put them in a GitHub secret, or publish a build made from them.

1. On repeaterbook.com, logged in, search every repeater in WA, OR and ID, limited to the 2 m, 1.25 m and 70 cm bands, the FM and DMR modes, open repeaters and on-air status. One statewide export is enough: dzcb cuts the regions out of it with the centers and radii in `input/common/prox.csv` (table below), keeps analog-capable repeaters for them, and uses the DMR listings to place the highway DMR sites. Changing a region needs no new search. Custom CSV has no open/closed column, so if your search can't filter on it, remove private and closed repeaters from the export by hand. Several files also work (e.g. one per state); overlapping rows are merged.
2. Export the result with **Custom CSV** (offered to subscribers). Include at least Callsign, Frequency, Input Frequency, PL Tone, TSQ Tone, City, Landmark, State, Latitude and Longitude, and FM (analog). Add Use and Operational Status if they're offered; otherwise closed and off-air repeaters can't be filtered out (the build warns), so list any you find in `exclude.csv`. CHIRP, TravelPlus, KML/GPX and the Anytone export don't work: they lack coordinates or tones.
3. For the highway zones, export each RepeaterBook named-highway listing (these list only wide-coverage repeaters, already in direction of travel) the same way, into `input/common/repeaterbook/routes/` with the file names in `input/common/routes.csv` (e.g. `Route-wa-I-5-n2s.csv`). RepeaterBook exports a highway one state at a time: to extend a zone into another state, add a row with the same Zone Name and that state's file (e.g. `RT-I5-N2S,routes/Route-or-I-5-n2s.csv,…`); rows are joined in order, without duplicates. A missing file is skipped. Highway zones only come from exports.
   To order the DMR sites among the FM repeaters, the build looks up each site listed in `input/common/dmr_sites.csv` by call sign, frequency and city; sites it can't place keep their list order and are named in a build warning. A site can instead get Lat/Long in `dmr_sites.csv`, but only from a public source, never copied from RepeaterBook.
4. Save the statewide export in `input/common/repeaterbook/` (e.g. `PNW-all.csv`) and build as usual (`tox`). That folder is git-ignored apart from its README, and the public CI build fails if an export is ever committed there.

| Region | Center (lat, long) | Near | Radius |
|---|---|---|---|
| R1 Seattle | 47.6600, -122.3300 | Seattle, WA | 20 mi |
| R2 Eastside | 47.6000, -122.0500 | Sammamish, WA | 25 mi |
| R3 South King | 47.3600, -122.2200 | Kent, WA | 15 mi |
| R4 Tacoma | 47.1700, -122.4200 | Tacoma, WA | 20 mi |
| R5 Everett | 47.9800, -122.1500 | Everett, WA | 25 mi |
| R6 North Sound | 48.6500, -122.4500 | Mount Vernon, WA | 40 mi |
| R7 Kitsap/OlyPen | 47.8500, -123.0000 | Quilcene, WA | 40 mi |
| R8 Olympia | 46.8500, -122.8500 | Tenino, WA | 35 mi |
| R9 WA Coast | 46.7500, -123.8000 | Raymond, WA | 40 mi |
| R10 Vancouver WA | 45.7200, -122.6000 | Vancouver, WA | 30 mi |
| R11 Yakima/Ellen | 46.8000, -120.5000 | Yakima, WA | 40 mi |
| R12 Wenatchee | 47.7000, -120.0000 | Wenatchee, WA | 40 mi |
| R13 Tri-Cities | 46.2500, -119.2500 | Pasco, WA | 40 mi |
| R14 Spokane | 47.6600, -117.4300 | Spokane, WA | 40 mi |
| R15 PDX West | 45.5000, -122.8800 | Beaverton, OR | 15 mi |
| R16 PDX East | 45.4200, -122.5500 | Happy Valley, OR | 18 mi |
| R17 N ID | 47.7000, -116.7000 | Coeur d'Alene, ID | 40 mi |
| R18 Salem | 44.9500, -123.0000 | Salem, OR | 30 mi |
| R19 Eugene/Corv | 44.3000, -123.1000 | Junction City, OR | 35 mi |
| R20 Bend | 44.1000, -121.3000 | Bend, OR | 40 mi |
| R21 Medford | 42.3500, -122.9000 | Medford, OR | 40 mi |
| R22 Boise | 43.6000, -116.2500 | Boise, ID | 40 mi |
| R23 Lewiston | 46.4000, -116.9500 | Lewiston, ID | 40 mi |
| R24 Twin Falls | 42.6000, -114.4500 | Twin Falls, ID | 40 mi |
| R25 Pocatello/IF | 43.2000, -112.2000 | Blackfoot, ID | 40 mi |

These come from `input/common/prox.csv`; edit a region there. The regions don't overlap: each repeater goes to the nearest region center within that region's radius, and remote areas fall outside every region (the highway zones cover the main roads). Each region holds at most 49 repeaters plus 2m-Call, so its scan list fits the 578 and 878's 50 channels; Seattle, Portland and Eugene are split for that. Washington comes first, then Portland, then the rest of Oregon and Idaho, because the 578 and 890 hold 16 GPS roaming points (the 878 holds 32) and keep the first ones. Rows outside WA, OR and ID are dropped. The exports themselves are inputs and stay until you delete them, so re-export when they get stale.

Region data courtesy of RepeaterBook.com.

## Layout

```text
.github/workflows/        public build (no regions), release upload
input/
  common/                 shared by every radio
    k7abd/                hand-maintained zones (K7ABD CSV)
    prox.csv              RepeaterBook regions (built from website exports)
    routes.csv            highway zones (RT-…), one row per RepeaterBook highway export
    leads.csv             repeaters pinned first in a region or highway zone
    dmr_sites.csv         where each highway DMR site is (call sign/frequency/city to look up, or lat/long)
    repeaterbook/         your RepeaterBook website exports (git-ignored, local only)
      PNW-all.csv         one statewide export, WA/OR/ID (any name works)
      routes/             highway exports
    order.csv             zone order; ACS zones first, then the regions
    exclude.csv           zones dropped from the PNWDigital/SeattleDMR feeds
    replacements.csv      name replacements (regex)
    scanlists.json        extra scan lists
    recipe.py             shared build settings; adds 2m-Call to highway and region zones, purges RepeaterBook data
  Anytone/generate.py     578 / 878 / 890
  OpenGD77/generate.py    GB3GF + dmrconfig
  generate_all.py         builds every radio; use this, not the per-radio scripts
```

## Editing

- Keep channel names to 16 characters or fewer; zone names must be unique across files. One zone per file, unless a single file holds every channel of the zones it uses.
- Save CSVs as UTF-8 without a BOM.
- File formats: [dzcb README](https://github.com/mycodeplug/dzcb#dzcb).

## BTECH UV-Pro

Analog only: six groups of 30 channels, names of 10 characters. The build leaves out DMR and 1.25 m channels. A channel that is TX Prohibit in the CSVs or would transmit outside the amateur bands gets `tx_dis` on.

- **Names** are the ACS code (`V01PSR`), data code plus kHz (`D03 144900`), or call sign and start of the city. Turn on the name + frequency display (firmware 0.9.3 and later).
- **Unused slots** hold a receive-only channel named `Empty` (146.520, out of scans). HTCommander skips blank rows and closes the gap, which moved APRS out of slot 30.
- **2m-Call is slot 29** of every region and highway file (the `End` column in `groups.csv`).
- **APRS is slot 30 of every group.** HTCommander needs a channel named exactly `APRS`, and only sees it if it's in the group in use. It's out of scans and has busy channel lockout on.
- **ACS DATA** isn't scanned.
- **Zones too long for a group** are split: `R1-Seattle.csv`, `R1-Seattle-2.csv`.
- **Airband** files are AM and receive only. NOAA isn't a group: the radio has its own weather channels and alert.

### Firmware

From BTECH's [changelog](https://baofengtech.com/uv-pro-firmware-changelog/): 0.9.6-2 fixes channel sync from phone to radio and NOAA channels turning up in every scan, and adds linked group scanning. So update before importing. Back up the groups, update in the BTECH app (get the newest app first), do a factory reset, then import. If the screen stays off after flashing: power off, hold the green OK key and power on.

HTCommander's guide says to restore a backup only to the same firmware version, so after an update use the CSVs and keep the backup as a record of the settings.

### Scanning

**Radio Settings > Scan List**: check the groups to scan, for example ACS RPT and the region you have loaded. `00.CURRENT` adds whichever group is in use; clear it to scan only the checked groups.

### APRS

- Signaling format **APRS**, digital channel **APRS** (slot 30), digital mute on.
- Path `WIDE1-1,WIDE2-1` (choose Customize).
- Its own SSID: the 878 is KD7DGF-7, and two radios beaconing under one SSID make one jumping track.
- Smart beaconing on; **Max Interval** (General Settings > Digital Mode, 0.9.2 and later) sets the longest time between beacons.

## CHIRP radios

**K6** (still supported, though not in use now): memories follow the ACS codes.

| Memories | Contents |
| --- | --- |
| 1–99 | R1 Seattle, then R2 Eastside from 51 (local builds only) |
| 100 + n | ACS VHF (`V24` is 124) |
| 200 + n | ACS UHF (`U24` is 224); the narrow versions of U03 and U05 are left out |
| 300 + n | ACS 1.25 m |
| 400 + n | GMRS/FRS channel n, receive only; ACS GMRS repeaters from 430 |
| 500 + n | ACS data |
| 600–699 | Ham simplex, WW7MST (640), Beachnet (650) |
| 700–829 | Receive only: business, NIFOG (750), Rainier (800), marine (810), MURS (820) |
| 830–989 | Airband, AM, receive only |
| 990–996 | NOAA |

Only the ACS VHF, UHF and 1.25 m memories are scanned.

**GMRS radios**: 1–14 are the FRS/GMRS simplex channels (8–14 narrow, half a watt). Repeaters start at 15: ACS repeaters first in the Seattle files, nearest first in the Spokane files. GMRS 15–22 simplex and NOAA come last. Transmit is off on everything that isn't GMRS.

- RepeaterBook's GMRS export has no coordinates, so repeaters are ordered by their city's position (`input/Baofeng/wa_places.csv`, from the Census Bureau and USGS).
- Repeaters with the same frequency and tones share one memory, named for the nearest.
- Names are the city, or the site where a city has several. The call sign is in the CSV's Comment column.
