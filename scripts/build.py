"""Builds the Stream Deck profiles into dist/: the menu with every device on it, and one per aircraft.

    python scripts/build.py
"""
import copy, runpy
from common import MENU, ROOT, page_key, tab, unbuilt_key, write_profile

KEYS = [f"{column},{row}" for row in range(2) for column in range(4)]
TABS = 4  # one per dial

def load(device): return runpy.run_path(str(ROOT / "devices" / device / "layout.py"))

def menu_tabs(names, current):
    """The touch strip: up to four manufacturers, scrolled so the current one is showing."""
    first = max(0, min(current - 1, len(names) - TABS))
    return {f"{i},0": tab(name.upper(), first + i == current)
            for i, name in enumerate(names[first:first + TABS])}

def device_pages(layout, menu_page):
    """A device's pages under full names, with its links pointing at those names.

    Without a menu page to go back to, the Exit key is left out.
    """
    label = layout["LABEL"]
    names = {page[0]: f"{label} {page[0]}" for page in layout["PAGES"]}
    pages = []
    for page, keys, dials in copy.deepcopy(layout["PAGES"]):
        if menu_page is None: keys = {pos: a for pos, a in keys.items() if a.get("_page") != MENU}
        for a in (*keys.values(), *dials.values()):
            if "_page" in a:
                a["_page"] = menu_page if a["_page"] == MENU else names[a["_page"]]
            if "finish" in layout: layout["finish"](a)
        pages.append((names[page], keys, dials))
    return pages

def main():
    menu = runpy.run_path(str(ROOT / "devices" / "menu.py"))
    names = [name for name, _ in menu["MENU"]]
    built = [d for _, devices in menu["MENU"] for d in devices if isinstance(d, str)]
    if len(set(built)) < len(built): raise SystemExit("A device is on more than one menu; see devices/menu.py")
    menus, pages, layouts = [], [], []
    for current, (name, devices) in enumerate(menu["MENU"]):
        if len(devices) > len(KEYS): raise SystemExit(f"{name} has more than {len(KEYS)} devices")
        keys, dials = {}, menu_tabs(names, current)
        for pos, device in zip(KEYS, devices):
            if not isinstance(device, str):
                keys[pos] = unbuilt_key(device[0])
                continue
            layout = load(device)
            label = layout["LABEL"]
            keys[pos] = page_key(layout.get("MENU_TITLE", label), f"{label} {layout['PAGES'][0][0]}")
            layouts.append(layout)
            pages += device_pages(layout, name)
        menus.append((name, keys, dials))
    for _, _, dials in menus:  # keep every device's settings while on any menu
        for layout in layouts:
            if "remember" in layout: layout["remember"](dials["0,0"])
    # Menus come first so that swiping moves between manufacturers.
    write_profile(menu["NAME"], menu["ID_SEED"], menus + pages)
    for name, id_seed, device in menu["AIRCRAFT"]:
        write_profile(name, id_seed, device_pages(load(device), None))

if __name__ == "__main__":
    main()
