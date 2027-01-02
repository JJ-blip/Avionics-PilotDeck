"""The profiles to build into dist/, one per set of avionics. See "Profiles" in CLAUDE.md.

Each entry is (profile name, id seed, folder in devices/). Units found in many aircraft, such as the G1000,
get a profile of their own; panels that belong to one aircraft share that aircraft's profile.
Once a profile is in use, never change its name or seed: PilotsDeck matches by name, and its ids come from the seed.
"""
PROFILES = [
    ("G1000", "avionics-g1000", "g1000"),
    ("GNS", "avionics-gns", "gns"),
    ("A320neo V2", "aircraft-a320neo-v2", "a320"),
    ("TBM 930", "aircraft-tbm930", "tbm930"),
    ("Twin Shark", "aircraft-twin-shark", "twin_shark"),
]
