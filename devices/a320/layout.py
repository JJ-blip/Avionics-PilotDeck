"""iniBuilds A320neo V2: the FCU (autopilot panel) and captain's EFIS panel. See NOTES.md."""
import copy
from common import (DIM, EQUAL, GREATER, GREEN, LESS_EQUAL, NOT_EQUAL, ap_key, cmds, framed, home_key,
                    live_value, page_key, set_elements, show_if, src, store, text, titled)

LABEL = "A320"
AMBER = "#FFAA00"
KEY_UP, DIAL_UP, DIAL_LEFT, DIAL_RIGHT, TOUCH_TAP = 1, 3, 4, 5, 6  # PilotsDeck's DeckCommandType codes
SLOTS = {KEY_UP: "KEY_UP", DIAL_UP: "DIAL_UP", DIAL_LEFT: "DIAL_LEFT", DIAL_RIGHT: "DIAL_RIGHT",
         TOUCH_TAP: "TOUCH_TAP"}
L_VAR, CALCULATOR, K_EVENT = 3, 9, 16  # PilotsDeck's CommandType codes

def on(variable): return (f"L:{variable}", EQUAL, "1")
def off(variable): return (f"L:{variable}", NOT_EQUAL, "1")  # also true while the variable is unset

# ---------- commands ----------
def command(a, trigger, name, address, kind, *rules, value="", other=""):
    """Add a command that runs while every rule is true. With `other`, it toggles between `value` and `other`."""
    c = copy.deepcopy(cmds(src("L2BC", "Encoder", "1,0"))["TOUCH_TAP"]["0"])
    c.update(Address=address, Name=name, CommandType=kind, WriteValue=value, ResetValue=other, DeckCommandType=trigger,
             Conditions={str(i): dict(zip(("Address", "Comparison", "Value"), rule)) for i, rule in enumerate(rules)})
    slot = cmds(a)[SLOTS[trigger]]
    slot[str(len(slot))] = c

def press(a, trigger, variable, name, value="1", rule=None):
    """Write an aircraft L: variable. The aircraft acts on the 1 and clears it itself."""
    command(a, trigger, name, f"L:{variable}", L_VAR, *([rule] if rule else []), value=value)

# ---------- FCU dials ----------
def blank_dial():
    a = src("L2BC", "Encoder", "2,0")
    for slot in cmds(a): cmds(a)[slot] = {}
    return a

def knob(title, turn, push, pull, elements):
    """An FCU knob: turn, push the dial for the knob's push, tap the screen for its pull."""
    a = blank_dial()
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
        dashes(3, dashed), dot("INI_FCU_SPD_DOT")])  # not `managed`, which can stay on after the FCU's dot clears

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

# ---------- EFIS dials ----------
def baro():
    """The captain's baro knob: turn, tap the screen to switch between QNH and STD, push for inHg or hPa."""
    # The knob does nothing in STD. In hPa, work out the next whole hPa (the simulator counts in sixteenths),
    # because KOHLSMAN_INC and _DEC always step by 0.01 inHg, about a third of a hPa.
    mode, hpa = "L:XMLVAR_Baro1_Mode", "XMLVAR_Baro_Selector_HPA_1"
    qnh, std = (mode, LESS_EQUAL, "1"), (mode, GREATER, "1")  # 3 = STD; 2 is also treated as STD, as HubHop does
    a = blank_dial()
    for trigger, word, sign, event in ((DIAL_LEFT, "Down", "-", "DEC"), (DIAL_RIGHT, "Up", "+", "INC")):
        command(a, trigger, f"Baro {word} hPa",
                f"(A:KOHLSMAN SETTING MB:1, Millibars) near 1 {sign} 16 * (>K:KOHLSMAN_SET)", CALCULATOR, qnh, on(hpa))
        command(a, trigger, f"Baro {word} inHg", f"KOHLSMAN_{event}", K_EVENT, qnh, off(hpa))
    # The real knob is pulled for STD and pushed for QNH; the tap does whichever applies.
    press(a, TOUCH_TAP, "INI_1_ALTIMETER_PULL_COMMAND", "Baro Pull (STD)", rule=qnh)
    press(a, TOUCH_TAP, "INI_1_ALTIMETER_PUSH_COMMAND", "Baro Push (QNH)", rule=std)
    command(a, DIAL_UP, "Baro inHg / hPa", f"L:{hpa}", L_VAR, value="1", other="0")
    big = text("STD", 0, 22, size=35, color=AMBER)
    unit = lambda words, rule: show_if(text(words, 72, -28, size=12, color=AMBER), qnh, rule)
    set_elements(a, [
        show_if(text("QNH", 0, -28, size=22, color=AMBER), qnh), show_if(big, std),
        show_if(live_value("Baro hPa", "(A:KOHLSMAN SETTING MB:1, Millibars)", 0, color=AMBER, Digits=4, Round=0),
                qnh, on(hpa)),
        show_if(live_value("Baro inHg", "(A:KOHLSMAN SETTING HG:1, inHg)", 0, color=AMBER, Round=2, DigitsTrailing=2),
                qnh, off(hpa)),
        unit("hPa", on(hpa)), unit("inHg", off(hpa))])
    return titled(a, "BARO", False)

