# kd7dgf-codeplug

Western Washington DMR/analog codeplugs for the Anytone AT-D578UV II Plus, AT-D878UVII Plus and AT-D890UV, plus OpenGD77. Built with a fork of [dzcb](https://github.com/AlwaysLearningTech/dzcb) (branch `kd7dgf/0.3.11`).

## Radios and outputs

| Radio | CPS | Output |
| --- | --- | --- |
| AT-D578UV II Plus | 1.21 | `OUTPUT/Anytone/anytone/578_1_21/` (includes 1.25 m) |
| AT-D878UVII Plus | 4.00 | `OUTPUT/Anytone/anytone/878_4_00/` (2 m / 70 cm only) |
| AT-D890UV | 1.05 | `OUTPUT/Anytone/anytone/890_1_05/` (2 m / 70 cm only) |
| OpenGD77 | — | `OUTPUT/OpenGD77/gb3gf/` and `OUTPUT/OpenGD77/dmrconfig/` |

Each Anytone folder has Channel, Zone (890: DMRZone), ScanList and TalkGroups (578: ContactTalkGroups, 890: DMRTalkGroups) CSVs. Talkgroups get State/Country/Remarks from Brandmeister when the Brandmeister talkgroup with that ID has a matching name. When region zones are built (see below), `GPSRoaming.CSV` is written too.

## Layout

```text
input/
  common/                 shared by every radio
    k7abd/                hand-maintained zones (K7ABD CSV)
    prox.csv              RepeaterBook regions (local builds only)
    order.csv             zone order; regions first so GPS Roaming indexes stay stable
    exclude.csv           zones dropped from the PNWDigital/SeattleDMR feeds
    replacements.csv      name replacements (regex)
    scanlists.json        extra scan lists
    recipe.py             build settings shared by both generators
  Anytone/generate.py     578 / 878 / 890
  OpenGD77/generate.py    GB3GF + dmrconfig
  generate_all.py
```

## Zones

| Zones | Source |
| --- | --- |
| R1 Seattle … R8 Spokane/NE | RepeaterBook, analog-capable, 8 non-overlapping regions (local builds only) |
| ACS Rptrs, ACS Simplex, ACS Regional, ACS Data | `Analog__W7ACS.csv`, from the ACS ICS-217A (2025-09-17) |
| WW7MST | `Analog__WW7MST.csv` |
| Seattle/*, Sea *, Bellevu/Cougar*, statewide sites | PNWDigital and SeattleDMR feeds |
| Seattle DMR+ | `Digital-Others__Seattle-DMR-Extra.csv`, RepeaterBook DMR repeaters not in either feed |
| I-5 North, I-5 South, I-90 East, US-2/97, I-82/395 | `Digital-Others__Corridors.csv`, PNWDigital sites in direction of travel |
| Ham Simplex, NOAA Wx, Beachnet | `k7abd/` |
| RX NIFOG/MA/NPS, RX Biz/Mar/GMRS, ACS GMRS | receive only (TX Prohibit On) |

GMRS/FRS channels are receive only: these radios are not Part 95 certified.

`2m-Call 146.520` is the second channel of every analog zone that can transmit (regions included), so it is in those zones' scan lists. Zones where every channel is TX Prohibit (NOAA Wx, ACS GMRS and the RX zones) don't get it. `input/common/recipe.py` adds it at build time from the Ham Simplex file; don't add it to other files by hand. Each build also clears dzcb's cache folder so files from earlier builds can't leak in.

## Building

```bash
pip install tox
tox                              # or: python3 input/generate_all.py with dzcb installed
```

### RepeaterBook region zones

RepeaterBook's export API needs an approved token (since 2026-03-31). Their terms don't allow redistributing the data, so the public build and release ZIPs leave the regions out. There are two ways to get a build with them.

First, request API access at <https://www.repeaterbook.com/api/token_request.php>, create a personal token under <https://www.repeaterbook.com/user/api_apps.php>, and put it in a `.env` file. It is git-ignored; never commit it.

```sh
DZCB_REPEATERBOOK_TOKEN="rbuapp_..."
DZCB_REPEATERBOOK_UA="kd7dgf-codeplug/1.0 (+https://github.com/AlwaysLearningTech/kd7dgf-codeplug; <your email>)"
```

**On GitHub, encrypted (no local setup beyond `gh` and `age`).** The `build-full` job builds everything with the regions, keeps its log out of the public console, encrypts the result to the owner's [age](https://age-encryption.org) key, and keeps the artifact for 1 day. It runs on every push to main, or on demand with `gh workflow run codeplugs.yml`. Its token is stored in the `repeaterbook` environment, which only main can use; the `AGE_RECIPIENT` variable there holds the public key.

```sh
gh secret set -f .env --env repeaterbook -R AlwaysLearningTech/kd7dgf-codeplug   # once, and after a token change
tools/get-full-codeplug.sh       # downloads and decrypts the latest build into OUTPUT/full
```

The private key is `~/.config/age/key.txt` (`AGE_KEY` overrides it). Without the token secret the job skips with a notice.

**Locally:** `set -a; . ./.env; set +a; tox`. Without the token the build logs a warning and skips the regions.

Every build deletes the RepeaterBook API responses (dzcb's `repeaters_*.json` cache) and the intermediate files in `OUTPUT/*/cache/` when it finishes, so only the finished radio files are kept. RepeaterBook's terms limit retention to the build itself. `generate_all.py` purges once at the end, so the second radio's build reuses the first one's responses instead of requesting them again. The GitHub full build runs one at a time.

Region data courtesy of RepeaterBook.com.

## CPS settings that aren't in the CSVs

Set these once in each radio's CPS. They live in Optional Settings, which dzcb doesn't generate.

- PNWDigital c-Bridge: Talker Alias **off**; Group Call Hang Time **1000 ms**. Repeater channels already use TX Permit *Same Color Code*.
- GPS Roaming: after importing `GPSRoaming.CSV`, check that each point's zone and coordinates look right. The minute-field encoding is not yet confirmed against a CPS export.

## Pending

- Seattle DMR+ talkgroups and timeslots are placeholders (Local 9 TS2) until each trustee confirms: K7LFP, KF7BJI, K7SLB, N7QT, K7TGU, WA7VC, KC7Z.
- W7WWI East Tiger 442.025 is left out. It collides with PNWDigital Seattle/Cap Hill 442.025 and is probably a stale RepeaterBook entry.
- WW7MST: NW Hospital 444.825 and Tacoma General 443.675 are down. T44MST 224.68 isn't on MST's current page. Hospital simplex and ICS-205 channels come from the members site.
- The RepeaterBook analog field name (`Analog Capable` vs `FM Analog`) has to be confirmed on the first authenticated pull. dzcb accepts either.

## Editing

- Keep channel names to 16 characters or fewer; zone names must be unique across files. One zone per file, unless a single file holds every channel of the zones it uses.
- Save CSVs as UTF-8 without a BOM.
- File formats: [dzcb README](https://github.com/mycodeplug/dzcb#dzcb).
