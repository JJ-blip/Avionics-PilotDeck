"""TBM 930: its two G3000 touchscreen controllers (GTCs), autopilot and radios. See NOTES.md."""
import copy
from common import (CALCULATOR, DIAL_LEFT, DIAL_RIGHT, DIAL_UP, EQUAL, GREEN, H_EVENT, KEY_UP, NOT_EQUAL, X_VAR,
                    ap_key, autopilot_page, baro_dial, blank_dial, choice_key, cmds, color_if, command, fms_elements, framed,
                    keep_alive, page_key, radio_page, ring, set_elements, show_if, std_prefix, store,
                    text, titled)

LABEL = "TBM"
# PilotsDeck variable shared by every page: 1 = GTC 2, anything else (including unset) = GTC 1, the left one.
GTC = "X:TBMGTC"
IS_GTC1 = {"Address": GTC, "Comparison": NOT_EQUAL, "Value": "1"}
IS_GTC2 = {"Address": GTC, "Comparison": EQUAL, "Value": "1"}
# The button last pressed on each GTC, which decides what its knobs do: 0 = not known yet, or its number below.
# The G3000 doesn't publish this, so it only follows the deck's own keys.
MODES = {1: "X:TBMGTC1MODE", 2: "X:TBMGTC2MODE"}
UNKNOWN, PFD, MFD, NAV_COM = range(4)
HOLD_MS = 800  # as long as the real knob needs for its press-and-hold

# ---------- commands ----------
def gtc(a, trigger, name, control, hold=0, unless=None):
    """Send a GTC knob or button, on the GTC chosen by the GTC key, but not in the mode `unless`."""
    for number, rule in ((1, IS_GTC1), (2, IS_GTC2)):
        command(a, trigger, f"GTC {number} {name}", f"H:AS3000_TSC_Horizontal_{number}_{control}", H_EVENT,
                tuple(rule.values()), *([(MODES[number], NOT_EQUAL, str(unless))] if unless else []), hold=hold)

def by_mode(comparison, mode, make):
    """Elements that show only while the chosen GTC's mode compares true. `make` returns a new element each time."""
    return [show_if(make(), tuple(rule.values()), (MODES[number], comparison, str(mode)))
            for number, rule in ((1, IS_GTC1), (2, IS_GTC2))]

def mode_labels(x, *labels):
    """What a knob does in each mode, inside its ring: labels in the order UNKNOWN, PFD, MFD, NAV_COM."""
    return [e for mode, words in enumerate(labels)
            for e in by_mode(EQUAL, mode, lambda: text(words, x, size=18 if len(words) < 4 else 14.25))]

# ---------- dials ----------
def add_in_mode(a, other, mode):
    """Give dial `a` everything that dial `other` shows and does, only while the chosen GTC is in `mode`."""
    items = store(a)["DisplayElements"]
    for number, rule in ((1, IS_GTC1), (2, IS_GTC2)):
        rules = [rule, {"Address": MODES[number], "Comparison": EQUAL, "Value": str(mode)}]
        def restrict(conditions):
            for r in rules: conditions[str(len(conditions))] = dict(r)
        for name, slot in cmds(other).items():
            for c in copy.deepcopy(list(slot.values())):
                restrict(c["Conditions"])
                cmds(a)[name][str(len(cmds(a)[name]))] = c
        for e in copy.deepcopy(list(store(other)["DisplayElements"].values())):
            # An element's last visibility rule (type 6) wins, so extend one it already has instead of adding another.
            visible = [m for m in e["Manipulators"].values() if m["ManipulatorType"] == 6]
            if visible: restrict(visible[0]["Conditions"])
            else:
                e["Manipulators"][str(len(e["Manipulators"]))] = show_if({}, *(tuple(r.values()) for r in rules))["Manipulators"]["0"]
            items[str(len(items))] = e

def upper_knob(which):
    """The GTC's upper knob, outer or inner ring. Either dial's push is the knob's push; hold for its long push.

    In NAV/COM the two become the Radios page's COM1 and COM2 dials, so tuning works the same in both places.
    """
    a = blank_dial()
    size = "Large" if which == "OUTER" else "Small"
    gtc(a, DIAL_LEFT, f"Upper {which} Left", f"TopKnob_{size}_DEC", unless=NAV_COM)
    gtc(a, DIAL_RIGHT, f"Upper {which} Right", f"TopKnob_{size}_INC", unless=NAV_COM)
    gtc(a, DIAL_UP, "Upper Push", "TopKnob_Push", unless=NAV_COM)
    gtc(a, DIAL_UP, "Upper Hold", "TopKnob_Push_Long", hold=HOLD_MS, unless=NAV_COM)
    label, *rings, name = fms_elements(which)
    x = name["Position"][0]
    side = lambda words, y: lambda: text(words, x, y, size=14.25)
    set_elements(a, [e for r in rings for e in by_mode(NOT_EQUAL, NAV_COM, lambda: copy.deepcopy(r))]
                 + mode_labels(label["Position"][0], "GTC", "CRS", "PANE")
                 + by_mode(NOT_EQUAL, NAV_COM, side("UPPER", -11)) + by_mode(NOT_EQUAL, NAV_COM, side(which, 11)))
    radios = radio_page()[1]
    add_in_mode(a, radios["2,0" if which == "OUTER" else "3,0"], NAV_COM)
    return titled(a, f"GTC UPPER {which}", False)

