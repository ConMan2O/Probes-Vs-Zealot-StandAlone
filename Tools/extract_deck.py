"""Recreate Assets/Hunt/Resources/Build4Deck.bytes from a supplied Build4 map.

Usage: python Tools/extract_deck.py "path/to/Build4 (2).SC2Map" [path/to/source.zip]
Requires mpyq. No installed SC2 assets or trigger execution required.
"""
from pathlib import Path
import argparse
import zipfile
import xml.etree.ElementTree as ET
import mpyq


def extract(read):
    levels = read("t3SyncCliffLevel")
    if levels[:4] != b"CLIF" or len(levels) != 32 + 2 * 65536:
        raise ValueError("Expected a Build4 256x256 cliff map")
    grid = levels[32::2]
    if any(levels[33::2]) or any(value % 64 not in (0, 8, 24, 40) for value in grid):
        raise ValueError("Unsupported cliff encoding")
    paths = read("CellAttribute_Pnp")[4:]
    buildings = read("CellAttribute_Pnb")[4:]
    if len(paths) != 65536 or len(buildings) != 65536:
        raise ValueError("Unexpected path mask dimensions")
    return grid + paths + buildings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("map", type=Path)
    parser.add_argument("source_zip", type=Path, nargs="?")
    args = parser.parse_args()
    archive = mpyq.MPQArchive(str(args.map), listfile=False)
    deck = extract(archive.read_file)
    xml = ET.fromstring(archive.read_file("t3Terrain.xml"))
    print(len(xml.findall(".//ramp")), "ramps")
    if args.source_zip:
        with zipfile.ZipFile(args.source_zip) as source:
            other = extract(lambda name: source.read("probes-vs-zealot-2-master/PvZ2U.SC2Map/" + name))
            print("ZIP matches all three deck planes:", deck == other)
    target = Path(__file__).resolve().parents[1] / "Assets/Hunt/Resources/Build4Deck.bytes"
    if not target.exists() or target.read_bytes() != deck:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(deck)
    print(target, len(deck), "bytes")
    fields = bytearray()
    for obj in ET.fromstring(archive.read_file("Objects")):
        kind = obj.get("UnitType")
        if kind not in ("MineralField", "RichMineralField"):
            continue
        x, z, _ = map(float, obj.get("Position").split(","))
        assert x == int(x) and z == int(z) + .5
        fields.extend((int(x), int(z), int(kind == "RichMineralField")))
    target.with_name("Build4Fields.bytes").write_bytes(fields)
    print(len(fields) // 3, "mineral fields")


if __name__ == "__main__":
    main()
