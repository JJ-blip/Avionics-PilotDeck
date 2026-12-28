# Avionics PilotDeck: Stream Deck + profiles

Stream Deck + profiles for avionics in flight simulator aircraft, one profile per
device. They are input aids, not displays: the pilot can already see the avionics
and instruments. Each profile covers only part of its device, mainly the knobs.

Based on GenericProfileByTorontoWill, which uses Fragtality's PilotsDeck plugin.

## Devices

| Folder | Device | Profile | Status |
|---|---|---|---|
| `devices/g1000/` | Garmin G1000 (Cessna 172) | G1000 Knobs | Built, not yet tested |

Read a device's `NOTES.md` before changing its layout.

## Shared design rules

- The top-left key (R1C1) on every page except Home returns to Home. It shows the
  current page in green with HOME greyed below, like the PFD/MFD key.
- Give every key its own image file. When Stream Deck imports a profile, a shared image
  goes to only one key and the others show a default icon.
- Use pages with "Go to Page" keys, not Stream Deck folders.
- Use only fonts and images that come with Windows or PilotsDeck.
- Give each device its own PilotsDeck `X:` variable names, so profiles don't interfere.

## Git

- After the first commit, JJ makes all commits. Claude must not commit or push.

## Project layout

- `source/` - the original GenericProfileByTorontoWill download and its unpacked copy. Read-only; never edit.
- `scripts/common.py` - parts every device can use: dials, keys, radio and autopilot pages, packaging.
- `scripts/build.py` - builds one device or all of them. Needs Python with Pillow.
- `devices/<name>/layout.py` - one device's pages and its own controls.
- `devices/<name>/NOTES.md` - that device's pages, design decisions and test status.
- `dist/` - the built profiles to import. Generated; never edit by hand.

Build from the project folder: `python scripts/build.py`, or `python scripts/build.py g1000` for one device.
After changing `common.py`, build every device.
Claude: rebuild after every change to a layout or script, so `dist/` is always ready to import.
Bahnschrift isn't needed to build; without it the Home keys use a substitute font.

## Adding a device

Add `devices/<name>/layout.py` with `NAME`, `ID_SEED` and `PAGES` (and `finish` if its
commands need adjusting), then `NOTES.md`, and add it to the table above. Copy the
approach in `devices/g1000/`. Never change an `ID_SEED` once its profile is in use.
