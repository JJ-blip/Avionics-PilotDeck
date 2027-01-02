# Avionics PilotDeck: Stream Deck + profile

One Stream Deck + profile, "Avionics Knobs", for avionics in flight simulator aircraft:
a menu, then a set of pages per device. It is an input aid, not a display: the pilot can
already see the avionics and instruments. It covers only part of each device, mainly the knobs.

Based on GenericProfileByTorontoWill, which uses Fragtality's PilotsDeck plugin.

## Devices

| Folder | Device | Menu | Status |
|---|---|---|---|
| `devices/g1000/` | Garmin G1000 (Cessna 172) | Cessna | Built, not yet tested |
| `devices/gns/` | Garmin GNS530 and GNS430 (Cessna 172 with round dials) | Cessna | Built, not yet tested |
| `devices/a320_fcu/` | FCU (autopilot panel), iniBuilds A320neo V2 | Airbus | Built, not yet tested |
| `devices/twin_shark/` | LX and S8 (HpH Twin Shark glider, MSFS 2024), front seat | None: own profile only | Built, not yet tested |

A Boeing menu comes later, once there is a device to put on it.

Read a device's `NOTES.md` before changing its layout.

## Menu

- One page per manufacturer, first in the profile, so swiping the touch strip moves between them.
  The strip shows them as tabs: the current one green, the others greyed. The keys open its devices.
- Tapping the strip can't open a page: Stream Deck allows page links on keys only.
- Swiping also runs on into the device pages. That is built into Stream Deck.
- A device's Home page has an Exit key (R2C4) back to its menu. That key has one fixed target,
  so a device can be on one menu only.
- Everything is one profile because links between profiles break on import: Stream Deck gives each a
  new ID. Elgato documents a limit of 10 pages per profile, though one with 13 has loaded.
  This one now has 10, so check that all of them import before adding more.

## Aircraft profiles

`dist/` also has a profile for each aircraft in `AIRCRAFT` in `devices/menu.py`: the same device pages, with
no menu or Exit key. PilotsDeck can switch to them when the aircraft loads (on test). If that works, they may replace the
menu: each has its own page allowance, and a device can be in several.

The Twin Shark is only here, not on the menu, because "Avionics Knobs" already has 10 pages.

To set up on the PC with the Stream Deck, after importing them:

1. PilotsDeck tray icon > Profile Manager > Profile Mapping. Let it stop the Stream Deck software.
2. For each profile, tick "StreamDeck Profile modified for Switching", enter text found in the aircraft's
   name and click the plus button. The Profile Switcher key shows that name while the simulator is running.
3. Click Save.

Don't rename these profiles: PilotsDeck keeps its settings by profile name. That is documented for its own
package files; whether it also holds for a normal re-import is untested.

## Shared design rules

- The top-left key (R1C1) on every device page except Home returns to that device's Home. It shows
  the current page in green with HOME greyed below, like the PFD/MFD key. Exit has the same style.
- Give every key its own image file. When Stream Deck imports a profile, a shared image
  goes to only one key and the others show a default icon.
- Use pages with "Go to Page" keys, not Stream Deck folders.
- Use only fonts and images that come with Windows or PilotsDeck.
- Give each device its own PilotsDeck `X:` variable names, so devices don't interfere.

## Git

- After the first commit, JJ makes all commits. Claude must not commit or push.

## Project layout

- `source/` - the original GenericProfileByTorontoWill download and its unpacked copy. Read-only; never edit.
- `scripts/common.py` - parts every device can use: dials, keys, radio and autopilot pages, packaging.
- `scripts/build.py` - builds the menu and every device on it into one profile, plus the aircraft profiles. Needs Python with Pillow.
- `devices/menu.py` - the manufacturers and which devices each one lists, and the aircraft profiles.
- `devices/<name>/layout.py` - one device's pages and its own controls.
- `devices/<name>/NOTES.md` - that device's pages, design decisions and test status.
- `dist/` - the built `Avionics Knobs.streamDeckProfile` to import, and the aircraft profiles. Generated; never edit by hand.

Build from the project folder: `python scripts/build.py`
Claude: rebuild after every change to a layout or script, so `dist/` is always ready to import.
Bahnschrift isn't needed to build; without it the Home keys use a substitute font.

## Adding a device

Add `devices/<name>/layout.py` with `LABEL` and `PAGES`, then `NOTES.md`. Copy the approach in
`devices/g1000/`. Then list the folder name in `devices/menu.py` and add it to the table above.

- The first page is the device's Home and must be called "Home"; give it an `exit_key` if the
  device is on a menu.
- Link pages by name, not number: `page_key("AP", "Autopilot")`. The build works out the numbers.
- Optional: `MENU_TITLE` is the menu key's text, if not `LABEL`; `finish` adjusts every key and dial; `remember` keeps the device's `X:` variables alive on the menus.
- Never change `ID_SEED` in `devices/menu.py`.
