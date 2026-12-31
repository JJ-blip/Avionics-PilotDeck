"""Parts shared by every device: source controls, drawing, common pages and packaging."""
import base64, copy, io, json, uuid, zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "source" / "B7E7F78C-3360-4144-A9E2-9C20633B2277.sdProfile"
# The original's fonts are not installed; these ship with Windows.
FONTS = {"Alte DIN 1451 Mittelschrift": "Bahnschrift",
         "Alte DIN 1451 Mittelschrift gep": "Bahnschrift",
         "Digital-7 Mono": "Consolas"}
GREEN, SILVER, DIM = "#00FF40", "Silver", "#555555"  # DIM = not selected
LESS, LESS_EQUAL, GREATER, GREATER_EQUAL, EQUAL, NOT_EQUAL = range(6)  # PilotsDeck comparison codes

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

# ---------- commands ----------
KEY_UP, DIAL_UP, DIAL_LEFT, DIAL_RIGHT, TOUCH_TAP = 1, 3, 4, 5, 6  # PilotsDeck's DeckCommandType codes
SLOTS = {KEY_UP: "KEY_UP", DIAL_UP: "DIAL_UP", DIAL_LEFT: "DIAL_LEFT", DIAL_RIGHT: "DIAL_RIGHT",
         TOUCH_TAP: "TOUCH_TAP"}
L_VAR, H_EVENT, CALCULATOR, X_VAR, K_EVENT = 3, 8, 9, 15, 16  # PilotsDeck's CommandType codes

def command(a, trigger, name, address, kind, *rules, value="", other="", hold=0):
    """Add a command that runs while every (address, comparison, value) rule is true.

    With `other`, it toggles between `value` and `other`. With `hold`, it needs a push of that many
    milliseconds, and then runs instead of the commands with a shorter hold.
    """
    c = copy.deepcopy(cmds(src("L2BC", "Encoder", "1,0"))["TOUCH_TAP"]["0"])
    c.update(Address=address, Name=name, CommandType=kind, WriteValue=value, ResetValue=other, DeckCommandType=trigger,
             TimeAfterLastDown=hold,
             Conditions={str(i): dict(zip(("Address", "Comparison", "Value"), rule)) for i, rule in enumerate(rules)})
    slot = cmds(a)[SLOTS[trigger]]
    slot[str(len(slot))] = c

# ---------- drawing parts ----------
_fms = store(src("L2BC", "Encoder", "3,0"))["DisplayElements"]
SHOW_IF = store(src("L2BC", "Encoder", "1,0"))["DisplayElements"]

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

def live_value(name, address, x, y=22, color="#ffffff", size=35, **value_format):
    """A number read from the simulator, in the original's display font."""
    e = src("QO8N", "Encoder", "1,0")["Settings"]["settingsStore"]["DisplayElements"]["1"]
    e.update(Name=name, ValueAddress=address, Position=[x, y], Color=color, FontSize=size, Manipulators={})
    e["ValueFormat"].update({"Digits": -1} | value_format)
    return e

def show_if(e, *conditions):
    """Show an element only while every (address, comparison, value) is true."""
    rule = copy.deepcopy(SHOW_IF["1"]["Manipulators"]["0"])
    rule["Conditions"] = {str(i): {"Address": a, "Comparison": c, "Value": v}
                          for i, (a, c, v) in enumerate(conditions)}
    e["Manipulators"] = {"0": rule}
    return e

def color_if(color, *conditions):
    """A PilotsDeck rule that recolours an element while every condition is true."""
    m = copy.deepcopy(SHOW_IF["1"]["Manipulators"]["0"])
    m.update(ManipulatorType=1, Color=color,  # 1 = colour
             Conditions={str(i): dict(c) for i, c in enumerate(conditions)})
    return m

def keep_alive(a, *variables):
    """Keep `X:` variables alive on a page that doesn't otherwise use them all.

    PilotsDeck forgets an X: variable about a minute after the last page using it is left. This adds
    a rule that mentions them but never comes true, so nothing changes on screen.
    """
    e = store(a)["DisplayElements"]["0"]
    never = [{"Address": v, "Comparison": EQUAL, "Value": "never"} for v in variables]
    rules = e.setdefault("Manipulators", {})
    rules[str(max(map(int, rules), default=-1) + 1)] = color_if(e["Color"], *never)
    return a

# ---------- dials ----------
def fms_elements(which):
    """An FMS dial's label, with the OUTER or INNER ring of the knob in green."""
    outer = which == "OUTER"
    return [text("FMS", 40), ring(90, 40, outer), ring(60, 40, not outer), text(which, -52, size=14.25)]

def blank_dial():
    a = src("L2BC", "Encoder", "2,0")
    for slot in cmds(a): cmds(a)[slot] = {}
    return a

