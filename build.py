"""Generate the Duel Academy (USA/EU) function map and C, optionally building the x64 port."""
import argparse
import hashlib
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
EU_SHA256 = "90f72a6e912f27f67625e20932a97ef4bfaf26ecc47322c8535fc11759b8a351"
US_SHA256 = "0c2f606986c84d584510d0b80e7cb8e2970f9c15c71d29f9bb9d5f67ceef2afe"
KNOWN_ROMS = {EU_SHA256: "Europe (BYGP)", US_SHA256: "USA (BYGE)"}
sys.path.insert(0, str(ROOT / "translator"))
from gba_translate import translate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, required=True, help="your retail USA or European .gba file")
    parser.add_argument("--export-map", action="store_true", help="write JSON and reference C only")
    parser.add_argument("--sdl", type=Path, default=os.getenv("SDL3_ROOT"), help="SDL3 x64 development directory")
    parser.add_argument("--jobs", type=int, default=4, help="parallel MSVC compiler processes")
    args = parser.parse_args()
    if not 1 <= args.jobs <= 32:
        parser.error("--jobs must be between 1 and 32")
    if not args.rom.is_file():
        parser.error("ROM file not found")
    rom = args.rom.read_bytes()
    digest = hashlib.sha256(rom).hexdigest()
    if digest not in KNOWN_ROMS:
        parser.error("expected the USA or European retail ROM (SHA-256 " + US_SHA256 + " or " + EU_SHA256 + ")")
    if not args.export_map:
        from tools.gba_port_build import build, find_sdl, msvc_env, write_launcher
        sdl = find_sdl(args.sdl)
        env = msvc_env()

    BUILD.mkdir(exist_ok=True)
    out = BUILD / "map.json"
    units, stats = translate(rom, parts=8, map_path=out)
    print("{functions:,} functions, {jump_tables} jump tables, {long_branches} long branches".format(**stats))
    print(out)
    sources = []
    for index, unit in enumerate(units):
        path = BUILD / f"game_arm_{index:02d}.c"
        path.write_text(unit, encoding="utf-8", newline="\n")
        sources.append(path)
    print(f"Wrote {len(sources)} translation units in {BUILD}", flush=True)
    if not args.export_map:
        exe = build(BUILD / "gba_port.exe", sources, sdl=sdl, env=env, jobs=args.jobs)
        print(exe)
        print(write_launcher(exe, args.rom))


if __name__ == "__main__":
    main()
