# kd7dgf-codeplug

Codeplug inputs for Anytone 578 (CPS 1.22), 878 (CPS 4.01b), 890 (CPS 1.06c), BTECH UV-Pro, Baofeng/Radioddity (CHIRP) and OpenGD77, built by dzcb from the fork at `../dzcb` (branch `kd7dgf/0.4.1`, tag pinned in `tox.ini`).

## Commands

- Build: `OUTPUT=/tmp/codeplugs python3 input/generate_all.py` with dzcb installed (`pip install -e ../dzcb`), or `tox`.
- Region zones need the RepeaterBook website export in the git-ignored `input/common/repeaterbook/`. Without it the build skips regions with a warning. That is the expected behavior of the public CI build, not a failure.
- Check a build: `grep -E "WARNING|ERROR" OUTPUT/*/dzcb.*.log`. The "for your own use only" RepeaterBook warning is always there.
- Check what CPS did with an import: `python -m dzcb.anytone_json check OUTPUT/Anytone/anytone_json/<model> "<CPS JSON export made after the import>"`. Compare with the build that was imported, before rebuilding.

## Layout

- `input/common/` is the only place to edit channel data; every `input/*/generate.py` reads it. `input/UV-Pro/groups.csv` only picks zones and channels for the UV-Pro's six groups of 30; never put channel data there. `input/Baofeng/*.csv` do the same for the CHIRP radios. The GMRS radios (UV-5G Plus, UV-5G, UV-9G) may transmit on GMRS and nothing else; `gmrs_may_transmit` in `recipe.py` decides that, so the shared GMRS rows stay TX Prohibit On for the ham radios.
- `input/common/recipe.py` holds the shared `CodeplugRecipe` settings. At build time it clears `OUTPUT/*/cache`, inserts `2m-Call 146.520` (defined in `Analog__Ham_Simplex_Channels.csv`) as the first channel of each highway FM zone in `routes.csv` and the last channel of each region zone in `prox.csv` (no other zones, never zones from the K7ABD inputs), and purges RepeaterBook data when the build ends. Never add that channel to other CSVs.
- `.github/workflows/codeplugs.yml`: `build` (public, no RepeaterBook data, no contact lists), `upload` (release ZIP of the public build).
- `k7abd/Analog__*.csv`, `Digital-Others__*.csv` and `Talkgroups__*.csv` are hand-maintained. PNWDigital and SeattleDMR zones come from the network feeds, so change those with `exclude.csv` / `order.csv` / `replacements.csv`, never by copying feed rows in.
- `leads.csv` pins repeaters first in region (`R1`…) and highway (`RT-…`) zones; it holds only call signs, frequencies and notes, never RepeaterBook rows. `routes.csv` maps highway zones to exports in `repeaterbook/routes/`; several rows per zone join state exports.
- `order.csv` puts the ACS zones first, then the region zones (`R1`–`R25`). dzcb numbers GPS Roaming points from the final zone order, so reordering is safe; settings that point at a zone by position (578 priority zones, APRS channel) need checking after a reorder.

## Rules

- An out-of-service channel never stops the build. If the radio tunes it but may not transmit there, it stays with transmit off (`limit_transmit`, `gmrs_may_transmit`); if the radio can't tune it, that radio's files leave it out. Log a warning for what a source got wrong.
- The ACAB lists in OneDrive are reference for who uses which frequency, mostly not legal to transmit on. Never add them with transmit on.
- Open a pull request to upstream dzcb (`mycodeplug/dzcb`) only for a completed feature: working, tested (on the radio or in its CPS where the output is for one), documented, and with nothing left to confirm. Until then it stays on the fork.
- Verify against the real CPS exports in `~/Library/CloudStorage/OneDrive-Personal/Documents/Radio/Codeplugs/<radio>/` before changing anything format-related; don't guess CPS column names or values.
- Never commit `.env*` files, tokens, `OUTPUT/`, or anything containing RepeaterBook data. RepeaterBook terms forbid redistribution, and the repo and its releases are public.
- Builds must purge the intermediate files with RepeaterBook data when they finish (`purge_repeaterbook_data` in `input/common/recipe.py`); don't add caching or copies that outlive the build.
- Digital contact lists (RadioID + FCC names and cities) are built locally only (`KD7DGF_DIGITAL_CONTACTS`). Never let the public build, its release ZIP, a commit or a test fixture contain real contact rows.
- Radio settings for the JSON codeplugs live in `input/Anytone/settings/`: `common/` for files identical on every radio, plus a folder per model type (`D578UV`, `D878UV`, `D890UV`) for only what differs; don't keep full copies per model. Refresh only with `python -m dzcb.anytone_json settings <CPS JSON export> input/Anytone/settings`, which drops the generated tables and contact lists, keeps the other models and redoes the split. Only from an export of a radio read: a CPS export never read from a radio has band plan 0 and every option zero, and importing it changes the radio's band plan (dzcb refuses one). A freshly initialized radio is no good either: it holds factory settings, including someone else's APRS call sign (BG6LKK), so diff the settings before committing a refresh. The build must never change the band plan.
- Radios are read with GPS and APRS off, so nothing transmits on the programming cable. GPS or APRS off in an export is not a preference: keep `Gps` on in `ANYTONE_OPTIONS` and keep the APRS settings in the repo.
- Never write, ship or import `OptionalSetting.CSV`.
- Never copy a whole CPS export into the repo: its channels hold RepeaterBook data and its contact lists hold RadioID names.
- RepeaterBook website exports (Custom CSV, and CHIRP for GMRS, in the git-ignored `input/common/repeaterbook/`) are local only: never commit them, force-add them, put them in a GitHub secret or CI, and keep sample rows in tests made up.
- The build makes no RepeaterBook API requests, and dzcb has them turned off. Don't turn them on, scrape the site, or publish, share or upload RepeaterBook data or codeplugs built from it (encrypted or not). Credit "Data courtesy of RepeaterBook.com".
- Don't invent talkgroups, timeslots or color codes for a repeater. Use the feed, RepeaterBook, or the trustee, and mark anything unconfirmed in the row's `Comment` column and the README's Pending list.
- When a feed changes (new PNWDigital ZIP), check `order.csv` and `exclude.csv` patterns still match zone names: they are anchored, case-insensitive regexes (`re.match`).
- README.md holds only the steps (build, load, change settings, where to edit) and Pending; explanations go in `docs/reference.md`. Keep both in step with zone and layout changes.
