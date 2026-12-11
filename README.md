# Yu-Gi-Oh! GX: Duel Academy (GBA)

A **native 64-bit x64 Windows PC port** using **Direct3D 11 + SDL3**.
[PortPipeline](https://github.com/GeneralAtrox/PortPipeline) translates the European cartridge's ARM and Thumb code to C and checks behavioral equivalence. The resulting executable reads game data from your ROM at runtime.

## Quick Start (Build & Play)

Use Python 3.12+, Visual Studio 2022 with **Desktop development with C++** and the Windows SDK, and the SDL3 x64 development package. Run these commands from the repository root in PowerShell.

```powershell
$rom = "C:\Games\Duel Academy (Europe).gba"
python build.py --rom $rom --sdl "C:\SDKs\SDL3"
& ".\build\Start Game.bat"
```

Point `--sdl` at the extracted SDL3 VC SDK or a vcpkg `x64-windows` directory. Set `SDL3_ROOT` to omit that flag.
The launcher runs `build\gba_port.exe --rom "$rom"`. Keep the ROM in place. Use **Input > Controls** to remap buttons and hold **Tab** to fast-forward.

## Sample saves

The [save pack](saves/) includes 13 native saves and three original GameShark files.
Try `10714_legal` for an unlocked profile with a playable deck. The [instructions](saves/README.md) keep sample progress separate from your own save.

## Verification

- **3,839 functions** statically translated, **354 jump tables** recovered and **951** intra-function `agbcc` long-branch `BL` sites resolved.
- PortPipeline passed **100/100** live gameplay scenarios, including 3D duels, with **zero interpreter fallbacks**. An ARM7TDMI interpreter handles unexpected dispatch targets.
- **168/168** CPU equivalence checks and **4/4** GPU oracle checks passed. Run `python translator/gba_equiv.py` to repeat the CPU checks.

## Using This for a Byte-Matched Decomp

1. Run `python build.py --rom "$rom" --export-map` with Python alone. It runs `gba_census.py` and `gba_translate.py` without compiling.
2. Read `build/map.json` for function ranges (hex, end exclusive), jump-table destinations and long branches. Address suffixes `a` and `t` mean ARM and Thumb.
3. Keep each listed `BL` destination in its owning function, including shared epilogues. Use `build/game_arm_*.c` as a behavioral reference while matching the original compiler output.
4. Convert a GameShark save with `python tools/gba_sps_to_sav.py test.sps --rom "$rom" --out build/imported` and launch with `--save-dir build/imported`.

Bring your own retail European ROM (`BYGP`, revision 0). This unofficial project includes no ROM, translated game code or copyrighted game assets. Keep generated files private.
