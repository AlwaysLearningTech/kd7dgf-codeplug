---
paths:
  - "input/**"
---

# Transmit permissions

- The 578, 878 and 890 are not Part 95 certified. Every GMRS/FRS channel (462/467 MHz), including ACS GMRS, must have `TX Prohibit` `On`.
- Business, marine, NIFOG, public safety mutual aid and NPS channels are receive only (`TX Prohibit` `On`). They live in the `RX …` zones.
- Amateur channels must be inside the band plan: 144–148, 222–225 (578 only), 420–450 MHz. No 6 m channels; none of the radios support 50 MHz.
- The build stops if a channel can transmit outside 144–148, 222–225 or 420–450 MHz (`check_transmit` in `input/common/recipe.py`). Never widen those bands to make a build pass.
