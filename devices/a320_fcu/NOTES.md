# A320neo FCU

The FCU (autopilot panel) of the iniBuilds A320neo V2, the A320neo that comes with the simulator.
It won't work with the FlyByWire A32NX or Fenix A320, which use different commands.

## Page

One page, opened from the Airbus menu:

- Dials: speed, heading, altitude, V/S
- Keys: AP1, AP2, A/THR, LOC / APPR, EXPED, altitude step (100/1000), Exit

## Design decisions

- Turn a dial to turn the knob. Push the dial for the knob's push (managed; level off on V/S).
  Tap the dial's screen for the knob's pull (selected; engage on V/S), as a dial can't be pulled.
- The dials show what the FCU shows: the value, or dashes, and a dot for managed mode. The labels change to
  MACH, TRK and FPA with the aircraft.
- A mode key's bar is green while the aircraft's own button light is on.
- SPD/MACH, HDG-V/S / TRK-FPA and metric altitude have no key, for lack of room. Their commands are
  `INI_SPD_MACH_BUTTON`, `INI_FCU_HDG_VS_COMMAND` and `INI_FCU_METRIC_STATE`.

## Where the commands come from

iniBuilds publishes no list, so the variable names come from a MobiFlight project for a miniFCU,
`Inibuilds_A32x_miniFCU_miniEFIS_plus_honeycomb_bravo_V1` (November 2025). Every command writes 1 to an
`L:` variable, which the aircraft clears itself. The altitude step instead writes the wanted state.
To check a name in the simulator: Developer Mode > Tools > Behaviors, point at the control, press Ctrl+G.

## Status

Not yet tested in Stream Deck or the simulator. Our own assumptions, not taken from the project:

- `INI_ALTITUDE_STATE` 1 means 1000 ft steps. If the green number is the wrong one, swap the rules in `altitude_step`.
- The speed dot follows `INI_managed_speed`.
- Turning a dial quickly may lose clicks, as each click writes the same variable.
