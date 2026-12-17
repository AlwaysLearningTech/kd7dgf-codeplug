# kd7dgf-codeplug

Codeplug inputs for Anytone 578 (CPS 1.22, firmware 2.09), 878 (CPS 4.00), 890 (CPS 1.05) and OpenGD77, built by dzcb from the fork at `../dzcb` (branch `kd7dgf/0.3.11`, tag pinned in `tox.ini`).

## Commands

- Build: `OUTPUT=/tmp/codeplugs python3 input/generate_all.py` with dzcb installed (`pip install -e ../dzcb`), or `tox`.
- Region zones need `DZCB_REPEATERBOOK_TOKEN` and `DZCB_REPEATERBOOK_UA` (from the git-ignored `.env`; `.env.example` is the template). Without them the build skips regions with a warning. That is the expected behavior of the public CI build, not a failure.
- Full build on GitHub: `gh workflow run codeplugs.yml`, then `tools/get-full-codeplug.sh` (needs the owner's age key).
- Check a build: `grep -E "WARNING|ERROR" OUTPUT/*/dzcb.*.log`.

## Layout

- `input/common/` is the only place to edit channel data; both `input/*/generate.py` read it.
- `input/common/recipe.py` holds the shared `CodeplugRecipe` settings. At build time it clears `OUTPUT/*/cache`, inserts `2m-Call 146.520` (defined in `Analog__Ham_Simplex_Channels.csv`) as the first channel of each highway FM zone in `routes.csv` and the last channel of each region zone in `prox.csv` (no other zones, never zones from the K7ABD inputs), and purges RepeaterBook data when the build ends. Never add that channel to other CSVs.
- `.github/workflows/codeplugs.yml`: `build` (public, no token), `build-full` (token from the main-only `repeaterbook` environment, output encrypted to `vars.AGE_RECIPIENT`), `upload` (release ZIP of the public build).
- `k7abd/Analog__*.csv`, `Digital-Others__*.csv` and `Talkgroups__*.csv` are hand-maintained. PNWDigital and SeattleDMR zones come from the network feeds, so change those with `exclude.csv` / `order.csv` / `replacements.csv`, never by copying feed rows in.
- `leads.csv` pins repeaters first in region (`R1`…) and highway (`RT-…`) zones; it holds only call signs, frequencies and notes, never RepeaterBook rows. `routes.csv` maps highway zones to exports in `repeaterbook/routes/`; several rows per zone join state exports.
- `order.csv` pins `R1`–`R8` first. GPS Roaming points refer to zones by index, so never insert zones above them.

## Rules

- Verify against the real CPS exports in `~/Library/CloudStorage/OneDrive-Personal/Documents/Radio/Codeplugs/<radio>/` before changing anything format-related; don't guess CPS column names or values.
- Never commit `.env`, tokens, `OUTPUT/`, or anything containing RepeaterBook data. `.env.example` holds placeholders only. RepeaterBook terms forbid redistribution, and the repo and its releases are public.
- Builds must purge RepeaterBook data when they finish (`purge_repeaterbook_data` in `input/common/recipe.py`); don't add caching or copies that outlive the build. Run all radios through `generate_all.py` so the RepeaterBook responses are fetched once per build.
- Digital contact lists (RadioID + FCC names and cities) are built locally and in the encrypted `build-full` job only (`KD7DGF_DIGITAL_CONTACTS`). Never let the public build, its release ZIP, a commit or a test fixture contain real contact rows.
- Radio settings for the JSON codeplugs live in `input/Anytone/settings/`: `common/` for files identical on every radio, plus a folder per model type (`D578UV`, `D878UV`, `D890UV`) for only what differs; don't keep full copies per model. Refresh only with `python -m dzcb.anytone_json settings <CPS JSON export> input/Anytone/settings`, which drops the generated tables and contact lists, keeps the other models and redoes the split. Never copy a whole CPS export into the repo: its channels hold RepeaterBook data and its contact lists hold RadioID names.
- RepeaterBook website exports (Custom CSV in the git-ignored `input/common/repeaterbook/`) are a local-only alternative to the token: never commit them, force-add them, put them in a GitHub secret or CI, and keep sample rows in tests made up.
- The `build-full` workflow job is the only place CI may use the token. Its log and output contain RepeaterBook data: never print them to the console, upload them unencrypted, cache them, or run that job on pull requests.
- Don't invent talkgroups, timeslots or color codes for a repeater. Use the feed, RepeaterBook, or the trustee, and mark anything unconfirmed in the row's `Comment` column and the README's Pending list.
- When a feed changes (new PNWDigital ZIP), check `order.csv` and `exclude.csv` patterns still match zone names: they are anchored, case-insensitive regexes (`re.match`).
- Keep README.md in step with zone and layout changes.
