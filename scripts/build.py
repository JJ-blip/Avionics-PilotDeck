"""Builds the Stream Deck profiles in devices/profiles.py into dist/.

    python scripts/build.py
"""
import copy, runpy
from common import ROOT, write_profile

def load(name): return runpy.run_path(str(ROOT / "devices" / name))

def device_pages(layout):
    """A device's pages under full names, such as "G1000 Home", with its links pointing at those names."""
    names = {page[0]: f"{layout['LABEL']} {page[0]}" for page in layout["PAGES"]}
    pages = []
    for page, keys, dials in copy.deepcopy(layout["PAGES"]):
        for a in (*keys.values(), *dials.values()):
            if "_page" in a: a["_page"] = names[a["_page"]]
            if "finish" in layout: layout["finish"](a)
        pages.append((names[page], keys, dials))
    return pages

def main():
    for name, id_seed, device in load("profiles.py")["PROFILES"]:
        write_profile(name, id_seed, device_pages(load(f"{device}/layout.py")))

if __name__ == "__main__":
    main()
