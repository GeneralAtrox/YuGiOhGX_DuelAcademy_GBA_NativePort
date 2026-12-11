# Duel Academy sample saves

After building the port, run this from the repository root in PowerShell. Use the same `$rom` path as in [Quick Start](../README.md#quick-start-build--play).

```powershell
$sample = "10714_legal"
$dir = "build\samples\$sample"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
if (-not (Test-Path "$dir\gba-50475942.sav")) {
    Copy-Item "saves\$sample.sav" "$dir\gba-50475942.sav"
}
& ".\build\gba_port.exe" --rom "$rom" --save-dir "$dir"
```

Choose **Continue** for a profile with progress. Change `$sample` to another filename without the extension to try a different profile. Repeating the command resumes your working copy. The normal launcher still uses `build\data\saves`.

| Sample | Starting point |
| --- | --- |
| `baseline` | Local EU save with no player name or progress recorded |
| `10608` | Early game with an expanded card collection |
| `9943` | Day 119 with 39,188 DP |
| `10714` | King of Games profile with 263,788 DP. The deck can block access to the island. |
| `10714_legal` | Same profile with a legal deck taken from `9943` |
| `mut_alexis`, `mut_bastion`, `mut_chazz`, `mut_jaden`, `mut_kaiba`, `mut_syrus`, `mut_yugi`, `mut_zane` | Edited test profiles with different names, dates, DP and dorm flags |

Each native `.sav` is 32 KiB. The [original GameShark files](gameshark/) are US (`10608`, `10714`) and Japanese (`9943`) exports. Their numeric IDs match the converted files above. The EU port reads the converted saves directly.