def one_command(a, slot, index, **changes):
    c = cmds(a)[slot][str(index)]
    c["Conditions"] = {}
    c.update(changes)
    cmds(a)[slot] = {"0": c}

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

def ap_key(label, event, active):
    a = src("QO8N", "Keypad", "1,1")
    cmds(a)["KEY_UP"]["0"].update(Address=event, Name=f"Toggle {label}")
    outline, bar, caption = (store(a)["DisplayElements"][i] for i in ("0", "1", "3"))
    bar["Manipulators"]["0"]["Conditions"]["0"]["Address"] = active
    caption["Text"] = label
    set_elements(a, [outline, bar, caption])
    return titled(a, label, False)

def choice_key(title, variable, choices):
    """Switches an `X:` variable between 0 and 1. `choices` is two (name, rule); the green name is active."""
    a = framed("TARGET")
    toggle = copy.deepcopy(cmds(src("L2BC", "Encoder", "1,0"))["TOUCH_TAP"]["0"])
    toggle.update(Address=variable, Name=f"{title.replace('/', ' / ')} Toggle", DeckCommandType=1)  # 1 = key up
    cmds(a)["KEY_UP"] = {"0": toggle}
    items = [store(a)["DisplayElements"]["0"]]
    for (name, rule), y in zip(choices, (-26, 26)):
        for color in (DIM, GREEN):
            e = text(name, 0, y, size=26, color=color)
            e["Size"] = [144, 144]
            if color == GREEN: show_if(e, (rule["Address"], rule["Comparison"], rule["Value"]))
            items.append(e)
    set_elements(a, items)
    return titled(a, title, False)

def goto(title, page, png, show_title=True):
    """A "Go to Page" key. `page` is a page name in the same layout.

    "_page" and "_png" are placeholders: write_profile turns them into a page number and an image file.
    """
    return {"LinkedTitle": False, "Name": "Go to Page", "Settings": {}, "State": 0,
            "States": [{"FontFamily": "", "FontSize": 12, "FontStyle": "", "FontUnderline": False,
                        "OutlineThickness": 2, "ShowTitle": show_title,
                        "Title": title, "TitleAlignment": "middle", "TitleColor": "#ffffff"}],
            "UUID": "com.elgato.streamdeck.page.goto", "_page": page, "_png": png}

def png_bytes(image):
    b = io.BytesIO(); image.save(b, "PNG"); return b.getvalue()

def page_key(title, page):
    """A Home page key that opens another page."""
    im = Image.new("RGB", (144, 144), "black")
    ImageDraw.Draw(im).rounded_rectangle((8, 8, 135, 135), 18, fill="#17324D", outline="#5AA9E6", width=4)
    return goto(title, page, png_bytes(im))

def key_font(size):
    """Bahnschrift, or Pillow's built-in font (needs Pillow 10.1+) where it isn't installed, e.g. off Windows."""
    try:
        return ImageFont.truetype("bahnschrift.ttf", size)
    except OSError:
        return ImageFont.load_default(size)

def home_key(page_title):
    """Returns to Home, styled like the PFD/MFD key: where you are in green, HOME greyed."""
    im = Image.new("RGB", (144, 144), "black")
    d = ImageDraw.Draw(im)
    d.rectangle((7, 7, 136, 136), outline="gray", width=2)
    for words, y, color in ((page_title, 46, GREEN), ("HOME", 98, DIM)):
        size = 35
        while (font := key_font(size)).getlength(words) > 114:
            size -= 1
        d.text((72, y), words, font=font, fill=color, anchor="mm")
    return goto("HOME", "Home", png_bytes(im), show_title=False)

def xpdr_key(index):
    """One transponder digit, counted from the left (0-3); pressing the key steps that digit."""
    a = src("B6T8", "Keypad", f"{index},1")
    for e in store(a)["DisplayElements"].values():
        if "TRANSPONDER CODE" in (e.get("ValueAddress") or ""):
            # Show the squawk as a 4-character string and pick out one character, in place of
            # the original's RPN arithmetic (PilotsDeck has deprecated reading RPN).
            # Digits=4 restores leading zeros (squawk 0421 is read as 421). It only works on
            # numbers, so the "preferred type" must stay Number (1), not String (2).
            e["ValueAddress"] = "(A:TRANSPONDER CODE:1,Number)"
            e["ValueFormat"].update(TypePreferrence=1, Digits=4, DigitsTrailing=0, LimitDigits=True,
                                    SubIndex=index, SubLength=1)
    return a

# ---------- pages: keys and dials are "column,row", counted from 0 ----------
def radio_page(title="NAV/COM"):
    """NAV1, NAV2, COM1 and COM2 dials with transponder keys. Not device-specific."""
    return ({"0,0": home_key(title)} | {f"{i},1": xpdr_key(i) for i in range(4)},
            {f"{i},0": src("B6T8", "Encoder", f"{i},0") for i in range(4)})

