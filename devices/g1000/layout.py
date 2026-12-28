"""G1000 Knobs: page layout and G1000-specific controls. See NOTES.md."""
import copy
from common import (DIM, EQUAL, GREEN, NOT_EQUAL, SHOW_IF, autopilot_page, baro_dial, cmds, framed, home_key,
                    one_command, page_key, radio_page, ring, set_elements, src, store, text, titled)

NAME = "G1000 Knobs"
ID_SEED = "g1000-knobs-profile"  # never change: the profile's ids come from it
# PilotsDeck variable shared by every page: 1 = MFD, anything else (including unset) = PFD.
TARGET = "X:G1000TARGET"
IS_PFD = {"Address": TARGET, "Comparison": NOT_EQUAL, "Value": "1"}
IS_MFD = {"Address": TARGET, "Comparison": EQUAL, "Value": "1"}


# ---------- dials ----------
def fms(which):
    a = src("L2BC", "Encoder", "3,0")
    i, outer = (0, True) if which == "OUTER" else (1, False)
    one_command(a, "DIAL_LEFT", i)
    one_command(a, "DIAL_RIGHT", i)
    one_command(a, "DIAL_UP", 0, Address="H:AS1000_MFD_FMS_Upper_PUSH", Name="Cursor On/Off")
    cmds(a)["TOUCH_TAP"] = {}
    set_elements(a, [text("FMS", 40), ring(90, 40, outer), ring(60, 40, not outer),
                     text(which, -52, size=14.25)])
    return titled(a, f"FMS {which}", False)

def crs():
    a = src("L2BC", "Encoder", "0,0")
    one_command(a, "DIAL_LEFT", 1)
    one_command(a, "DIAL_RIGHT", 1)
    cmds(a)["TOUCH_TAP"] = {}
    set_elements(a, [text("CRS", 0), ring(90, 0, False), ring(60, 0, True)])
    return titled(a, "CRS", False)

def rng():
    # Clockwise = larger range, as on the real knob (the original was reversed).
    a = src("L2BC", "Encoder", "2,0")
    one_command(a, "DIAL_LEFT", 0, Address="H:AS1000_MFD_RANGE_DEC", Name="Range Dec")
    one_command(a, "DIAL_RIGHT", 0, Address="H:AS1000_MFD_RANGE_INC", Name="Range Inc")
    set_elements(a, [text("RNG", 0), ring(60, 0, True)])
    return titled(a, "RNG", False)

def pan():
    # Text arrows replace Images/ArrowNoBorder.png, which PilotsDeck does not ship.
    a = src("L2BC", "Encoder", "1,0")
    items = [text("PAN", 0)]
    for source, parts in (("1", (("\u25C4", -50, 0), ("\u25BA", 50, 0))),
                          ("2", (("\u25B2", 0, -32), ("\u25BC", 0, 32)))):
        for glyph, x, y in parts:
            e = text(glyph, x, y, color=GREEN)
            e["FontName"] = "Arial"
            e["Manipulators"] = copy.deepcopy(SHOW_IF[source]["Manipulators"])
            items.append(e)
    set_elements(a, items)
    return titled(a, "PAN", False)

# ---------- keys ----------
def bezel(pos, title):
    a = framed(title)
    event = src("L2BC", "Keypad", pos)["Settings"]["settingsModel"]["AddressAction"]
    cmds(a)["KEY_UP"]["0"].update(Address=event, Name=title, CommandType=8)  # 8 = H: event
    return a

def target_key():
    """Switches the G1000 controls between PFD and MFD; the green name is the active one."""
    a = framed("TARGET")
    toggle = copy.deepcopy(cmds(src("L2BC", "Encoder", "1,0"))["TOUCH_TAP"]["0"])
    toggle.update(Address=TARGET, Name="PFD / MFD Toggle", DeckCommandType=1)  # 1 = key up
    cmds(a)["KEY_UP"] = {"0": toggle}
    items = [store(a)["DisplayElements"]["0"]]
    for name, y, rule in (("PFD", -26, IS_PFD), ("MFD", 26, IS_MFD)):
        for color in (DIM, GREEN):
            e = text(name, 0, y, size=26, color=color)
            e["Size"] = [144, 144]
            if color == GREEN:
                e["Manipulators"] = copy.deepcopy(SHOW_IF["1"]["Manipulators"])
                e["Manipulators"]["0"]["Conditions"] = {"0": dict(rule)}
            items.append(e)
    set_elements(a, items)
    return titled(a, "PFD/MFD", False)

def finish(action):
    """Give every G1000 bezel command a PFD and an MFD version, chosen by TARGET."""
    commands = action["Settings"].get("settingsStore", {}).get("ActionCommands", {})
    for slot, entries in commands.items():
        routed = []
        for c in entries.values():
            if not c["Address"].startswith("H:AS1000_MFD_"):
                routed.append(c)
                continue
            for name, rule in (("PFD", IS_PFD), ("MFD", IS_MFD)):
                v = copy.deepcopy(c)
                v["Address"] = c["Address"].replace("_MFD_", f"_{name}_")
                v["Name"] = f"{name} {c['Name']}"
                v["Conditions"][str(len(v["Conditions"]))] = dict(rule)
                routed.append(v)
        commands[slot] = {str(i): c for i, c in enumerate(routed)}

# ---------- layout: keys and dials are "column,row", counted from 0 ----------
PAGES = [
    ("Home",
     {"0,0": page_key("FPL", 2), "1,0": page_key("NAV\nCOM", 3),
      "2,0": page_key("RNG\nCRS", 4), "3,0": page_key("AP", 5),
      "0,1": target_key()}, {}),
    ("Flight Plan",
     {"0,0": home_key("FPL"), "0,1": target_key(), "1,0": bezel("1,0", "DIRECT"), "2,0": bezel("2,0", "FPL"), "3,0": bezel("3,0", "CLR"),
             "1,1": bezel("1,1", "MENU"), "2,1": bezel("2,1", "PROC"), "3,1": bezel("3,1", "ENT")},
     {"0,0": fms("OUTER"), "1,0": fms("INNER"), "2,0": rng(), "3,0": pan()}),
    ("Nav / Comms", *radio_page()),
    ("Range / CRS", {"0,0": home_key("RNG/CRS"), "0,1": target_key()},
     {"0,0": rng(), "1,0": crs(), "2,0": baro_dial(), "3,0": pan()}),
    ("Autopilot", *autopilot_page()),
]
