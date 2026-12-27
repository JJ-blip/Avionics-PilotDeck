"""Parts shared by every device: source controls, drawing, common pages and packaging."""
import base64, copy, io, json, uuid, zipfile
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "source" / "B7E7F78C-3360-4144-A9E2-9C20633B2277.sdProfile"
# The original's fonts are not installed; these ship with Windows.
FONTS = {"Alte DIN 1451 Mittelschrift": "Bahnschrift",
         "Alte DIN 1451 Mittelschrift gep": "Bahnschrift",
         "Digital-7 Mono": "Consolas"}
GREEN, SILVER = "#00FF40", "Silver"
EQUAL, NOT_EQUAL = 4, 5  # PilotsDeck comparison codes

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

# ---------- dials ----------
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

# ---------- pages: keys and dials are "column,row", counted from 0 ----------
HOME = {"0,0": goto("HOME", 1, "HOMETILE")}

def radio_page():
    """NAV1, NAV2, COM1 and COM2 dials with transponder keys. Not device-specific."""
    return (HOME | {f"{i},1": src("B6T8", "Keypad", f"{i},1") for i in range(4)},
            {f"{i},0": src("B6T8", "Encoder", f"{i},0") for i in range(4)})

def autopilot_page():
    """Altitude, heading, speed/VS and baro dials with autopilot mode keys. Not device-specific."""
    return (HOME | {"1,0": src("EPGE", "Keypad", "1,1"),
                    "2,0": ap_key("FD", "TOGGLE_FLIGHT_DIRECTOR", "(A:AUTOPILOT FLIGHT DIRECTOR ACTIVE,Bool)"),
                    "3,0": src("QO8N", "Keypad", "1,1"), "0,1": src("QO8N", "Keypad", "2,1"),
                    "1,1": src("EPGE", "Keypad", "0,1"),
                    "2,1": ap_key("BC", "AP_BC_HOLD", "(A:AUTOPILOT BACKCOURSE HOLD,Bool)")},
            {f"{i},0": src("QO8N", "Encoder", f"{i},0") for i in range(4)})

def baro_dial(): return src("QO8N", "Encoder", "3,0")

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
    with zipfile.ZipFile(path) as z: return {n: z.read(n) for n in z.namelist()}

def write_profile(name, id_seed, pages, finish=lambda action: None):
    """Write dist/<name>.streamDeckProfile. `finish` adjusts each action just before output.

    Keep a device's id_seed fixed: every id in its profile comes from it.
    """
    out = ROOT / "dist" / f"{name}.streamDeckProfile"
    out.parent.mkdir(exist_ok=True)
    ns = uuid.uuid5(uuid.NAMESPACE_URL, id_seed)
    def uid(key): return str(uuid.uuid5(ns, key))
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
                    finish(a)
                controllers.append({"Actions": actions, "Type": kind})
            put(f"{base}/manifest.json", {"Controllers": controllers, "Icon": "", "Name": page})
            used = json.dumps(keys)
            for image, png in IMAGES.items():
                if image in used: put(f"{base}/Images/{image}.png", png)
    if out.exists() and contents(out) == contents(buffer):
        print("Unchanged:", out.name)  # leave the file alone so Git shows no false change
        return
    out.write_bytes(buffer.getvalue())
    print("Wrote:", out.name)
