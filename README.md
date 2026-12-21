# kd7dgf-codeplug

Western Washington DMR/analog codeplugs for the Anytone AT-D578UV III Plus, AT-D878UVII Plus and AT-D890UV, plus OpenGD77. Built with a fork of [dzcb](https://github.com/AlwaysLearningTech/dzcb) (tag `v0.3.11+kd7dgf.12`, branch `kd7dgf/0.3.11`). The fork's changes are offered upstream as [mycodeplug/dzcb#94–#103](https://github.com/mycodeplug/dzcb/pulls).

## Radios and outputs

| Radio | CPS | Output |
| --- | --- | --- |
| AT-D578UV III Plus | 1.22 (firmware 2.09) | `OUTPUT/Anytone/anytone/578_1_22/` (includes 1.25 m) and `OUTPUT/Anytone/anytone_json/578_1_22/` (JSON, see below) |
| AT-D878UVII Plus | 4.00 (4.01 beta for JSON) | `OUTPUT/Anytone/anytone/878_4_00/` (2 m / 70 cm only) and `OUTPUT/Anytone/anytone_json/878_4_01/` (JSON, see below) |
| AT-D890UV | 1.06 | `OUTPUT/Anytone/anytone/890_1_05/` (2 m / 70 cm only; 1.06 reads the 1.05 CSV format) and `OUTPUT/Anytone/anytone_json/890_1_06/` (JSON, see below) |
| OpenGD77 | — | `OUTPUT/OpenGD77/gb3gf/opengd77/` (CSV import) and `OUTPUT/OpenGD77/dmrconfig/` (`.conf` per radio) |

Each Anytone folder has Channel, Zone (890: DMRZone), ScanList and TalkGroups (578: ContactTalkGroups, 890: DMRTalkGroups) CSVs. Talkgroups get State/Country/Remarks from Brandmeister when the Brandmeister talkgroup with that ID has a matching name. When region zones are built (see below), `GPSRoaming.CSV` is written too: the 578 and 890 hold 16 roaming points, the 878 32. A roaming radius is at most 65,535 m (40.7 mi): the radio stores it in 16 bits. A bigger region gets two (or more) points of that radius, each centered on a cluster of the region's repeaters, so R2 and R4–R8 have two each (14 points). Each build removes Anytone folders for CPS formats it no longer writes.

**Digital contacts.** Local builds also write the DMR contact list (578/878: `DigitalContactList.CSV`, 890: `DMRDigitalContactList.CSV`) and the 890's NXDN list (`NXDigitalContactList.CSV`): every RadioID user in WA, OR, ID, MT and AK (`CONTACT_STATES` in `input/common/recipe.py`). RadioID usually has only a first name, so the build fills in missing names from the FCC amateur license database (licenses held by individuals: the active one, else the newest expired one). About 40 contacts keep a single name: club and other non-individual licenses, and callsigns the FCC doesn't have. Names longer than the radio's 16 characters become first name and last initial. The lists hold people's names and cities, so the public CI build and its release ZIP leave them out (`KD7DGF_DIGITAL_CONTACTS`). The downloads are cached by dzcb (RadioID for a day, the FCC's 190 MB file for a week).

**FM radio memories.** `input/common/fm_broadcast.csv` lists the FM stations the state EAS plans name as monitoring sources (Local Primary stations), grouped by area, Washington first. They are for emergency information, not entertainment: Washington from WA-PAWS Tab C5B (2021-09-14); Portland-Vancouver, the Columbia Gorge, Eugene/Corvallis, Bend and Roseburg from the Oregon State EAS Plan v15 (2018). Salem's and Medford's Local Primaries are TV stations, so those areas rely on KOPB 91.5 and KWRZ 105.3. Idaho's stations aren't in yet. The 890 shows the names. The 578 and 878 have no FM name column, so they get the frequencies only. The 890's JSON FM table has no names either, so import FM.CSV after a JSON import to get them. The radios have no AM broadcast band, so AM-only sources such as the state PEP KIRO 710 are reached through their FM partners (KIRO-FM 97.3 monitors 710).

**AM airband.** `input/common/am_airband.csv` holds the airband memories by zone (890: memories and zones; 578: memories only, the first 100; the 878 has no airband tables). It starts with an Emergency zone: VHF and UHF guard (121.5, 243.0), the SAR on-scene frequency 123.1, and helicopter air-to-air 123.025, all scanned. Your Sea-Tac, Boeing Field, Renton, seaplane and airline channels follow, and Renton now has its own zone. Names must be unique, because the CPS zone table lists members by name: repeated names became name plus frequency (`SEA App 123.9`, `B FltTst 227.8`). A channel with no zone stays a memory only. The 578 leaves out the last one (S50 CTAF).

**NOAA and the state relay.** The NOAA Wx channels use the NWS numbers (WX1 162.550 … WX7 162.525). Seattle (KHB60) and Portland (KIG98) are both WX1. `RX NIFOG/MutAid` also has `WA SRN 155.475`, a receive-only channel with no tone for the Washington State Relay Network, which carries state EAS traffic to broadcasters. `VLAW-31` on the same frequency stays at 156.7, per NIFOG.

**JSON codeplugs (578, 878, 890).** 578 CPS 1.22, 878 CPS 4.01 (beta) and 890 CPS 1.06 can import and export a codeplug as JSON, which also carries the radio's settings (Optional Settings, keys, APRS, airband zones, Radio IDs, ...). Every build writes `anytone_json/578_1_22/`, `anytone_json/878_4_01/` and `anytone_json/890_1_06/`: each radio's settings from `input/Anytone/settings/` with this build's channels, zones, scan lists, talkgroups and GPS roaming, so one import loads everything and nothing has to be merged by hand. The settings folder holds your callsign, DMR ID and NXDN ID (public on RadioID anyway) and no repeater or contact data.

The settings are shared between the radios: `settings/common/` holds the 49 files that are the same on every radio (DTMF, 2/5-tone, alert tones, SMS, Radio IDs, most APRS tables, ...), and `settings/D578UV/`, `settings/D878UV/` and `settings/D890UV/` hold only what differs: Optional Settings (the two models have different settings, and you set some differently, such as the APRS SSID and icon), keys, airband and FM lists, VFOs, and the 890's NXDN, MDC and AM zone tables.

To change a setting: change it in CPS on one radio, export JSON, then refresh the folder and commit it:

```sh
python -m dzcb.anytone_json settings "<CPS JSON export folder>" input/Anytone/settings
```

That keeps only the settings: the tables the build generates (channels except the VFOs, zones, scan lists, talkgroups, GPS roaming) and contact lists are left out. The other radios' settings stay, and the split into `common/` and model folders is redone: a shared file you change on one radio moves into the model folders until the other radios have it too, so export from each radio after changing a shared setting. Some settings point at a zone or channel by position (start-up zone, A/B zone, APRS channel), so check them after zones are added or reordered. To bring a radio in line with the others, add `--keep-shared`: files already in `common/` keep the shared version, not the export's (the 878 was added that way, replacing its old factory defaults). The 878 and 890 JSON codeplugs include the DMR contact list (`RxContacts.json`); the 578's JSON has no contact table, so import its contact CSV, and import the 890's NXDN contact CSV as before. Contacts in `FRIENDS` (`input/common/recipe.py`) are marked as friends in the JSON contact lists. Refresh the 890 from an export with `--keep-shared` while the CPS JSON import bug lasts (see Pending): an 890 that was loaded from JSON exports its alert tone frequencies as 0, and `--keep-shared` keeps the good shared copies. Settings only one radio has stay in its folder: the 890's alert channel settings and its 5-tone long-tone duration (70, the 890's own value) are in `settings/D890UV/`.

## Layout

```text
.env.example              template for the git-ignored .env (RepeaterBook token and User-Agent)
.github/workflows/        public build (no regions), release upload
input/
  common/                 shared by every radio
    k7abd/                hand-maintained zones (K7ABD CSV)
    prox.csv              RepeaterBook regions (built with a token or website exports)
    routes.csv            highway zones (RT-…), one row per RepeaterBook highway export
    leads.csv             repeaters pinned first in a region or highway zone
    dmr_sites.csv         where each highway DMR site is (call sign/frequency/city to look up, or lat/long)
    repeaterbook/         your RepeaterBook website exports (git-ignored, local only)
      PNW-all.csv         one statewide export, WA/OR/ID (any name works)
      routes/             highway exports
    order.csv             zone order; regions first so GPS Roaming indexes stay stable
    exclude.csv           zones dropped from the PNWDigital/SeattleDMR feeds
    replacements.csv      name replacements (regex)
    scanlists.json        extra scan lists
    recipe.py             shared build settings; adds 2m-Call to highway and region zones, purges RepeaterBook data
  Anytone/generate.py     578 / 878 / 890
  OpenGD77/generate.py    GB3GF + dmrconfig
  generate_all.py         builds every radio; use this, not the per-radio scripts
```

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
| RX NIFOG/MutAid, RX NPS Mt Rainier, RX GMRS/FRS/MURS, RX Business, RX Marine, ACS - GMRS | receive only (TX Prohibit On) |

GMRS/FRS channels are receive only: these radios are not Part 95 certified.

Each region starts with two lead repeaters, the ones most likely to have someone listening, for example in the middle of the night:

- **Pinned** repeaters in `input/common/leads.csv` come first (call sign and frequency per zone, e.g. PSRG in R1, WR7ADX in R12). They're local knowledge: RepeaterBook doesn't record how busy a repeater is. A pin works even if the repeater isn't in that zone's RepeaterBook data (it's taken from another export, or defined by the optional Input Frequency and tone columns), and pins work in the highway zones too, right after 2m-Call.
- The remaining lead slot goes to the best score: wide-area coverage and links to EchoLink/IRLP/AllStar count most, ARES/RACES/SKYWARN a little, minus 1 point per 10 miles from the region center. Only 2 m and 70 cm repeaters (every radio can tune them) and one per call sign and site.

The rest follow nearest first. The score is a hint, not a promise someone is monitoring; for a real emergency with phone service, call 911 first.

`2m-Call 146.520` is the first channel of every highway FM zone (`routes.csv`), so it's the default channel while traveling and is in those zones' scan lists. It's also the last channel of each region zone (R1–R25) and of its scan list: a scan list holds 50 channels, so in a region with more, the scan list is the zone's first 49 channels plus 2m-Call. Zones from the K7ABD inputs don't get it; it's also first in Ham Simplex and in the Mon Seattle and Mon MST scan lists. `input/common/recipe.py` adds it to the highway and region zones at build time from the Ham Simplex file; don't add it to other files by hand. Each build also clears dzcb's cache folder so files from earlier builds can't leak in.

## Building

```bash
pip install tox
tox                              # or: python3 input/generate_all.py with dzcb installed
```

GitHub Actions runs the public build (no regions, no contact lists) on every push and pull request, and attaches its ZIP to each published release. Builds with the RepeaterBook regions are local only (below).

### RepeaterBook region zones

Builds use your saved multi-state RepeaterBook search, exported as Custom CSV into `input/common/repeaterbook/` ([website exports](#without-a-token-website-exports) below). It's already filtered to open, on-air repeaters, and re-downloading it refreshes the regions. The API isn't worth it here: the WA/OR/ID search returns about 1030 listings, more than the app's 1000 per export, and API responses have no highway listings. dzcb can still use the API. It does so whenever `DZCB_REPEATERBOOK_TOKEN` is set, and the token takes precedence over the exports. So keep `.env` out of normal builds, and source it only to build from the API.

App #174 (kd7dgf-codeplug, API terms 2026-12-08) is approved for private use only:

- Builds are started by hand on your own computer. No GitHub Actions, cloud builds, schedules or unattended API calls, so CI never gets the token.
- Each build makes one amateur export each for Washington, Oregon and Idaho (state IDs 53, 41, 16): at most 3 regions per rolling 24 hours, 1000 listings per export and 2000 unique listings per rolling 7 days. No nearby (radius) searches; dzcb uses state exports only. dzcb warns if an export comes back with exactly 1000 listings, since it was probably cut short.
- Raw responses and intermediate files may be cached for up to an hour, then deleted. Finished radio files may be kept for your own radios.
- No publication, sharing or redistribution of RepeaterBook data or of codeplugs built from it. The public build and release ZIPs leave the regions out.

Data courtesy of [RepeaterBook.com](https://www.repeaterbook.com).

Copy `.env.example` to `.env` and fill in the token from <https://www.repeaterbook.com/user/api_apps.php> and the User-Agent RepeaterBook approved; they must match exactly. `.env` is git-ignored; never commit it. Then build: `set -a; . ./.env; set +a; tox`. Without the token the build logs a warning and skips the regions; see [Without a token](#without-a-token-website-exports).

Every build deletes the RepeaterBook API responses (dzcb's `repeaters_*.json` cache) and the intermediate files in `OUTPUT/*/cache/` when it finishes, so only the finished radio files are kept. RepeaterBook's terms limit retention to the build itself. `generate_all.py` purges once at the end, so the second radio's build reuses the first one's responses instead of requesting them again.

#### Without a token: website exports

The regions are built locally from RepeaterBook's own website exports. Those are allowed for a logged-in member's personal, non-commercial use and may not be shared, so this route is local only: never commit the exports, put them in a GitHub secret, or publish a build made from them.

1. On repeaterbook.com, logged in, search every repeater in WA, OR and ID, limited to the 2 m, 1.25 m and 70 cm bands, the FM and DMR modes, open repeaters and on-air status. One statewide export is enough: dzcb cuts the regions out of it with the centers and radii in `input/common/prox.csv` (table below), keeps analog-capable repeaters for them, and uses the DMR listings to place the highway DMR sites. Changing a region needs no new search. Custom CSV has no open/closed column, so if your search can't filter on it, remove private and closed repeaters from the export by hand. Several files also work (e.g. one per state); overlapping rows are merged.
2. Export the result with **Custom CSV** (offered to subscribers). Include at least Callsign, Frequency, Input Frequency, PL Tone, TSQ Tone, City, Landmark, State, Latitude and Longitude, and FM (analog). Add Use and Operational Status if they're offered; otherwise closed and off-air repeaters can't be filtered out (the build warns), so list any you find in `exclude.csv`. CHIRP, TravelPlus, KML/GPX and the Anytone export don't work: they lack coordinates or tones.
3. For the highway zones, export each RepeaterBook named-highway listing (these list only wide-coverage repeaters, already in direction of travel) the same way, into `input/common/repeaterbook/routes/` with the file names in `input/common/routes.csv` (e.g. `Route-wa-I-5-n2s.csv`). RepeaterBook exports a highway one state at a time: to extend a zone into another state, add a row with the same Zone Name and that state's file (e.g. `RT-I5-N2S,routes/Route-or-I-5-n2s.csv,…`); rows are joined in order, without duplicates. A missing file is skipped. Highway zones only come from exports; the API has no route search.
   To order the DMR sites among the FM repeaters, the build looks up each site listed in `input/common/dmr_sites.csv` by call sign, frequency and city; sites it can't place keep their list order and are named in a build warning. A site can instead get Lat/Long in `dmr_sites.csv`, but only from a public source, never copied from RepeaterBook.
4. Save the statewide export in `input/common/repeaterbook/` (e.g. `PNW-all.csv`) and build as usual (`tox`) with no token set. That folder is git-ignored apart from its README, and the public CI build fails if an export is ever committed there.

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

These come from `input/common/prox.csv`; edit a region there. The regions don't overlap: each repeater goes to the nearest region center within that region's radius, and remote areas fall outside every region (the highway zones cover the main roads). Each region holds at most 49 repeaters plus 2m-Call, so its scan list fits the 578 and 878's 50 channels; Seattle, Portland and Eugene are split for that. Washington comes first, then Portland, then the rest of Oregon and Idaho, because the 578 and 890 hold 16 GPS roaming points (the 878 holds 32) and keep the first ones. Rows outside WA, OR and ID are dropped. A token, when set, takes precedence over the exports. The build's intermediate files are purged as usual; the exports themselves are inputs and stay until you delete them, so re-export when they get stale.

Region data courtesy of RepeaterBook.com.

## Loading a radio

Do these in each radio's CPS (578: CPS 1.22, 878: CPS 4.00, or 4.01 beta for JSON, 890: CPS 1.06). The generated files are in `OUTPUT/Anytone/anytone/<format>/` (CSV) and `OUTPUT/Anytone/anytone_json/<format>/` (JSON), one folder per radio.

**Every time you load a new build**

- [ ] Plug in the radio and read it in CPS before importing anything, then save the codeplug (`.LST`) so you can go back. Never import into a CPS that hasn't read this radio: after a firmware upgrade or on a new CPS install, CPS needs the radio's own data, and building on its blank defaults may be why the first 890 JSON test (2026-12-17, new VM, no radio read) lost GPS roaming and alert tone settings.
- [ ] Check the Radio ID list has your DMR ID as entry 1. Generated channels leave Radio ID blank, and CPS fills it with that first entry.
- [ ] Tool > Import all the generated CSVs together. 578: Channel, ContactTalkGroups, Zone, ScanList, GPSRoaming, DigitalContactList. 878: Channel, TalkGroups, Zone, ScanList, GPSRoaming, DigitalContactList. 890: Channel, DMRTalkGroups, DMRZone, ScanList, GPSRoaming, DMRDigitalContactList, NXDigitalContactList, FM, AMAir, AMZone. Or import the JSON codeplug instead: 578 `anytone_json/578_1_22/` then DigitalContactList.CSV; 878 `anytone_json/878_4_01/` (CPS 4.01 beta; contacts included); 890 `anytone_json/890_1_06/` (DMR and NXDN contacts, AM and FM included), then FM.CSV on its own for the station names, which the JSON doesn't carry. On the 890, every JSON import also needs GPSRoaming.CSV imported afterwards, and the alert tones fixed (see Pending): open Alert Tone and check the tone frequencies aren't 0, and if they are, import AlertTone.CSV from a CPS export taken before the JSON import (such as the `1.06 Initial` export).
- [ ] Spot-check before writing: R1 Seattle starts with PSRG (WW7PSR 146.960), R12 Wenatchee with WR7ADX; PNWDigital zones start on Local 1 (Seattle/Central, North and West on Seattle 1, Sea W Tiger2 V on Metro 2), ACS - Data on D02-APRS; each highway FM zone starts with 2m-Call; NOAA Wx, GMRS and the RX zones are TX Prohibit; GPS Roaming has one point per region in order: R1 to R16 on the 578 and 890, all 25 on the 878.
- [ ] Write to the radio, then save the new codeplug (`.LST`) and an export of its CSVs in OneDrive, named with the CPS version and date.

**Once per radio** (Optional Settings and other screens dzcb doesn't generate; an import doesn't change them)

- [ ] Talker Alias **off** (PNWDigital c-Bridge). Repeater channels already have Send Talker Alias off where the radio has that column.
- [ ] Group Call Hang Time **1000 ms** (PNWDigital).
- [ ] GPS **on**. Leave GPS (zone) roaming **off** for normal use: while it's on the radio disables the sub-channel (B side). Assign it to a programmable function key instead, so you can turn it on when you want the radio to switch to the R1–R8 region you're in. Menu names differ by model and firmware.

Already handled by the generated files, nothing to set: each zone's main (A) and sub (B) channel are the same channel (`ZONE_DEFAULTS` in `input/common/recipe.py`), TX Permit *Same Color Code* on DMR repeater channels, Tx color code (578 TXCC) equal to Rx color code, TX Prohibit on receive-only and GMRS/FRS channels.

## Pending

- Seattle DMR+ talkgroups and timeslots are placeholders until each trustee confirms: the PNW-network machines (K7LFP, KF7BJI, K7SLB) carry Metro 2 and PNW Rgnl 2 on TS2, the BrandMeister (N7QT, KC7Z) and other machines (K7TGU, WA7VC) carry Local 9 TS2. K7TGU 442.5875 is only in RepeaterBook. KC7Z 442.650 was dropped because RadioID doesn't list it (KC7Z lists 146.620 DMR instead).
- W7WWI East Tiger 442.025 is left out. It collides with PNWDigital Seattle/Cap Hill 442.025 and is probably a stale RepeaterBook entry.
- WW7MST: NW Hospital 444.825 and Tacoma General 443.675 are down. T44MST 224.68 isn't on MST's current page. Hospital simplex and ICS-205 channels come from the members site.
- 890 JSON AM zones: an export after a JSON import lists more members per zone than the zone holds (old members past each zone's count). The counts and the exported AMZone.CSV are right, so the radio ignores them.
- CPS import: confirmed on the 578 (CPS 1.22, 2026-12-13) and the 890 (CPS 1.06, 2026-12-16, including GPS roaming). The 878 CSV import (CPS 4.00) is untested. dzcb rebuilds the 578, 878 and 890 JSON exports byte for byte from their CSV codeplugs.
- 890 JSON import (CPS 1.06c): a CPS bug, not a build problem. It happened again on 2026-12-20 with the radio read first on a fresh CPS install, so reading the radio first doesn't prevent it. Channels, zones, scan lists, talkgroups, contacts and the settings all came back as built, except two tables: GPS roaming lost every radius and the latitude hundredths (0), and the alert tones lost their frequencies (`ToneTip_*` Freq 0; durations kept). The JSON files dzcb writes have the right values. CSV import doesn't have the bug, so import GPSRoaming.CSV and AlertTone.CSV after the JSON (checklist above).
- APRS channels: APRS RX on and excluded from roaming on all three radios; on the 890 also Busy Lock "Channel Free" and Ana APRS Mute (`APRS_OVERRIDES` in `input/common/recipe.py`, copied from your 890 edits of 2026-12-20). The 578 and 878 use Off/Repeater/Busy for analog busy lock rather than "Channel Free", so their busy lock is left Off until one is tested.
- 878 JSON needs CPS 4.01 (beta); 4.00 has no JSON. The 878 JSON codeplug hasn't been imported yet.
- OpenGD77 CSV columns follow upstream dzcb and haven't been checked against a current OpenGD77 CPS export.

## Editing

- Keep channel names to 16 characters or fewer; zone names must be unique across files. One zone per file, unless a single file holds every channel of the zones it uses.
- Save CSVs as UTF-8 without a BOM.
- File formats: [dzcb README](https://github.com/mycodeplug/dzcb#dzcb).
