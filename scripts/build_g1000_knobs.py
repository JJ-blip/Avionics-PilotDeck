"""Builds "G1000 Knobs.streamDeckProfile" from the GenericProfileByTorontoWill profile.

The source profile is only read, never changed. Edit PAGES below and run:
    python scripts/build_g1000_knobs.py
"""
import base64, copy, io, json, uuid, zipfile
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "source" / "B7E7F78C-3360-4144-A9E2-9C20633B2277.sdProfile"
OUT = ROOT / "dist" / "G1000 Knobs.streamDeckProfile"
NAME = "G1000 Knobs"
NS = uuid.uuid5(uuid.NAMESPACE_URL, "g1000-knobs-profile")
# The original's fonts are not installed; these ship with Windows.
FONTS = {"Alte DIN 1451 Mittelschrift": "Bahnschrift",
         "Alte DIN 1451 Mittelschrift gep": "Bahnschrift",
         "Digital-7 Mono": "Consolas"}
GREEN, SILVER = "#00FF40", "Silver"
# PilotsDeck variable shared by every page: 1 = MFD, anything else (including unset) = PFD.
TARGET = "X:G1000TARGET"
EQUAL, NOT_EQUAL = 4, 5
IS_PFD = {"Address": TARGET, "Comparison": NOT_EQUAL, "Value": "1"}
IS_MFD = {"Address": TARGET, "Comparison": EQUAL, "Value": "1"}


def uid(key): return str(uuid.uuid5(NS, key))

def folder(u):
    """Stream Deck's folder name for a page id."""
    s = base64.b32hexencode(uuid.UUID(u).bytes).decode().rstrip("=")
    return s.replace("V", "W").replace("U", "V") + "Z"

# ---------- source controls ----------
SOURCE = {}
for f in (SRC / "Profiles").glob("*/manifest.json"):
    SOURCE[f.parent.name[:4]] = {c["Type"]: c.get("Actions") or {}
                                 for c in json.loads(f.read_text("utf-8"))["Controllers"]}

def src(page, kind, pos): return copy.deepcopy(SOURCE[page][kind][pos])
def store(a): return a["Settings"]["settingsStore"]
def cmds(a): return store(a)["ActionCommands"]
def set_elements(a, items): store(a)["DisplayElements"] = {str(i): e for i, e in enumerate(items)}

def titled(a, title, show):
    a["States"][0].update(Title=title, ShowTitle=show)
    return a

# ---------- drawing parts ----------
_fms = store(src("L2BC", "Encoder", "3,0"))["DisplayElements"]
_cond = store(src("L2BC", "Encoder", "1,0"))["DisplayElements"]

def text(label, x, y=0, size=18, color="#ffffff"):
    e = copy.deepcopy(_fms["0"])
    e.update(Text=label, Name=label, Position=[x, y], FontSize=size, Color=color)
    return e

def ring(diameter, x, on):
    # Ring positions count double compared with text positions in this profile.
    e = copy.deepcopy(_fms["1"])
    e.update(Name=f"Ring {diameter}", Position=[2 * x, 0], Size=[diameter, diameter],
             Color=GREEN if on else SILVER, LineSize=4 if on else 2)
    return e

# ---------- dials ----------
def one_command(a, slot, index, **changes):
    c = cmds(a)[slot][str(index)]
    c["Conditions"] = {}
    c.update(changes)
    cmds(a)[slot] = {"0": c}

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
            e["Manipulators"] = copy.deepcopy(_cond[source]["Manipulators"])
            items.append(e)
    set_elements(a, items)
    return titled(a, "PAN", False)

# ---------- keys ----------
def framed(title, size=20):
    """An outlined key with a text label, from the original AP key."""
    a = src("EPGE", "Keypad", "1,1")
    frame = store(a)["DisplayElements"]["0"]
    frame.update(Position=[0, 0], Size=[130, 130])
    label = text(title, 0, size=size)
    label["Size"] = [144, 144]
    set_elements(a, [frame, label])
    return titled(a, title, False)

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
        for color in ("#555555", GREEN):
            e = text(name, 0, y, size=26, color=color)
            e["Size"] = [144, 144]
            if color == GREEN:
                e["Manipulators"] = copy.deepcopy(_cond["1"]["Manipulators"])
                e["Manipulators"]["0"]["Conditions"] = {"0": dict(rule)}
            items.append(e)
    set_elements(a, items)
    return titled(a, "PFD/MFD", False)

def ap_key(label, event, active):
    a = src("QO8N", "Keypad", "1,1")
    cmds(a)["KEY_UP"]["0"].update(Address=event, Name=f"Toggle {label}")
    outline, bar, caption = (store(a)["DisplayElements"][i] for i in ("0", "1", "3"))
    bar["Manipulators"]["0"]["Conditions"]["0"]["Address"] = active
    caption["Text"] = label
    set_elements(a, [outline, bar, caption])
    return titled(a, label, False)

