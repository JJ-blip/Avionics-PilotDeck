# G1000

For the Garmin G1000 in the Cessna 172.

## Pages

- Home: one row of keys, one for each page below, plus the PFD/MFD key and Exit (R2C4), which returns to the Cessna menu
- Flight Plan
- Nav / Comms
- Range / CRS
- Autopilot

## Design decisions

- A PFD/MFD key (R2C1 on Home, Flight Plan and Range / CRS) sets which G1000 screen
  the bezel controls operate. All three share one setting; the default is PFD.
- Radios, transponder and Autopilot use simulator-wide commands, so the
  PFD/MFD key doesn't affect them.
- FMS outer and inner have a dial each; pushing either toggles the cursor.
- Turning Range right increases the range.
- Turning Pan right pans right or up; tapping the dial's screen switches between the two.
- Pushing Baro toggles STD BARO by pressing PFD softkeys 4 and 10 (PFD Opt, STD Baro), so the
  PFD must be showing its main softkey menu. The G1000 offers no direct toggle.
- Turning Baro uses the G1000's own knob commands, so it cancels STD BARO and steps in the PFD's units.
- The Baro dial shows STD BARO after a push turns it on, while the setting is 29.92 inHg. The G1000 doesn't
  publish STD, so turning it on with the PFD's softkeys doesn't show on the dial.
- PAN is green while panning is on for the selected screen. The G1000 doesn't publish this, so the
  Pan and Range dials count their pushes and can get out of step: changing MFD page or hiding the PFD inset map
  turns panning off unseen. Holding Pan for about a second flips the colour only.
- PilotsDeck forgets an `X:` variable about a minute after no page uses it, so every page refers to them,
  including the Cessna menu.

## Status

Not yet tested in Stream Deck or the simulator. The menu and Exit keys, the PFD/MFD key,
VNAV, FD, BC and CRS push need checking.
