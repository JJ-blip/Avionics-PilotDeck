"""HpH Twin Shark glider: the front seat's LX flight computer and S8 variometer. See NOTES.md."""
from common import (DIAL_DOWN, DIAL_LEFT, DIAL_RIGHT, DIAL_UP, DIM, EQUAL, GREEN, H_EVENT, K_EVENT, KEY_DOWN, KEY_UP,
                    NOT_EQUAL, TOUCH_TAP, add_command, blank_dial, cmds, framed, home_key, live_value, set_elements,
                    show_if, store, text, titled)

LABEL = "Twin Shark"
LX, S8 = "GSI_LX9050_TS", "GSI_S8"  # front seat; the LX9050 in the name is right, whatever the faceplate says
LX_MODE = f"L:{LX}_MODE"
MODES = {"0": "APT", "1": "WPT", "2": "TSK", "3": "STAT", "4": "SETUP", "5": "INFO", "6": "NEAR"}
SETUP = "4"
# What the softkeys do in Setup, the one mode where that never varies.
SETUP_KEYS = {1: "BACK", 4: "OPEN", 5: "-", 6: "UP", 7: "DOWN", 8: "+"}

# ---------- commands ----------
def turn(a, knob, name):
    add_command(a, DIAL_LEFT, H_EVENT, f"H:{knob}_DEC", f"{name} -")
    add_command(a, DIAL_RIGHT, H_EVENT, f"H:{knob}_INC", f"{name} +")

def hold(a, down, up, control, name):
    """Press on the way down and release on the way up, so holding works as it does in the cockpit."""
    add_command(a, down, H_EVENT, f"H:{control}_PUSH", f"{name} Push")
    add_command(a, up, H_EVENT, f"H:{control}_RELEASE", f"{name} Release")

# ---------- dials ----------
def dial(title, knob, *elements):
    a = blank_dial()
    turn(a, knob, title)
    set_elements(a, list(elements) or [text(title, 0, size=22)])
    return titled(a, title, False)

def lx_zoom():
    # Right = zoom in, as on the LX's own knob: in its menus the same turn raises a value.
    return dial("LX ZOOM", f"{LX}_KNOB_ZOOM", text("ZOOM", 0, -12, size=22), text("OUT        IN", 0, 22, size=14))

def lx_mode():
    mode = live_value("LX Mode", LX_MODE, 0, 20, GREEN, size=22, Round=0, Mappings=MODES)
    mode["FontName"] = "Bahnschrift"
    return dial("LX MODE", f"{LX}_KNOB_MODE", text("MODE", 0, -20, size=18), mode)

def lx_page(): return dial("LX PAGE", f"{LX}_KNOB_PAGE", text("PAGE", 0, size=22))

def s8_selector():
    """Push opens the S8's Quick menu, then selects; tap is ESC. Shows MacCready, the usual reason to use it."""
    mc = live_value("MacCready", f"L:{S8}_MC_MS", 40, -4, GREEN, size=28, Digits=1, Round=1, DigitsTrailing=1)
    a = dial("S8 SEL", f"{S8}_KNOB_SEL", text("S8 SEL", -50, -26, size=14), text("MC", -50, 2, size=18), mc,
             text("PUSH OK   TAP ESC", 0, 34, size=12, color="Silver"))
    hold(a, DIAL_DOWN, DIAL_UP, f"{S8}_KNOB_SEL", "S8 Selector")
    # A tap has no release, so use the aircraft's simulator event for ESC, which is a whole short press.
    add_command(a, TOUCH_TAP, K_EVENT, "NAV4_VOLUME_INC", "S8 ESC")
    return a

def s8_volume():
    a = dial("S8 VOL", f"{S8}_KNOB_VOL")
    hold(a, DIAL_DOWN, DIAL_UP, f"{S8}_KNOB_VOL", "S8 Volume")
    return a

def lx_volume(): return dial("LX VOL", f"{LX}_KNOB_VOL")

# ---------- keys ----------
def softkey(number):
    """An LX button, in the same place as on the LX. In Setup it also shows what the button does."""
    a = framed(f"LX {number}")
    cmds(a)["KEY_UP"] = {}
    hold(a, KEY_DOWN, KEY_UP, f"{LX}_BTN_{number}", f"LX Button {number}")
    items = [store(a)["DisplayElements"]["0"], text(str(number), 0, -24, size=28),
             show_if(text("LX", 0, 28, size=20, color=DIM), (LX_MODE, NOT_EQUAL, SETUP))]
    if number in SETUP_KEYS:
        items.append(show_if(text(SETUP_KEYS[number], 0, 28, size=20, color=GREEN), (LX_MODE, EQUAL, SETUP)))
    for e in items[1:]: e["Size"] = [144, 144]
    set_elements(a, items)
    return a

def s8_button(name):
    a = framed(name)
    cmds(a)["KEY_UP"] = {}
    hold(a, KEY_DOWN, KEY_UP, f"{S8}_BTN_{name}", f"S8 {name.title()}")
    return a

# ---------- layout: keys and dials are "column,row", counted from 0 ----------
# Home uses all eight keys, so there is no key to the S8 page: swipe the touch strip.
PAGES = [
    ("Home", {f"{(n - 1) % 4},{(n - 1) // 4}": softkey(n) for n in range(1, 9)},
     {"0,0": s8_selector(), "1,0": lx_zoom(), "2,0": lx_mode(), "3,0": lx_page()}),
    ("S8", {"0,0": home_key("S8"), "1,0": s8_button("MODE"), "2,0": s8_button("ESC"), "3,0": s8_button("ENTER")},
     {"0,0": s8_selector(), "1,0": s8_volume(), "2,0": lx_volume()}),
]