def goto(title, index, image):
    return {"LinkedTitle": False, "Name": "Go to Page", "Settings": {"PageIndex": index}, "State": 0,
            "States": [{"FontFamily": "", "FontSize": 12, "FontStyle": "", "FontUnderline": False,
                        "Image": f"Images/{image}.png", "OutlineThickness": 2, "ShowTitle": True,
                        "Title": title, "TitleAlignment": "middle", "TitleColor": "#ffffff"}],
            "UUID": "com.elgato.streamdeck.page.goto"}

def tile(fill, edge):
    im = Image.new("RGB", (144, 144), "black")
    ImageDraw.Draw(im).rounded_rectangle((8, 8, 135, 135), 18, fill=fill, outline=edge, width=4)
    b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()

IMAGES = {"NAVTILE": tile("#17324D", "#5AA9E6"), "HOMETILE": tile("#333333", "#BBBBBB")}

# ---------- layout: keys and dials are "column,row", counted from 0 ----------
HOME = {"0,0": goto("HOME", 1, "HOMETILE")}
PAGES = [
    ("Home",
     {"0,0": goto("FPL", 2, "NAVTILE"), "1,0": goto("NAV\nCOM", 3, "NAVTILE"),
      "2,0": goto("RNG\nCRS", 4, "NAVTILE"), "3,0": goto("AP", 5, "NAVTILE"),
      "0,1": target_key()}, {}),
    ("Flight Plan",
     HOME | {"0,1": target_key(), "1,0": bezel("1,0", "DIRECT"), "2,0": bezel("2,0", "FPL"), "3,0": bezel("3,0", "CLR"),
             "1,1": bezel("1,1", "MENU"), "2,1": bezel("2,1", "PROC"), "3,1": bezel("3,1", "ENT")},
     {"0,0": fms("OUTER"), "1,0": fms("INNER"), "2,0": rng(), "3,0": pan()}),
    ("Nav / Comms",
     HOME | {f"{i},1": src("B6T8", "Keypad", f"{i},1") for i in range(4)},
     {f"{i},0": src("B6T8", "Encoder", f"{i},0") for i in range(4)}),
    ("Range / CRS", HOME | {"0,1": target_key()},
     {"0,0": rng(), "1,0": crs(), "2,0": src("QO8N", "Encoder", "3,0"), "3,0": pan()}),
    ("Autopilot",
     HOME | {"1,0": src("EPGE", "Keypad", "1,1"),
             "2,0": ap_key("FD", "TOGGLE_FLIGHT_DIRECTOR", "(A:AUTOPILOT FLIGHT DIRECTOR ACTIVE,Bool)"),
             "3,0": src("QO8N", "Keypad", "1,1"), "0,1": src("QO8N", "Keypad", "2,1"),
             "1,1": src("EPGE", "Keypad", "0,1"),
             "2,1": ap_key("BC", "AP_BC_HOLD", "(A:AUTOPILOT BACKCOURSE HOLD,Bool)")},
     {f"{i},0": src("QO8N", "Encoder", f"{i},0") for i in range(4)}),
]

# ---------- output ----------
def route(action):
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

def swap_fonts(o):
    if isinstance(o, dict):
        if o.get("FontName") == "Digital-7 Mono":  # Consolas is wider, so shrink to fit 118.300
            o["FontSize"] = round(o["FontSize"] * 0.85, 1)
        for k, v in o.items():
            if k == "FontName" and v in FONTS: o[k] = FONTS[v]
            else: swap_fonts(v)
    elif isinstance(o, list):
        for v in o: swap_fonts(v)

def main():
    OUT.parent.mkdir(exist_ok=True)
    root = f"{uid('profile').upper()}.sdProfile"
    blank, ids = uid("page/default"), [uid(f"page/{p[0]}") for p in PAGES]
    manifest = {"Device": {"Model": "20GBD9901", "UUID": ""}, "Name": NAME,
                "Pages": {"Current": ids[0], "Default": blank, "Pages": ids}, "Version": "2.0"}
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        def put(path, data):
            z.writestr(f"{root}/{path}", data if isinstance(data, bytes)
                       else json.dumps(data, separators=(",", ":"), ensure_ascii=False))
        z.writestr(f"{root}/", ""); put("manifest.json", manifest); put("Profiles/", b"")
        for page_id, (name, keys, dials) in zip([blank] + ids, [("", {}, {})] + PAGES):
            base = f"Profiles/{folder(page_id)}"
            put(f"{base}/", b""); put(f"{base}/Images/", b"")
            controllers = []
            for kind, actions in (("Keypad", keys), ("Encoder", dials)):
                actions = copy.deepcopy(actions)
                swap_fonts(actions)
                for pos, a in actions.items():
                    a["ActionID"] = uid(f"{name}/{kind}/{pos}")
                    route(a)
                controllers.append({"Actions": actions, "Type": kind})
            put(f"{base}/manifest.json", {"Controllers": controllers, "Icon": "", "Name": name})
            used = json.dumps(keys)
            for image, png in IMAGES.items():
                if image in used: put(f"{base}/Images/{image}.png", png)
    print("Wrote", OUT)

if __name__ == "__main__":
    main()
