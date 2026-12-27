# G1000 Knobs

For the Garmin G1000 in the Cessna 172.

## Pages

- Home: one row of keys, one for each page below, plus the PFD/MFD key
- Flight Plan
- Nav / Comms
- Range / CRS
- Autopilot

## Design decisions

- A PFD/MFD key (R2C1 on Home, Flight Plan and Range / CRS) sets which G1000 screen
  the bezel controls operate. All three share one setting; the default is PFD.
- Radios, transponder, Baro and Autopilot use simulator-wide commands, so the
  PFD/MFD key doesn't affect them.
- FMS outer and inner have a dial each; pushing either toggles the cursor.
- Turning Range right increases the range.

## Status

Not yet tested in Stream Deck or the simulator. The PFD/MFD key,
VNAV, FD, BC and CRS push need checking.
