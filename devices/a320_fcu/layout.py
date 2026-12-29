"""FCU (autopilot panel) of the iniBuilds A320neo V2: page layout and controls. See NOTES.md."""
import copy
from common import (DIM, EQUAL, GREEN, NOT_EQUAL, ap_key, cmds, exit_key, framed, live_value, set_elements,
                    show_if, src, store, text, titled)

LABEL = "FCU"
AMBER = "#FFAA00"
KEY_UP, DIAL_UP, DIAL_LEFT, DIAL_RIGHT, TOUCH_TAP = 1, 3, 4, 5, 6  # PilotsDeck's DeckCommandType codes
SLOTS = {KEY_UP: "KEY_UP", DIAL_UP: "DIAL_UP", DIAL_LEFT: "DIAL_LEFT", DIAL_RIGHT: "DIAL_RIGHT",
         TOUCH_TAP: "TOUCH_TAP"}

def on(variable): return (f"L:{variable}", EQUAL, "1")
def off(variable): return (f"L:{variable}", NOT_EQUAL, "1")  # also true while the variable is unset

# ---------- commands ----------
def press(a, trigger, variable, name, value="1", rule=None):
    """Write an aircraft L: variable. The aircraft acts on the 1 and clears it itself."""
    c = copy.deepcopy(cmds(src("L2BC", "Encoder", "1,0"))["TOUCH_TAP"]["0"])
    c.update(Address=f"L:{variable}", Name=name, CommandType=3, WriteValue=value, ResetValue="",  # 3 = L: variable
             DeckCommandType=trigger,
             Conditions={"0": dict(zip(("Address", "Comparison", "Value"), rule))} if rule else {})
    slot = cmds(a)[SLOTS[trigger]]
    slot[str(len(slot))] = c

# ---------- dials ----------
def knob(title, turn, push, pull, elements):
    """An FCU knob: turn, push the dial for the knob's push, tap the screen for its pull."""
    a = src("L2BC", "Encoder", "2,0")
    for slot in cmds(a): cmds(a)[slot] = {}
    press(a, DIAL_LEFT, f"{turn}_DN_COMMAND", f"{title} Down")
    press(a, DIAL_RIGHT, f"{turn}_UP_COMMAND", f"{title} Up")
    press(a, DIAL_UP, push, f"{title} Push")
    press(a, TOUCH_TAP, pull, f"{title} Pull")
    set_elements(a, elements)
    return titled(a, title, False)

def label(words, *rules):
    e = text(words, 0, -28, size=22, color=AMBER)
    return show_if(e, *rules) if rules else e

def number(name, variable, *rules, **value_format):
    e = live_value(name, f"L:{variable}", 0, color=AMBER, **value_format)
    return show_if(e, *rules) if rules else e

def dashes(count, variable):
    e = text("-" * count, 0, 22, size=35, color=AMBER)
    e["FontName"] = "Consolas"
    return show_if(e, on(variable))

def dot(variable):
    """The FCU's managed-mode dot."""
    e = text("\u25CF", 75, 22, size=20, color=AMBER)
    e["FontName"] = "Arial"
    return show_if(e, on(variable))

def speed():
    mach, dashed, managed = "INI_Airspeed_is_mach", "INI_FCU_SPD_DASHED", "INI_managed_speed"
    whole, decimal = dict(Digits=3, Round=0), dict(Round=2, DigitsTrailing=2)
    # In managed mode a speed that is still showing is the preselected one, which is a separate variable.
    return knob("SPD", "INI_AIRSPEED_DIAL", "INI_FCU_MANAGED_SPEED_BUTTON", "INI_FCU_SELECTED_SPEED_BUTTON", [
        label("SPD", off(mach)), label("MACH", on(mach)),
        number("Speed", "INI_Airspeed_Dial", off(dashed), off(managed), off(mach), **whole),
        number("Mach", "INI_Airspeed_Dial", off(dashed), off(managed), on(mach), **decimal),
        number("Preset Speed", "INI_Preset_Dial", off(dashed), on(managed), off(mach), **whole),
        number("Preset Mach", "INI_Preset_Dial", off(dashed), on(managed), on(mach), **decimal),
        dashes(3, dashed), dot(managed)])

