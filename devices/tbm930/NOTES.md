# TBM 930

For the TBM 930 that comes with the simulator, which has a Garmin G3000. The G3000 is worked through two
touchscreen controllers (GTCs), so the pages cover their knobs and buttons. The screens themselves are left to the mouse.

## Pages

- Home
  - Keys: AP, RADIO (open the other pages) / GTC 1/2, PFD, MFD, NAV/COM; two are free
  - Dials: GTC upper knob outer, GTC upper knob inner, GTC lower knob, baro
- Autopilot: the shared page, plus YD
- Radios: the shared page

## Design decisions

- The GTC 1/2 key works like the G1000's PFD/MFD key: it sets which GTC the controls operate. The default is GTC 1, the left one.
- PFD, MFD and NAV/COM are the three buttons under the GTC screen. NAV/COM isn't a duplicate of the Radios page: it
  changes what the GTC shows, and the Radios page tunes without touching the GTC. What the knobs do depends on which
  was pressed last, on the deck or in the cockpit:
  - PFD: the upper knob sets the course, but only with NAV1 or NAV2 as the navigation source, or in OBS mode. With FMS
    it does nothing, as in the cockpit
  - MFD: the upper knob chooses the display pane, or moves the map pointer once it is on
  - NAV/COM: in the cockpit the upper knob tunes one COM radio. On the deck the two upper dials become the Radios page's
    COM1 and COM2 dials instead, so tuning works the same in both places. The lower knob is COM volume
  - The lower knob is map range in PFD (if a map is showing) and MFD; its push turns on the map pointer
- Pushing either upper dial is the knob's push, except in NAV/COM. Holding it for about a second is its long push.
- The last of those keys pressed is green, and the dials show what they do: CRS, PANE or the COM radios, and
  RNG or VOL. The G3000 doesn't publish its mode, so this follows the deck's keys only: after pressing a button in the
  cockpit, or starting a new flight, press the key on the deck to bring them back into step. Until then they show GTC.
- The Baro dial shows STD BARO from `XMLVAR_Baro1_ForcedToSTD`, which the G3000 sets itself, so it also follows the cockpit.
  Pushing the dial toggles STD.
- Turning Baro sets the PFD (altimeter 1) and the standby (altimeter 2) to exactly the same pressure, so there is no need
  for the standby's own M knob. It steps by 0.01 inHg or 1 hPa, whichever the dial is showing. Pushing puts only the PFD in
  STD, so the standby keeps the QNH. Turning in STD changes the standby and the QNH the PFD will return to; the PFD stays
  in STD.
- The small white figure is the standby's setting, always in inHg. If the two differ, for example after the M knob is used,
  the next click on the deck brings them together. The other aircraft show the actual sea-level pressure there, in purple.
- The two pages share the G1000's autopilot and radio controls, which are simulator-wide.

## Where the commands come from

Working Title's published G3000 source (https://github.com/microsoft/msfs-avionics-mirror,
`src/workingtitle-instruments-g3000`): `GtcInteractionEvent.ts` has the names and `GtcKnobHandler.ts` what they do.
Older G3000 versions had no GTC number in the names, so older lists online are out of date.

## Status

Tested by JJ (December 2026): the GTC 1/2 key, map range, the key to the
Radios page, the NAV/COM mode's radio dials and the baro push. Still to check:

- The upper knob's dials, including push and hold.
- The Autopilot page, especially VNAV and YD.
