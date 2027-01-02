# A320neo V2

The FCU (autopilot panel) and captain's EFIS panel of the iniBuilds A320neo V2, the A320neo that comes with the simulator.
It won't work with the FlyByWire A32NX or Fenix A320, which use different commands.

## Pages

- Home (the FCU)
  - Dials: speed, heading, altitude, V/S
  - Keys: AP1, AP2, A/THR, LOC / APPR, EXPED, altitude step (100/1000), EFIS (opens the other page)
- EFIS
  - Dials: baro, ND mode, ND range; the fourth is free
  - Keys: Home, FD, LS, CSTR / WPT, VOR.D, NDB, ARPT

## Design decisions

- Turn a dial to turn the knob. Push the dial for the knob's push (managed; level off on V/S).
  Tap the dial's screen for the knob's pull (selected; engage on V/S), as a dial can't be pulled.
- The dials show what the FCU shows: the value, or dashes, and a dot for managed mode. The labels change to
  MACH, TRK and FPA with the aircraft.
- On Baro, tapping the screen switches between QNH and STD, and pushing switches between inHg and hPa. This differs
  from the FCU dials, where push and tap are the real knob's push and pull. Turning it steps 1 hPa or 0.01 inHg
  to match, and does nothing in STD.
- The ND dials stop at each end, like the real switches.
- The WPT to ARPT keys press the aircraft's buttons. Don't write the `INI_SHOW_` variables, which are only their
  lights: that can leave several on at once.
- A mode key's bar is green while the aircraft's own button light is on.
- SPD/MACH, HDG-V/S / TRK-FPA and metric altitude have no key, for lack of room. Their commands are
  `INI_SPD_MACH_BUTTON`, `INI_FCU_HDG_VS_COMMAND` and `INI_FCU_METRIC_STATE`.

## Where the commands come from

FCU:
iniBuilds publishes no list, so the variable names come from a MobiFlight project for a miniFCU,
`Inibuilds_A32x_miniFCU_miniEFIS_plus_honeycomb_bravo_V1` (November 2025). Every command writes 1 to an
`L:` variable, which the aircraft clears itself.

EFIS: two sources agree on every name, HubHop's list for this aircraft
(https://hubhop.mobiflight.com/aircraft/msfs/inibuilds/a320/efis/) and the A320 sample in AirPanel
(https://github.com/hal971/AirPanel, June 2026). STD being `XMLVAR_Baro1_Mode` 3 is from AirPanel only.

The speed dot is `INI_FCU_SPD_DOT`, found by JJ in the simulator. The other projects use `INI_managed_speed`, which
doesn't always clear with the FCU's dot.

PilotsDeck reports live values, which is a quick way to try a name: open `http://localhost:42042/v1/register/L:NAME`
once, then `http://localhost:42042/v1/get/L:NAME`.

To check a name in the simulator: Developer Mode > Tools > Behaviors, point at the control, press Ctrl+G.

## Status

Tested by JJ (December 2026): baro, ND mode, ND range, the CSTR to ARPT keys and the altitude step.
The rest is not yet confirmed. Our own assumptions, not taken from the project:

- Baro sets only the captain's altimeter.
- While `INI_managed_speed` is 1, the speed shown is the preselected one (`INI_Preset_Dial`), as on HubHop. That variable
  can stay 1 after the FCU's dot clears, so check the number after pulling the knob.
- Turning a dial quickly may lose clicks, as each click writes the same variable.
