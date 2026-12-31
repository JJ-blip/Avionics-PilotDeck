"""Garmin GNS530 and GNS430: page layout and controls, shared by both units. See NOTES.md."""
import copy
from common import (DIM, EQUAL, NOT_EQUAL, choice_key, cmds, color_if, fms_elements, framed,
                    page_key, radio_page, ring, set_elements, src, store, text, titled)

LABEL = "GNS"
# PilotsDeck variable shared by both pages: 1 = GNS430, anything else (including unset) = GNS530.
UNIT = "X:GNSUNIT"
IS_530 = {"Address": UNIT, "Comparison": NOT_EQUAL, "Value": "1"}
IS_430 = {"Address": UNIT, "Comparison": EQUAL, "Value": "1"}
KEY_UP, DIAL_UP, DIAL_LEFT, DIAL_RIGHT, TOUCH_TAP = 1, 3, 4, 5, 6  # PilotsDeck's DeckCommandType codes
SLOTS = {KEY_UP: "KEY_UP", DIAL_UP: "DIAL_UP", DIAL_LEFT: "DIAL_LEFT", DIAL_RIGHT: "DIAL_RIGHT",
         TOUCH_TAP: "TOUCH_TAP"}
H_EVENT, K_EVENT = 8, 16  # PilotsDeck's CommandType codes

# ---------- commands ----------
def send(a, trigger, name, for_530, for_430, kind=H_EVENT):
    """Send one unit's command, chosen by UNIT. None = that unit has no such command."""
    slot = cmds(a)[SLOTS[trigger]]
    for unit, address, rule in (("530", for_530, IS_530), ("430", for_430, IS_430)):
        if address is None: continue
        c = copy.deepcopy(cmds(src("L2BC", "Encoder", "1,0"))["TOUCH_TAP"]["0"])
        c.update(Address=address, Name=f"{unit} {name}", CommandType=kind, WriteValue="", ResetValue="",
                 DeckCommandType=trigger, Conditions={"0": dict(rule)})
        slot[str(len(slot))] = c

def press(a, trigger, name, button):
    """Send a button or knob click, which both units name the same way."""
    send(a, trigger, name, f"H:AS530_{button}", f"H:AS430_{button}")

# ---------- dials ----------
def blank_dial():
    a = src("L2BC", "Encoder", "2,0")
    for slot in cmds(a): cmds(a)[slot] = {}
    return a

def hint(words, y): return text(words, 48, y, size=12)

def fms(which):
    a = blank_dial()
    knob = "RightLargeKnob" if which == "OUTER" else "RightSmallKnob"
    press(a, DIAL_LEFT, f"FMS {which} Left", f"{knob}_Left")
    press(a, DIAL_RIGHT, f"FMS {which} Right", f"{knob}_Right")
    press(a, DIAL_UP, "Cursor On/Off", "RightSmallKnob_Push")
    # Name the knob as RIGHT OUTER or RIGHT INNER, on two lines to fit: the units have a pair of knobs on each side.
    *rings, name = fms_elements(which)
    x = name["Position"][0]
    set_elements(a, rings + [text("RIGHT", x, -11, size=14.25), text(which, x, 11, size=14.25)])
    return titled(a, f"FMS RIGHT {which}", False)

def rng():
    # Clockwise = larger range, as on the G1000 pages.
    a = blank_dial()
    press(a, DIAL_LEFT, "Range In", "RNG_Zoom")
    press(a, DIAL_RIGHT, "Range Out", "RNG_Dezoom")
    press(a, DIAL_UP, "Menu", "MENU_Push")
    set_elements(a, [text("RNG", -45), ring(60, -45, True), hint("PUSH", -10), hint("MENU", 10)])
    return titled(a, "RNG", False)

def crs():
    a = blank_dial()
    send(a, DIAL_LEFT, "Course Down", "VOR1_OBI_DEC", "VOR2_OBI_DEC", K_EVENT)
    send(a, DIAL_RIGHT, "Course Up", "VOR1_OBI_INC", "VOR2_OBI_INC", K_EVENT)
    press(a, DIAL_UP, "CDI", "CDI_Push")
    press(a, TOUCH_TAP, "OBS", "OBS_Push")
    set_elements(a, [text("CRS", -45), ring(60, -45, True), hint("PUSH CDI", -12), hint("TAP OBS", 12)])
    return titled(a, "CRS", False)

# ---------- keys ----------
def button(title, event):
    a = framed(title)
    cmds(a)["KEY_UP"] = {}
    press(a, KEY_UP, title, event)
    return a

def vnav():
    """The GNS430 has no VNAV button, so the key greys out and does nothing while it is selected."""
    a = framed("VNAV")
    cmds(a)["KEY_UP"] = {}
    send(a, KEY_UP, "VNAV", "H:AS530_VNAV_Push", None)
    store(a)["DisplayElements"]["1"]["Manipulators"] = {"0": color_if(DIM, IS_430)}
    return a

def unit_key(): return choice_key("530/430", UNIT, (("530", IS_530), ("430", IS_430)))

def nav_com():
    """The shared radio page: it shows both units' radios at once, so only the added keys follow UNIT."""
    keys, dials = radio_page()
    # Reorder NAV1, NAV2, COM1, COM2 to match the panel from top to bottom: the 530's COM and NAV, then the 430's.
    dials = {f"{i},0": dials[f"{old},0"] for i, old in enumerate((2, 0, 3, 1))}
    return keys | {"1,0": button("MSG", "MSG_Push"), "2,0": vnav(), "3,0": unit_key()}, dials

# ---------- layout: keys and dials are "column,row", counted from 0 ----------
PAGES = [
    ("Home",
     {"0,0": page_key("NAV\nCOM", "Nav / Comms"), "1,0": button("DIRECT", "DirectTo_Push"),
      "2,0": button("FPL", "FPL_Push"), "3,0": button("PROC", "PROC_Push"),
      "0,1": unit_key(), "1,1": button("CLR", "CLR_Push"), "2,1": button("ENT", "ENT_Push")},
     {"0,0": fms("OUTER"), "1,0": fms("INNER"), "2,0": rng(), "3,0": crs()}),
    ("Nav / Comms", *nav_com()),
]
