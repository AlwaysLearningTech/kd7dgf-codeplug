# RepeaterBook website exports (git-ignored)

Put your RepeaterBook **Custom CSV** statewide export here (e.g. `PNW-all.csv`), and highway exports in `routes/` (names as in `../routes.csv`), to build the R1-R8 region zones without an API token. Everything in this folder except this README is git-ignored, and CI refuses to build if an export is ever committed.

RepeaterBook allows exports for a logged-in member's personal, non-commercial use only, and the data may not be redistributed. Don't commit, share or publish these files or a build made from them.

See the main README, "Without a token: website exports", for the searches and the columns to include. An API token, when set, takes precedence over these files.