def lower_knob():
    """The GTC's lower knob: map range, or COM volume in NAV/COM."""
    a = blank_dial()
    gtc(a, DIAL_LEFT, "Lower Left", "BottomKnob_Small_DEC")
    gtc(a, DIAL_RIGHT, "Lower Right", "BottomKnob_Small_INC")
    gtc(a, DIAL_UP, "Lower Push", "BottomKnob_Push")
    set_elements(a, [ring(60, 40, True), *mode_labels(40, "RNG", "RNG", "RNG", "VOL"), text("LOWER", -52, size=14.25)])
    return titled(a, "GTC LOWER", False)

def baro():
    """The shared Baro dial, setting the G3000 and the standby altimeter together and showing both.

    The standby figure takes the place of the actual sea-level pressure (purple) on the other aircraft's dials.
    """
    std = "L:XMLVAR_Baro1_ForcedToSTD"
    a = std_prefix(baro_dial(), (std, EQUAL, "1"))
    # Turning sets the PFD (altimeter 1) and the standby (altimeter 2) to the same pressure, in steps of the unit the
    # dial shows. The target is kept in an L: variable, because altimeter readings lag behind and fast turns would lose
    # clicks; it starts again from the PFD after a second without turning. In STD it starts from the QNH the G3000 has
    # saved, not 29.92: the G3000 stays in STD and takes the new setting as the QNH to return to. Pressures are in the
    # simulator's own unit, sixteenths of a hPa, so 0.01 inHg is 5.41822.
    for trigger, slot, word, sign in ((DIAL_LEFT, "DIAL_LEFT", "Down", "-"), (DIAL_RIGHT, "DIAL_RIGHT", "Up", "+")):
        cmds(a)[slot] = {}
        command(a, trigger, "Baro Start",
                "(E:SIMULATION TIME, second) (L:TBMDeckBaroTime) - abs 1 > if{ "
                "(L:XMLVAR_Baro1_SavedPressure) (A:KOHLSMAN SETTING MB:1, Millibars) 16 * "
                "(L:XMLVAR_Baro1_ForcedToSTD) ? (>L:TBMDeckBaro) }", CALCULATOR)
        for unit, mode, step in (("inHg", "0", "5.41822"), ("hPa", "1", "16")):
            command(a, trigger, f"Baro {word} {unit}",
                    "(E:SIMULATION TIME, second) (>L:TBMDeckBaroTime) "
                    f"(L:TBMDeckBaro) {step} / near 1 {sign} {step} * (>L:TBMDeckBaro)",
                    CALCULATOR, ("X:BAROMODE", EQUAL, mode))
        command(a, trigger, "Set PFD and Standby",
                "1 (L:TBMDeckBaro) near (>K:2:KOHLSMAN_SET) 2 (L:TBMDeckBaro) near (>K:2:KOHLSMAN_SET)", CALCULATOR)
    # Pushing puts only the PFD in STD; the standby keeps the QNH.
    for c in cmds(a)["DIAL_UP"].values(): c["Address"] += ":1"
    # The standby is altimeter 2. Always in inHg, as it shows in the cockpit.
    standby = store(a)["DisplayElements"]["4"]
    standby.update(Name="Standby", Color="#ffffff", ValueAddress="(A:KOHLSMAN SETTING HG:2, inHg)")
    return a

# ---------- keys ----------
def button(title, number):
    """One of the three buttons under the GTC screen, which choose what it controls; green once pressed."""
    a = framed(title)
    cmds(a)["KEY_UP"] = {}
    gtc(a, KEY_UP, title, f"SoftKey_{number}")
    lit = {}
    for unit, rule in ((1, IS_GTC1), (2, IS_GTC2)):
        command(a, KEY_UP, f"Record GTC {unit} {title}", MODES[unit], X_VAR, tuple(rule.values()), value=str(number))
        lit[str(len(lit))] = color_if(GREEN, rule, {"Address": MODES[unit], "Comparison": EQUAL, "Value": str(number)})
    store(a)["DisplayElements"]["1"]["Manipulators"] = lit  # 1 = the title
    return a

def gtc_key(): return choice_key("GTC 1/2", GTC, (("GTC 1", IS_GTC1), ("GTC 2", IS_GTC2)))

# ---------- pages ----------
def remember_page(keys, dials):
    """Keep the GTC choice and modes alive on a page that doesn't use them."""
    keep_alive(dials["0,0"], GTC, *MODES.values())
    return keys, dials

def autopilot():
    keys, dials = autopilot_page()
    return keys | {"3,1": ap_key("YD", "YAW_DAMPER_TOGGLE", "(A:AUTOPILOT YAW DAMPER,Bool)")}, dials | {"3,0": baro()}

# ---------- layout: keys and dials are "column,row", counted from 0 ----------
PAGES = [
    ("Home",
     {"0,0": page_key("AP", "Autopilot"), "1,0": page_key("RADIO", "Radios"),
      "0,1": gtc_key(), "1,1": button("PFD", PFD), "2,1": button("MFD", MFD), "3,1": button("NAV/COM", NAV_COM)},
     {"0,0": upper_knob("OUTER"), "1,0": upper_knob("INNER"), "2,0": lower_knob(), "3,0": baro()}),
    ("Autopilot", *remember_page(*autopilot())),
    ("Radios", *remember_page(*radio_page("RADIO"))),
]
