# Copilot instructions

Read [CLAUDE.md](../CLAUDE.md) and [.claude/rules/](../.claude/rules/) for this repo's layout, commands and rules. The short version:

- Edit channel data only in `input/common/`; feed zones are shaped by `exclude.csv`, `order.csv` and `replacements.csv`.
- GMRS/FRS and all non-amateur channels are receive only (`TX Prohibit` `On`).
- Never commit `.env`, tokens, `OUTPUT/` or RepeaterBook-derived data. `.env.example` holds placeholders only.
- Check CPS formats against real CPS exports, not memory.