def selector(title, variable, positions):
    """A rotary switch that stops at each end. The dial shows the name of its position."""
    a = blank_dial()
    command(a, DIAL_LEFT, f"{title} Left", f"L:{variable}", L_VAR, value="$-1:0")  # $step:limit
    command(a, DIAL_RIGHT, f"{title} Right", f"L:{variable}", L_VAR, value=f"$1:{len(positions) - 1}")
    set_elements(a, [label(title), number(title, variable, Round=0,
                                          Mappings={str(i): name for i, name in enumerate(positions)})])
    return titled(a, title, False)

# ---------- keys ----------
def button(title, variable, light):
    """A panel button; its bar is green while the aircraft's own light is on."""
    a = ap_key(title, "", f"L:{light}")
    cmds(a)["KEY_UP"] = {}
    press(a, KEY_UP, variable, title)
    return a

def switch(title, variable):
    """An EFIS button (FD, LS) that is a plain on/off variable."""
    a = ap_key(title, "", f"L:{variable}")
    cmds(a)["KEY_UP"] = {}
    command(a, KEY_UP, title, f"L:{variable}", L_VAR, value="1", other="0")
    return a

def altitude_step():
    """Switches the altitude knob between 100 and 1000 ft steps; the green number is the active one."""
    state, step = "INI_ALTITUDE_STATE", "INI_FCU_ALTITUDE_MODE_COMMAND"
    a = framed("ALT STEP")
    cmds(a)["KEY_UP"] = {}
    press(a, KEY_UP, step, "Step 100 / 1000")  # each 1 moves the switch to its other position; 0 does nothing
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
      "2,1": altitude_step(), "3,1": page_key("EFIS", "EFIS")},
     {"0,0": speed(), "1,0": heading(), "2,0": altitude(), "3,0": vertical_speed()}),
    ("EFIS",
     {"0,0": home_key("EFIS"), "1,0": switch("FD", "INI_FD1_ON"), "2,0": switch("LS", "INI_LS_CAPTAIN"),
      "3,0": button("CSTR", "INI_EFIS_CPT_CSTR_BUTTON", "INI_SHOW_CONSTRAINTS"),
      "0,1": button("WPT", "INI_EFIS_CPT_FIXES_BUTTON", "INI_SHOW_FIXES"),
      "1,1": button("VOR.D", "INI_EFIS_CPT_VOR_BUTTON", "INI_SHOW_VORS"),
      "2,1": button("NDB", "INI_EFIS_CPT_NDB_BUTTON", "INI_SHOW_NDBS"),
      "3,1": button("ARPT", "INI_EFIS_CPT_ARPT_BUTTON", "INI_SHOW_AIRPORTS")},
     {"0,0": baro(), "1,0": selector("ND MODE", "INI_MAP_MODE_CAPT_SWITCH", ("LS", "VOR", "NAV", "ARC", "PLAN")),
      "2,0": selector("ND RANGE", "INI_MAP_RANGE_CAPT_SWITCH", ("10", "20", "40", "80", "160", "320"))}),
]
