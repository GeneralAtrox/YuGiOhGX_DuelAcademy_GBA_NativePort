# Duel Academy on GBA — USA and Europe

**Both revision 0 ROMs build and boot with the same executable.** [build.py](../build.py) accepts both the USA (`BYGE`) and European (`BYGP`) retail SHA-256 digests directly, including with `--export-map`.

If you already have a European build, you can test your USA ROM from the repository root with `& ".\build\gba_port.exe" --rom "C:\Games\Duel Academy (USA).gba"`. The generated launcher still points to the ROM used at build time.

## Cartridge identification

| Field | USA | Europe |
| --- | --- | --- |
| File size | 33,554,432 bytes (32 MiB) | 33,554,432 bytes (32 MiB) |
| Internal title | `YUGIOHGXDA` | `YUGIOHGXDA` |
| Game code | `BYGE` | `BYGP` |
| Maker code | `A4` | `A4` |
| ROM version | 0 | 0 |
| Header checksum | `0xBC` (valid) | `0xB1` (valid) |
| Save library | `SRAM_V113` | `SRAM_V113` |
| Native save filename | `gba-45475942.sav` | `gba-50475942.sav` |

**SHA-256**

- USA — `0c2f606986c84d584510d0b80e7cb8e2970f9c15c71d29f9bb9d5f67ceef2afe`
- Europe — `90f72a6e912f27f67625e20932a97ef4bfaf26ecc47322c8535fc11759b8a351`

## What changed

A full byte comparison found **12 differing bytes**. Two are the game code suffix and header checksum at file offsets `0xAF` and `0xBD`. The other ten fall outside all recovered instructions, at `0xF820FD–0xF82102`, `0xF8213C`, `0xF821BC` and `0x17EDB48–0x17EDB49` (inclusive). Their effect on gameplay is unknown. Neither the comparison nor the boot tests show a separate European language engine, a five-language menu or regional code fixes.

| [Census](../translator/gba_census.py) and translation results | USA | Europe |
| --- | ---: | ---: |
| Functions | 3,839 | 3,839 |
| Thumb / ARM | 3,822 / 17 | 3,822 / 17 |
| Decoded instructions across functions | 398,741 | 398,741 |
| Jump tables | 354 | 354 |
| Intra-function `agbcc` long-branch `BL` sites | 951 | 951 |
| Position-independent routine candidates | 298 | 298 |
| Unmapped targets | 0 | 0 |
| Code ranges | 12,031 | 12,031 |
| Sum of range lengths (bytes) | 838,578 | 838,578 |
| Distinct ROM bytes backing those ranges | 824,650 | 824,650 |

All **3,839 function bodies** match byte for byte at the same addresses, without relocation adjustments. The comparison used each function's end-exclusive instruction ranges, mapped RAM copies back to ROM and counted overlapping bytes only once in the last row. The jump targets, long branches, PIC candidates and all eight generated C files also match.

## Save compatibility

The port names each 32 KiB SRAM file after the game code read as a little-endian integer. To move progress, close the game, back up both files and **copy** the source save under the destination filename above. Use a separate `--save-dir` to try it without replacing existing progress. No language-byte edit or checksum change was needed.

Both ROMs produced identical fresh saves. The European build loaded the USA [10608 sample](../saves/README.md) through **Continue**. After saving in Europe and copying the file back under the USA filename, the USA build resumed on the same October 7 menu with 3,000 DP. The two frame-1,080 captures matched byte for byte.

The samples contain the `GX` marker (`0x5847` little-endian) at `0x3854`. The game computes two 16-bit checksums, each starting at offset zero. For every little-endian 16-bit word before the storage offset, update `sum = ~(sum + word) & 0xFFFF`.

| Initial value | Stored at | Coverage |
| --- | --- | --- |
| `0x0573` | `0x3856` | Includes the `GX` marker |
| `0x5847` | `0x6184` | Includes the first checksum |

Both checksums verified on all 13 bundled raw saves and on the fresh regional saves.

## Build and boot checks

Both Windows x64 builds completed with **zero warnings** under MSVC `/W4 /WX`. The European build used the unmodified front end. The USA test called `translate(..., parts=8)` and `gba_port_build.build(...)` directly.

| Executable built from | Runtime ROM | Headless result |
| --- | --- | --- |
| Europe | Europe | 720 frames, exit 0 |
| Europe | USA | 720 frames, exit 0 |
| USA | USA | 720 frames, exit 0 |

Each run used `--headless --warp --fixed-clock 1 --strict-unhandled --record off --frames 720 --fcap-pack proof:720` with a separate empty save directory. Headless mode kept live audio off. Strict dispatch would stop on an interpreter fallback. All three runs completed with zero fallbacks and identical title-screen PNGs, checked visually and by SHA-256. These checks cover startup and the save tests above. The full European gameplay suite has yet to be repeated on USA.