def autopilot_page(title="AP"):
    """Altitude, heading, speed/VS and baro dials with autopilot mode keys. Not device-specific."""
    return ({"0,0": home_key(title), "1,0": src("EPGE", "Keypad", "1,1"),
                    "2,0": ap_key("FD", "TOGGLE_FLIGHT_DIRECTOR", "(A:AUTOPILOT FLIGHT DIRECTOR ACTIVE,Bool)"),
                    "3,0": src("QO8N", "Keypad", "1,1"), "0,1": src("QO8N", "Keypad", "2,1"),
                    "1,1": src("EPGE", "Keypad", "0,1"),
                    "2,1": ap_key("BC", "AP_BC_HOLD", "(A:AUTOPILOT BACKCOURSE HOLD,Bool)")},
            {f"{i},0": src("QO8N", "Encoder", f"{i},0") for i in range(4)})

def baro_dial(): return src("QO8N", "Encoder", "3,0")

def std_prefix(a, *rules):
    """Make a Baro dial read "STD BARO" while every (address, comparison, value) is true.

    BARO stays where it is, to leave room for the true pressure on its other side.
    """
    items = store(a)["DisplayElements"]
    std = copy.deepcopy(items["0"])
    std.update(Text="STD", Name="STD Prefix", Position=[-71, items["0"]["Position"][1]])
    items[str(len(items))] = show_if(std, *rules)
    return a

# ---------- output ----------
def swap_fonts(o):
    if isinstance(o, dict):
        if o.get("FontName") == "Digital-7 Mono":  # Consolas is wider, so shrink to fit 118.300
            o["FontSize"] = round(o["FontSize"] * 0.85, 1)
        for k, v in o.items():
            if k == "FontName" and v in FONTS: o[k] = FONTS[v]
            else: swap_fonts(v)
    elif isinstance(o, list):
        for v in o: swap_fonts(v)

def contents(path):
    """A profile's files, with images as pixels: PNG compression varies between PCs."""
    def value(name, data):
        if not name.endswith(".png"): return data
        im = Image.open(io.BytesIO(data)).convert("RGBA")
        return im.size, im.tobytes()
    with zipfile.ZipFile(path) as z: return {n: value(n, z.read(n)) for n in z.namelist()}

def write_profile(name, id_seed, pages):
    """Write dist/<name>.streamDeckProfile from (page name, keys, dials) entries.

    Page links ("_page") must be full page names here. Keep id_seed fixed: every id comes from it.
    """
    out = ROOT / "dist" / f"{name}.streamDeckProfile"
    out.parent.mkdir(exist_ok=True)
    ns = uuid.uuid5(uuid.NAMESPACE_URL, id_seed)
    def uid(key): return str(uuid.uuid5(ns, key))
    numbers = {p[0]: i for i, p in enumerate(pages, 1)}
    if len(numbers) < len(pages): raise ValueError("two pages have the same name")
    buffer = io.BytesIO()
    root = f"{uid('profile').upper()}.sdProfile"
    blank, ids = uid("page/default"), [uid(f"page/{p[0]}") for p in pages]
    manifest = {"Device": {"Model": "20GBD9901", "UUID": ""}, "Name": name,
                "Pages": {"Current": ids[0], "Default": blank, "Pages": ids}, "Version": "2.0"}
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
        def put(path, data):
            z.writestr(f"{root}/{path}", data if isinstance(data, bytes)
                       else json.dumps(data, separators=(",", ":"), ensure_ascii=False))
        z.writestr(f"{root}/", ""); put("manifest.json", manifest); put("Profiles/", b"")
        for page_id, (page, keys, dials) in zip([blank] + ids, [("", {}, {})] + pages):
            base = f"Profiles/{folder(page_id)}"
            put(f"{base}/", b""); put(f"{base}/Images/", b"")
            controllers = []
            for kind, actions in (("Keypad", keys), ("Encoder", dials)):
                actions = copy.deepcopy(actions)
                swap_fonts(actions)
                for pos, a in actions.items():
                    a["ActionID"] = uid(f"{page}/{kind}/{pos}")
                    if "_page" in a: a["Settings"]["PageIndex"] = numbers[a.pop("_page")]
                    if "_png" in a:
                        # One file per key: on import Stream Deck gives a shared file to only one key.
                        image = f"Images/{kind.upper()}{pos.replace(',', '')}.png"
                        put(f"{base}/{image}", a.pop("_png"))
                        a["States"][0]["Image"] = image
                controllers.append({"Actions": actions, "Type": kind})
            put(f"{base}/manifest.json", {"Controllers": controllers, "Icon": "", "Name": page})
    if out.exists() and contents(out) == contents(buffer):
        print("Unchanged:", out.name)  # leave the file alone so Git shows no false change
        return
    out.write_bytes(buffer.getvalue())
    print("Wrote:", out.name)