def heading():
    dashed, track = "INI_FCU_HDG_DASHED", "INI_TRACK_FPA_STATE"
    return knob("HDG", "INI_HEADING_DIAL", "INI_FCU_MANAGED_HEADING_BUTTON", "INI_FCU_SELECTED_HEADING_BUTTON", [
        label("HDG", off(track)), label("TRK", on(track)),
        number("Heading", "INI_HEADING_DIAL", off(dashed), Digits=3, Round=0),
        dashes(3, dashed), dot("INI_FCU_HDG_DOT")])

def altitude():
    return knob("ALT", "INI_ALTITUDE_DIAL", "INI_FCU_ALTITUDE_PUSH_COMMAND", "INI_FCU_ALTITUDE_PULL_COMMAND", [
        label("ALT"), number("Altitude", "INI_Altitude_Dial", Digits=5, Round=0), dot("INI_FCU_ALT_DOT")])

def vertical_speed():
    dashed, track = "INI_FCU_VS_DASHED", "INI_TRACK_FPA_STATE"
    return knob("V/S", "INI_VVI_DIAL", "INI_FCU_PUSH_COMMAND", "AP9_BUTTON", [
        label("V/S", off(track)), label("FPA", on(track)),
        number("Vertical Speed", "INI_vvi_dial", off(dashed), off(track), Digits=4, Round=0, InsertSign=True),
        number("Flight Path Angle", "INI_FPA_DIAL", off(dashed), on(track),
               Digits=1, Round=1, DigitsTrailing=1, InsertSign=True),
        dashes(5, dashed)])

# ---------- keys ----------
def button(title, variable, light):
    """An FCU button; its bar is green while the aircraft's own light is on."""
    a = ap_key(title, "", f"L:{light}")
    cmds(a)["KEY_UP"] = {}
    press(a, KEY_UP, variable, title)
    return a

def altitude_step():
    """Switches the altitude knob between 100 and 1000 ft steps; the green number is the active one."""
    state, command = "INI_ALTITUDE_STATE", "INI_FCU_ALTITUDE_MODE_COMMAND"
    a = framed("ALT STEP")
    cmds(a)["KEY_UP"] = {}
    press(a, KEY_UP, command, "Step 1000", "1", off(state))
    press(a, KEY_UP, command, "Step 100", "0", on(state))
    items = [store(a)["DisplayElements"]["0"]]
    for words, y, rule in (("100", -26, off(state)), ("1000", 26, on(state))):
        for color in (DIM, GREEN):
            e = text(words, 0, y, size=26, color=color)
            e["Size"] = [144, 144]
            items.append(show_if(e, rule) if color == GREEN else e)
    set_elements(a, items)
    return a

# ---------- layout: keys and dials are "column,row", counted from 0 ----------
PAGES = [
    ("Home",
     {"0,0": button("AP1", "INI_AP1_BUTTON", "INI_ap1_on"), "1,0": button("AP2", "INI_AP2_BUTTON", "INI_ap2_on"),
      "2,0": button("A/THR", "AP8_BUTTON", "INI_ATHR_LIGHT"), "3,0": button("LOC", "AP6_BUTTON", "INI_MCU_LOC_LIGHT"),
      "0,1": button("APPR", "AP7_BUTTON", "INI_MCU_LAND_LIGHT"),
      "1,1": button("EXPED", "A320_FCU_EXPEDITE_COMMAND", "A320_EXPEDITE_LIGHT"),
      "2,1": altitude_step(), "3,1": exit_key(LABEL)},
     {"0,0": speed(), "1,0": heading(), "2,0": altitude(), "3,0": vertical_speed()}),
]
