# GNS530 and GNS430

For the Garmin GNS530 and GNS430 in the Cessna 172 with round dials, which has both. The pilot works on one
at a time, so they share these pages and a key chooses the unit.

The Cessna 172 "IFD" versions have Avidyne units instead (IFD 540 and 550), so these pages aren't for them.

## Pages

- Home
  - Keys: NAV/COM (opens the other page), Direct-To, FPL, PROC / 530/430, CLR, ENT
  - Dials: FMS outer, FMS inner, range, course
- Nav / Comms
  - Keys: Home, MSG, VNAV, 530/430 / transponder
  - Dials: COM1, NAV1, COM2, NAV2, the order of the panel from top to bottom (the G1000 page differs)

## Design decisions

- The 530/430 key works like the G1000's PFD/MFD key. Both pages share one setting; the default is the 530.
- The FMS dials are the unit's right-hand knobs, so they are labelled RIGHT OUTER and RIGHT INNER.
  Pushing either toggles the cursor. Pushing Range is MENU. On Course, push is CDI and tap is OBS.
- Turning Range right increases the range, as on the G1000 pages.
- Course sets the NAV1 indicator for the 530 and NAV2 for the 430.
- The radio dials are the shared ones and show both units' radios, so the 530/430 key doesn't affect them.
- Only the GNS530 has a VNAV button, so that key greys out while the 430 is selected.
- There is no autopilot page yet: this Cessna's autopilot isn't the G1000's, so it needs its own.

## Where the commands come from

The button and knob names are in MobiFlight's published event list (https://pastebin.com/fMdB7at2), except CDI,
which is in the profiles installed on JJ's laptop. Add-on versions of these units may use other commands.

## Status

Not yet tested in Stream Deck or the simulator. Assumed, so check:

- The 530 is COM1/NAV1 and the 430 is COM2/NAV2.
- `RNG_Dezoom` increases the range.
