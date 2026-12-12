---
paths:
  - "input/**"
---

# Transmit permissions

- The 578, 878 and 890 are not Part 95 certified. Every GMRS/FRS channel (462/467 MHz), including ACS GMRS, must have `TX Prohibit` `On`.
- Business, marine, NIFOG, public safety mutual aid and NPS channels are receive only (`TX Prohibit` `On`). They live in the `RX Biz/Mar/GMRS` and `RX NIFOG/MA/NPS` zones.
- Amateur channels must be inside the band plan: 144–148, 222–225 (578 only), 420–450 MHz. No 6 m channels; none of the radios support 50 MHz.
- After a change, build and check that no GMRS/FRS row in any `Channel.CSV` has `PTT Prohibit` other than `On`.
