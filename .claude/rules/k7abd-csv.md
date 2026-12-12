---
paths:
  - "input/common/k7abd/**"
---

# K7ABD CSV files

- UTF-8 without BOM, LF line endings, header row exactly as in the existing files.
- Channel names must be 16 characters or fewer and unique within a zone. ACS channels use `<ACS code> <short site>` (e.g. `U42MSV MST VAMC`).
- dzcb does not merge zones with the same name from different files; it renames them (`Zone 0`, `Zone 1`). Keep every channel of a zone in one file.
- `Analog__*`: `TX Prohibit` is `On` or `Off`. Tones are a CTCSS value, `D###` for DCS, or `Off`.
- `Digital-Others__*`: `Talk Group` must match a name in a `Talkgroups__*.csv` (ours or a feed's). `Comment` is free text and ignored by dzcb.
- Don't add `2m-Call 146.520` to any file but `Analog__Ham_Simplex_Channels.csv`; the build inserts it into every analog zone that has a transmit-enabled channel.
- Frequencies are MHz; TX Freq is the absolute transmit frequency, not an offset.
