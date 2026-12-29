"""G1000 Knobs: page layout and G1000-specific controls. See NOTES.md."""
import copy
from common import (DIM, EQUAL, GREATER, GREATER_EQUAL, GREEN, LESS, LESS_EQUAL, NOT_EQUAL, SHOW_IF,
                    autopilot_page, baro_dial, cmds, exit_key, framed, home_key, one_command, page_key, radio_page,
                    ring, set_elements, src, store, text, titled)

LABEL = "G1000"
# PilotsDeck variable shared by every page: 1 = MFD, anything else (including unset) = PFD.
TARGET = "X:G1000TARGET"
IS_PFD = {"Address": TARGET, "Comparison": NOT_EQUAL, "Value": "1"}
IS_MFD = {"Address": TARGET, "Comparison": EQUAL, "Value": "1"}
# 1 = panning is on. The G1000 doesn't publish this, so the PAN and RNG dials count their presses,
# separately for each screen because each has its own map pointer.
PANNING = (("X:G1000PANPFD", IS_PFD), ("X:G1000PANMFD", IS_MFD))
# 1 = the Baro dial last turned STD BARO on. The G1000 doesn't publish this either, so it only counts
# while the setting really is 29.92 inHg; that way the dial's label corrects itself.
STD_BARO = "X:G1000STDBARO"
BARO_SETTING = "(A:KOHLSMAN SETTING HG, inHg)"
STD_SHOWING = ({"Address": STD_BARO, "Comparison": EQUAL, "Value": "1"},
               {"Address": BARO_SETTING, "Comparison": GREATER, "Value": "29.915"},
               {"Address": BARO_SETTING, "Comparison": LESS, "Value": "29.925"})
STD_NOT_SHOWING = ({"Address": STD_BARO, "Comparison": NOT_EQUAL, "Value": "1"},
                   {"Address": BARO_SETTING, "Comparison": LESS_EQUAL, "Value": "29.915"},
                   {"Address": BARO_SETTING, "Comparison": GREATER_EQUAL, "Value": "29.925"})
HOLD_MS = 800  # holding the PAN dial this long corrects the colour without pressing the G1000's


# ---------- colour rules ----------
def color_if(color, *conditions):
    """A PilotsDeck rule that recolours an element while every condition is true."""
    m = copy.deepcopy(SHOW_IF["1"]["Manipulators"]["0"])
    m.update(ManipulatorType=1, Color=color,  # 1 = colour
             Conditions={str(i): dict(c) for i, c in enumerate(conditions)})
    return m

def remember(a):
    """Keep the PFD/MFD, panning and STD settings alive on a page that doesn't otherwise use them all.

    PilotsDeck forgets an X: variable about a minute after the last page using it is left. This adds
    a rule that mentions them but never comes true, so nothing changes on screen.
    """
    e = store(a)["DisplayElements"]["0"]
    never = [{"Address": v, "Comparison": EQUAL, "Value": "never"}
             for v in (TARGET, STD_BARO, *(p for p, _ in PANNING))]
    rules = e.setdefault("Manipulators", {})
    rules[str(max(map(int, rules), default=-1) + 1)] = color_if(e["Color"], *never)
    return a

def remember_page(keys, dials):
    remember(dials["0,0"])
    return keys, dials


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

def record_pan(a, holds=(0,)):
    """Make a dial push that toggles panning on the G1000 also toggle our record of it (PANNING).

    PilotsDeck runs just the entries with the longest hold time reached, so entries with a hold time
    change only the record: the push itself isn't sent.
    """
    toggle = cmds(src("L2BC", "Encoder", "1,0"))["TOUCH_TAP"]["0"]  # toggles an X: variable between 0 and 1
    push = cmds(a)["DIAL_UP"]
    for hold in holds:
        for address, screen in PANNING:
            t = copy.deepcopy(toggle)
            t.update(Address=address, Name="Fix Pan Colour" if hold else "Record Pan On/Off",
                     DeckCommandType=3, TimeAfterLastDown=hold, Conditions={"0": dict(screen)})  # 3 = dial up
            push[str(len(push))] = t

def rng():
    # Clockwise = larger range, as on the real knob (the original was reversed).
    a = src("L2BC", "Encoder", "2,0")
    one_command(a, "DIAL_LEFT", 0, Address="H:AS1000_MFD_RANGE_DEC", Name="Range Dec")
    one_command(a, "DIAL_RIGHT", 0, Address="H:AS1000_MFD_RANGE_INC", Name="Range Inc")
    record_pan(a)  # pushing Range toggles panning too, as on the real knob
    set_elements(a, [text("RNG", 0), ring(60, 0, True)])
    return titled(a, "RNG", False)

