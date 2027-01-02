# Twin Shark LX and S8

For the HpH Twin Shark glider in MSFS 2024 (gliding.si, not the Got Friends one). Front seat only: the LX flight
computer and the S8 variometer. It has its own profile, `Twin Shark`, and isn't on the menu.

## Pages

- Home
  - Keys: LX softkeys 1-8, placed as on the LX
  - Dials: S8 selector, LX zoom, LX mode, LX page
- S8 (swipe the touch strip; Home has no spare key for a link)
  - Keys: Home, MODE, ESC, ENTER
  - Dials: S8 selector, S8 volume, LX volume

## Design decisions

- There is no direct MacCready command. `MAC_CREADY_SETTING_INC/DEC` only turns the S8 selector, which zooms the
  map unless a menu is open. So the S8 dial does it through the Quick menu: push, turn to MacCready, push, turn,
  push, then tap for ESC. The dial shows the S8's MacCready in m/s.
- Don't write the `L:GSI_TS4_LK_` variables to set MacCready: that link is private and the instruments overwrite it.
- Softkeys, S8 buttons and knob pushes send PUSH and RELEASE, so holding works. Holding LX 1 for 4 seconds turns
  the LX off; holding S8 volume turns the S8 off.
- On an LX flight page the first press only shows the softkey labels; press again to act.
- The softkeys change with the LX page, so the keys show numbers. In Setup, which is always the same, they also
  show what they do.
- Turning Zoom right zooms in, as on the LX: in its menus the same turn raises a value. This is the opposite of
  Range on the G1000 and GNS pages.
- Direct H: events are used, not the aircraft's radio (ADF, NAV) events, so other aircraft aren't affected. The one
  exception is the tap for ESC, `NAV4_VOLUME_INC`, because a tap has no release.
- Distances and arrival heights can't be shown here: the aircraft doesn't publish them. The S8's own map shows them.

## Where the commands come from

`Twin-Shark-MSFS-Events-LVars-EN.pdf` and `Twin-Shark-LX-S8-Guide-EN.pdf` (add-on version 0.3.0). The events guide
was made from the add-on's files and says its commands were not tried in the running simulator.

## Status

Not yet tested in Stream Deck or the simulator.
