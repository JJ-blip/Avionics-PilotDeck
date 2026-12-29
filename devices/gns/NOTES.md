# GNS530 and GNS430

For the Garmin GNS530 and GNS430 in the Cessna 172 with round dials, which has both. The pilot works on one
at a time, so they share these pages and a key chooses the unit.

## Pages

- Home
  - Keys: NAV/COM (opens the other page), Direct-To, FPL, PROC / 530/430, CLR, ENT, Exit
  - Dials: FMS outer, FMS inner, range, course
- Nav / Comms
  - Keys: Home, MSG, VNAV, 530/430 / transponder
  - Dials: NAV1, NAV2, COM1, COM2

## Design decisions

- The 530/430 key works like the G1000's PFD/MFD key. Both pages share one setting; the default is the 530.
- Pushing either FMS dial toggles the cursor. Pushing Range is MENU. On Course, push is CDI and tap is OBS.
- Turning Range right increases the range, as on the G1000 pages.
- Course sets the NAV1 indicator for the 530 and NAV2 for the 430.
- The radio dials are the shared ones and show both units' radios, so the 530/430 key doesn't affect them.
- Only the GNS530 has a VNAV button, so that key greys out while the 430 is selected.
- There is no autopilot page: this Cessna's autopilot isn't the G1000's, and a page would take the profile past 10.

## Where the commands come from

The button and knob names are in MobiFlight's published event list (https://pastebin.com/fMdB7at2), except CDI,
which is in the profiles installed on JJ's laptop. Add-on versions of these units may use other commands.

## Status

Not yet tested in Stream Deck or the simulator. Assumed, so check:

- The 530 is COM1/NAV1 and the 430 is COM2/NAV2.
- `RNG_Dezoom` increases the range.