def pan():
    # Text arrows replace Images/ArrowNoBorder.png, which PilotsDeck does not ship.
    a = src("L2BC", "Encoder", "1,0")
    # Clockwise = up (the original was reversed). Entry 0 of each slot is left/right, entry 1 is up/down.
    left, right = cmds(a)["DIAL_LEFT"]["1"], cmds(a)["DIAL_RIGHT"]["1"]
    left.update(Address="H:AS1000_MFD_JOYSTICK_DOWN", Name="Down")
    right.update(Address="H:AS1000_MFD_JOYSTICK_UP", Name="Up")
    record_pan(a, holds=(0, HOLD_MS))  # a long hold corrects the colour only
    label = text("PAN", 0)
    label["Manipulators"] = {str(i): color_if(GREEN, screen, {"Address": address, "Comparison": EQUAL, "Value": "1"})
                             for i, (address, screen) in enumerate(PANNING)}
    items = [label]
    for source, parts in (("1", (("\u25C4", -50, 0), ("\u25BA", 50, 0))),
                          ("2", (("\u25B2", 0, -32), ("\u25BC", 0, 32)))):
        for glyph, x, y in parts:
            e = text(glyph, x, y, color=GREEN)
            e["FontName"] = "Arial"
            e["Manipulators"] = copy.deepcopy(SHOW_IF[source]["Manipulators"])
            items.append(e)
    set_elements(a, items)
    return titled(a, "PAN", False)

def g1000_baro(a):
    """Make a Baro dial work like the G1000's own knob, with STD BARO on the push.

    Push: the G1000 has no single command for toggling STD, so press its PFD softkeys: 4 = PFD Opt,
    10 = STD Baro. That also restores the previous setting when STD is turned off. STD Baro closes the
    menu itself, so don't add a Back (11): on the main menu that key is Nearest. It relies on the PFD
    showing its main softkey menu; if not, other softkeys get pressed instead.
    Turn: the G1000's knob commands cancel STD, which the simulator-wide KOHLSMAN ones don't.
    """
    def record(slot, value, any_rule=False, rules=()):
        """Write STD_BARO, using the slot's first command as the pattern."""
        c = copy.deepcopy(cmds(a)["TOUCH_TAP"]["0"])  # writes an X: variable
        c.update(Address=STD_BARO, Name=f"Record STD {'On' if value == '1' else 'Off'}", WriteValue=value,
                 ResetValue="", AnyCondition=any_rule, DeckCommandType=cmds(a)[slot]["0"]["DeckCommandType"],
                 Conditions={str(i): dict(r) for i, r in enumerate(rules)})
        cmds(a)[slot][str(len(cmds(a)[slot]))] = c

    template = cmds(a)["DIAL_UP"]["0"]
    template.update(CommandType=8, WriteValue="", Conditions={})  # 8 = H: event
    cmds(a)["DIAL_UP"] = {str(i): template | {"Address": f"H:AS1000_PFD_SOFTKEYS_{key}", "Name": name}
                          for i, (key, name) in enumerate(((4, "PFD Opt"), (10, "STD Baro")))}
    # Record the opposite of what is showing. PilotsDeck checks both rules before running anything.
    record("DIAL_UP", "0", rules=STD_SHOWING)
    record("DIAL_UP", "1", any_rule=True, rules=STD_NOT_SHOWING)
    for slot, step in (("DIAL_LEFT", "DEC"), ("DIAL_RIGHT", "INC")):
        cmds(a)[slot]["0"].update(Address=f"H:AS1000_PFD_BARO_{step}", CommandType=8, WriteValue="")
        record(slot, "0")

    # "STD" goes in front of the BARO label, which stays put to leave room for the true pressure beside it.
    items = store(a)["DisplayElements"]
    std = copy.deepcopy(items["0"])
    std.update(Text="STD", Name="STD Prefix", Position=[-71, items["0"]["Position"][1]])
    std["Manipulators"] = copy.deepcopy(SHOW_IF["1"]["Manipulators"])
    std["Manipulators"]["0"]["Conditions"] = {str(i): dict(r) for i, r in enumerate(STD_SHOWING)}
    items[str(len(items))] = std
    return a

def autopilot():
    keys, dials = autopilot_page()
    g1000_baro(dials["3,0"])
    return keys, dials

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
     {"0,0": page_key("FPL", "Flight Plan"), "1,0": page_key("NAV\nCOM", "Nav / Comms"),
      "2,0": page_key("RNG\nCRS", "Range / CRS"), "3,0": page_key("AP", "Autopilot"),
      "0,1": remember(target_key()), "3,1": exit_key(LABEL)}, {}),
    ("Flight Plan",
     {"0,0": home_key("FPL"), "0,1": remember(target_key()), "1,0": bezel("1,0", "DIRECT"), "2,0": bezel("2,0", "FPL"), "3,0": bezel("3,0", "CLR"),
             "1,1": bezel("1,1", "MENU"), "2,1": bezel("2,1", "PROC"), "3,1": bezel("3,1", "ENT")},
     {"0,0": fms("OUTER"), "1,0": fms("INNER"), "2,0": rng(), "3,0": pan()}),
    ("Nav / Comms", *remember_page(*radio_page())),
    ("Range / CRS", {"0,0": home_key("RNG/CRS"), "0,1": target_key()},
     {"0,0": rng(), "1,0": pan(), "2,0": crs(), "3,0": g1000_baro(baro_dial())}),
    ("Autopilot", *remember_page(*autopilot())),
]
