# Avionics PilotDeck: Stream Deck + profiles

Stream Deck + profiles for avionics in flight simulator aircraft, one profile per set of avionics.
They are input aids, not displays: the pilot can already see the avionics and instruments.
Each covers only part of its avionics, mainly the knobs.

Based on GenericProfileByTorontoWill (https://flightsim.to/addon/86661/g1000-generic-profile-for-pilotsdeck-and-streamdeck), which uses Fragtality's PilotsDeck plugin.

## Devices

| Folder | Device | Profile | Mapping text | Status |
|---|---|---|---|---|
| `devices/g1000/` | Garmin G1000 | G1000 | `c172sp_g1000` | Built, partly tested |
| `devices/gns/` | Garmin GNS530 and GNS430 | GNS | `c172sp_classic` | Built, not yet tested |
| `devices/a320/` | iniBuilds A320neo V2: FCU and captain's EFIS | A320neo V2 | set by JJ | Built, partly tested |
| `devices/tbm930/` | TBM 930: G3000 touchscreen controllers, autopilot, radios | TBM 930 | `asobo_tbm930` | Built, partly tested |
| `devices/twin_shark/` | HpH Twin Shark glider: front seat LX and S8 | Twin Shark | not known yet | Built, not yet tested |

Not built: Avidyne IFD 540/550, in the Cessna 172 versions with `c172sp_ifd` in their path.

Read a device's `NOTES.md` before changing its layout.

## Profiles

`devices/profiles.py` lists the profiles. PilotsDeck switches to one when an aircraft mapped to it loads
(JJ confirmed this works, December 2026).

- Profiles are per set of avionics, not per aircraft: another aircraft with a G1000 needs only another mapping
  text, not another profile. Panels that belong to one aircraft, such as the A320's, share that aircraft's profile.
- PilotsDeck matches against the path of the aircraft's file, not its `TITLE`, and developers can change it.
  So use specific text: a match that fails gives the default profile, but one that is too broad (`C172` matched
  every Cessna 172) loads the wrong pages. The path is in PilotsDeck's log, after "Profiles for Aircraft".
- The default profile is JJ's own, made in the Stream Deck app, for choosing by hand when nothing matches.
- Elgato documents a limit of 10 pages per profile.
- Don't link between profiles here: Stream Deck gives each a new ID on import, which breaks the links.

To set up on the PC with the Stream Deck, after importing them:

1. PilotsDeck tray icon > Profile Manager > Profile Mapping. Let it stop the Stream Deck software.
2. For each profile, tick "StreamDeck Profile modified for Switching", enter the mapping text and
   click the plus button. A profile can have several.
3. Click Save.

Don't rename these profiles: PilotsDeck keeps its settings by profile name. That is documented for its own
package files; whether it also holds for a normal re-import is untested.

## Shared design rules

- The top-left key (R1C1) on every device page except Home returns to that device's Home. It shows
  the current page in green with HOME greyed below, like the PFD/MFD key.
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
- `scripts/build.py` - builds every profile. Needs Python with Pillow.
- `devices/profiles.py` - the profiles and the folder each one is built from.
- `devices/<name>/layout.py` - one device's pages and its own controls.
- `devices/<name>/NOTES.md` - that device's pages, design decisions and test status.
- `dist/` - the built profiles to import. Generated; never edit by hand.

Build from the project folder: `python scripts/build.py`
Claude: rebuild after every change to a layout or script, so `dist/` is always ready to import.
Bahnschrift isn't needed to build; without it the Home keys use a substitute font.

## Adding a device

Add `devices/<name>/layout.py` with `LABEL` and `PAGES`, then `NOTES.md`. Copy the approach in
`devices/g1000/`. Then add a profile for it to `devices/profiles.py`, and add it to the table above.

- The first page is the device's Home and must be called "Home".
- Link pages by name, not number: `page_key("AP", "Autopilot")`. The build works out the numbers.
- Optional: `finish` adjusts every key and dial.
- PilotsDeck forgets an `X:` variable about a minute after no page uses it, so every page must refer to the
  device's own; `keep_alive` in `common.py` does this for pages that don't otherwise use them.
- Never change the name or id seed of a profile that is in use.
