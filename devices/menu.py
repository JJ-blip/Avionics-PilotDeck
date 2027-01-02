"""The front menu: one page per manufacturer, chosen by swiping the touch strip.

Each entry is (manufacturer, devices). A device is the name of its folder in devices/, or
("LABEL", None) for one that isn't built yet, which shows as a greyed key that does nothing.
A device can be on one menu only, because its Exit key has one fixed page to return to.
"""
NAME = "Avionics Knobs"
ID_SEED = "avionics-knobs-profile"  # never change: the profile's ids come from it

MENU = [
    ("Cessna", ["g1000", "gns"]),
    ("Airbus", ["a320_fcu"]),
]

# Profiles for one aircraft, which PilotsDeck can switch to when it loads. Each entry is (profile name,
# id seed, device). They have no menu, so no Exit key. Never change a name or seed: PilotsDeck matches by name.
AIRCRAFT = [
    ("Cessna 172", "aircraft-cessna-172", "g1000"),
    ("A320neo V2", "aircraft-a320neo-v2", "a320_fcu"),
    ("Twin Shark", "aircraft-twin-shark", "twin_shark"),
]
