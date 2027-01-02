# Avionics PilotDeck

Profiles for the **Elgato Stream Deck +** that work the avionics in **Microsoft Flight Simulator 2024**: turn a real dial
instead of dragging a cockpit knob with the mouse.

There is one profile for each set of avionics, which you choose by hand or set to switch
automatically when you load an aircraft.
They are for input, not extra displays. You still read the cockpit screens; the deck gives you the knobs and the buttons
you use most.

## Profiles

| Profile | For | Pages |
|---|---|---|
| [G1000](dist/G1000.streamDeckProfile) | Garmin G1000, as in the Cessna 172 | Home, Flight Plan, Nav / Comms, Range / CRS, Autopilot |
| [GNS](dist/GNS.streamDeckProfile) | Garmin GNS 530 and GNS 430, as in the Cessna 172 with round dials | Home, Nav / Comms |
| [A320neo V2](dist/A320neo%20V2.streamDeckProfile) | iniBuilds A320neo V2, included with the simulator | FCU, EFIS |
| [TBM 930](dist/TBM%20930.streamDeckProfile) | TBM 930 with Garmin G3000, included with the simulator | Home, Autopilot, Radios |
| [Twin Shark](dist/Twin%20Shark.streamDeckProfile) | HpH Twin Shark glider by gliding.si: the front seat's LX and S8 | Home, S8 |

All but the Twin Shark have been tested in the simulator, and all are still being refined.

The A320 profile won't work with the FlyByWire or Fenix A320, which use different commands.

## What you need

- An Elgato Stream Deck +, the model with four dials. The profiles don't fit other models.
- Windows and Microsoft Flight Simulator 2024. The 2020 version is untested.
- [PilotsDeck](https://github.com/Fragtality/PilotsDeck/releases/latest), the free Stream Deck plugin that connects the
  deck to the simulator. These profiles are made with version 0.9.9 and do nothing without it.

PilotsDeck's installer adds anything else that's needed. You can leave out its FSUIPC option, which these profiles don't use.

## Install

1. Install PilotsDeck and check that its icon appears in the Windows notification area.
2. Download the profiles you want from the [dist](dist) folder.
3. Double-click each one to import it into the Stream Deck software.

That's all you need: choose a profile by hand in the Stream Deck software whenever you change aircraft.

### Optional: switch profiles automatically

PilotsDeck can choose the profile for you when an aircraft loads, but you have to set it up first. You give each profile some
text, and PilotsDeck switches to that profile when the text appears in the path of the aircraft's file.

1. Right-click the PilotsDeck icon, then open **Profile Manager** > **Profile Mapping**. Let it stop the Stream Deck software.
2. For each profile, tick **StreamDeck Profile modified for Switching**, enter your text and click the plus button. A profile
   can have several.
3. Click **Save**.

These are examples, for the aircraft the profiles were made with:

| Profile | Example text |
|---|---|
| G1000 | `c172sp_g1000` |
| GNS | `c172sp_classic` |
| A320neo V2 | `microsoft-a320neo` |
| TBM 930 | `asobo_tbm930` |

Other text works just as well, as long as it tells your aircraft apart. `G1000` is fine if it appears only in the paths of
aircraft that have one, but `C172` would match every Cessna 172, whatever its avionics. To see an aircraft's path, load it and
look in PilotsDeck's log, after "Profiles for Aircraft".

After importing a newer version of a profile, check that its text is still there.

## Using the profiles

- **Finding your way:** the top-left key returns to Home from any other page.
- **Dials:** turn one to turn the knob. Many can also be pushed, or tapped on the screen above them.
- **Green** means on or selected.
- **Two units, one set of controls:** a key chooses which unit the dials work: PFD/MFD on the G1000, 530/430 on the GNS, and
  GTC 1/2 on the TBM.

Some things are worth knowing for each profile:

- **G1000:** pushing Baro switches STD on and off, but only while the PFD shows its main softkey menu.
- **GNS:** pushing either FMS dial turns the cursor on and off. Pushing Range is MENU. There is no autopilot page.
- **A320neo V2:** on the FCU, push a dial for the knob's push (managed) and tap its screen for the knob's pull (selected).
  Baro differs: tap for STD, push for inHg or hPa.
- **TBM 930:** Baro sets the PFD and the standby altimeter together. The PFD, MFD and NAV/COM keys change what the upper and
  lower dials do, as they do in the cockpit. After using those buttons in the cockpit, press the matching key on the deck too.
- **Twin Shark:** swipe the touch strip for the S8 page. To set MacCready, push the S8 dial to open its Quick menu, turn to
  MacCready and push; turn to the value and push; then tap the screen above the dial to close the menu.

The full details are in each profile's notes: [G1000](devices/g1000/NOTES.md),
[GNS](devices/gns/NOTES.md), [A320neo V2](devices/a320/NOTES.md), [TBM 930](devices/tbm930/NOTES.md) and
[Twin Shark](devices/twin_shark/NOTES.md).

## If something doesn't work

- **Nothing responds:** check that PilotsDeck is running. Security software sometimes blocks it.
- **The radios work but the avionics' knobs and buttons don't:** the MobiFlight module is probably missing. Run PilotsDeck's
  installer again, then restart the simulator.
- **Automatic switching loads the wrong profile, or none:** compare your mapping text with the aircraft's path in PilotsDeck's log.
- **One control does nothing:** an aircraft or simulator update may have changed its command. Please open an issue saying which
  aircraft, profile and control.

## Changing the profiles

The files in `dist` are built from Python scripts. You only need this section to change them.

Based on GenericProfileByTorontoWill (https://flightsim.to/addon/86661/g1000-generic-profile-for-pilotsdeck-and-streamdeck).

If you wish to rebuild, download TorontoWill's profile and unpack it into `source/` before running `scripts/build.py`. Such that source/GenericProfileByTorontoWill-forPilotsDeck-v1.3.steamDeckProfile and source/B7E7F78C-3360-4144-A9E2-9C20633B2277.sdProfile etc exist.


1. Install Python and [Pillow](https://python-pillow.org): `pip install Pillow`
2. Edit the profile's `layout.py` in [devices](devices).
3. Run `python scripts/build.py`, then import the new file from `dist`.

[CLAUDE.md](CLAUDE.md) covers the design rules and how to add another aircraft.

## Credits

This project depends on other people's work:

- **[TorontoWill](https://flightsim.to/addon/86661/g1000-generic-profile-for-pilotsdeck-and-streamdeck)** made the G1000 /
  generic profile that this project began from. These profiles are built using 26 of its controls: 12 dials and 14 keys. The
  original, version 1.3, is kept unchanged in [source](source), and the build needs it.
- **[Fragtality](https://github.com/Fragtality/PilotsDeck)** makes PilotsDeck, which does all the work between the deck and
  the simulator.
- **[MobiFlight](https://www.mobiflight.com)** makes the WASM module, and its community runs
  [HubHop](https://hubhop.mobiflight.com), a source for many of the cockpit commands.
- **[Working Title](https://github.com/microsoft/msfs-avionics-mirror)** publishes the source of the simulator's Garmin
  avionics, which shows how the G1000 and G3000 handle their controls.
- **[AirPanel](https://github.com/hal971/AirPanel)** helped to confirm the A320's EFIS commands.
- **[Pillow](https://python-pillow.org)** draws the key images.

The profiles were written with help from Claude, Anthropic's AI assistant.

This is a hobby project for simulator use only. It isn't connected with or endorsed by Elgato, Microsoft, Garmin, iniBuilds
or any other company named here.
