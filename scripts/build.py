"""Builds the Stream Deck profiles into dist/.

    python scripts/build.py            every device
    python scripts/build.py g1000      just that one (its folder name in devices/)
"""
import runpy, sys
from common import ROOT, write_profile

def main():
    devices = {p.parent.name: p for p in sorted((ROOT / "devices").glob("*/layout.py"))}
    wanted = sys.argv[1:] or list(devices)
    unknown = [d for d in wanted if d not in devices]
    if unknown:
        sys.exit(f"Unknown device: {', '.join(unknown)}. Available: {', '.join(devices)}")
    for device in wanted:
        layout = runpy.run_path(str(devices[device]))
        write_profile(layout["NAME"], layout["ID_SEED"], layout["PAGES"],
                      layout.get("finish", lambda action: None))

if __name__ == "__main__":
    main()
