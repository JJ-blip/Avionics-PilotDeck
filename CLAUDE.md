# G1000 Knobs: Stream Deck + profile

A Stream Deck + profile for the Garmin G1000 in the Cessna 172 (flight simulator).
It is an input aid, not a display: the pilot can already see the G1000 and
instruments. It covers only part of the G1000, mainly the knobs.

Based on GenericProfileByTorontoWill, which uses Fragtality's PilotsDeck plugin.

## Pages

- Home: one row of keys, one for each page below, plus the PFD/MFD key
- Flight Plan
- Nav / Comms
- Range / CRS
- Autopilot

The top-left key (R1C1) on every page except Home returns to Home.

## Design decisions

- Use pages with "Go to Page" keys, not Stream Deck folders.
- A PFD/MFD key (R2C1 on Home, Flight Plan and Range / CRS) sets which G1000 screen
  the bezel controls operate. All three share one setting; the default is PFD.
- Radios, transponder, Baro and Autopilot use simulator-wide commands, so the
  PFD/MFD key doesn't affect them.
- FMS outer and inner have a dial each; pushing either toggles the cursor.
- Turning Range right increases the range.
- Use only fonts and images that are already installed.

## Status

Not yet tested in Stream Deck or the simulator. The PFD/MFD key,
VNAV, FD, BC and CRS push need checking.

## Git

- After the first commit, John makes all commits. Claude must not commit or push.

## Project layout

- `source/` - the original GenericProfileByTorontoWill download and its unpacked copy. Read-only; never edit.
- `scripts/build_g1000_knobs.py` - builds the profile. Layout changes go in `PAGES`. Needs Python with Pillow.
- `dist/` - the built `G1000 Knobs.streamDeckProfile` to import. Generated; never edit by hand.

Rebuild from the project folder: `python scripts/build_g1000_knobs.py`
