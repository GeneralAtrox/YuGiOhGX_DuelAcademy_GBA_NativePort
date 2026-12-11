"""Build the GBA host and translated C with the x64 MSVC toolchain."""
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "src" / "base"
RUNTIME = ROOT / "src" / "runtime"
LIBS = ("user32 gdi32 winmm kernel32 shell32 advapi32 ole32 d3d11 dxgi dxguid "
        "dbghelp comctl32 bcrypt").split()


def msvc_env():
    if os.name != "nt":
        raise SystemExit("Compiling the port requires Windows. Use --export-map for JSON and C only.")
    if os.getenv("VSCMD_ARG_TGT_ARCH") == "x64" and shutil.which("cl.exe"):
        return os.environ.copy()
    vswhere = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft Visual Studio/Installer/vswhere.exe"
    if vswhere.is_file():
        install = subprocess.check_output(
            [vswhere, "-latest", "-products", "*", "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
             "-property", "installationPath", "-utf8"], encoding="utf-8").strip()
        vc = Path(install) / "VC/Auxiliary/Build/vcvars64.bat"
        if install and vc.is_file():
            env = dict(os.environ, PATH=str(vswhere.parent) + os.pathsep + os.environ["PATH"])
            output = subprocess.check_output(f'cmd /d /s /c ""{vc}" >nul && chcp 65001 >nul && set"',
                                             encoding="utf-8", env=env)
            pairs = (line.split("=", 1) for line in output.splitlines() if "=" in line and not line.startswith("="))
            return {key.upper(): value for key, value in pairs}
    raise SystemExit("Install MSVC with the Windows SDK or run from an x64 Native Tools prompt.")


def find_sdl(root):
    root = Path(root).resolve() if root else ROOT / "vcpkg_installed" / "x64-windows"
    for lib, dll in [("lib", "bin"), ("lib/x64", "lib/x64")]:
        paths = root / "include", root / lib / "SDL3.lib", root / dll / "SDL3.dll"
        if (paths[0] / "SDL3/SDL.h").is_file() and all(p.is_file() for p in paths[1:]):
            return paths
    raise SystemExit("Pass --sdl or set SDL3_ROOT to the extracted SDL3 VC SDK or vcpkg x64-windows directory.")


def build(exe, translated, *, sdl, env, jobs):
    include, lib, dll = sdl
    obj = exe.parent / "obj"
    obj.mkdir(exist_ok=True)
    flags = ["/nologo", "/O1", "/fp:strict", "/W4", "/WX", "/MT", "/utf-8", "/D_CRT_SECURE_NO_WARNINGS",
             "/DWIN32_LEAN_AND_MEAN", "/DNOMINMAX", f"/MP{jobs}", "/c", f"/I{BASE}", f"/I{include}",
             f"/I{ROOT / 'translator' / 'rt'}", f"/I{RUNTIME}"]
    c = sorted(BASE.glob("*.c")) + sorted(RUNTIME.glob("*.c")) + translated
    cpp = sorted(BASE.glob("*.cpp"))

    def run(tool, name, args):
        # Unicode response files keep long checkout paths off the command line.
        rsp = obj / (name + ".rsp")
        rsp.write_text(subprocess.list2cmdline(list(map(str, args))), encoding="utf-16")
        result = subprocess.run([shutil.which(tool, path=env["PATH"]), "@" + rsp.name], env=env, cwd=obj)
        if result.returncode:
            raise SystemExit(f"{name} failed (exit {result.returncode})")

    run("cl.exe", "compile_c", flags + ["/std:c11"] + c)
    run("cl.exe", "compile_cpp", flags + ["/std:c++20", "/EHsc", "/permissive-"] + cpp)
    objects = [p.stem + ".obj" for p in c + cpp]
    run("link.exe", "link", ["/nologo", "/WX", "/MACHINE:X64", f"/OUT:{exe}", lib] +
        [name + ".lib" for name in LIBS] + objects)
    shutil.copy2(dll, exe.parent / "SDL3.dll")
    return exe


def write_launcher(exe, rom):
    """Write a double-click launcher relative to its own directory."""
    exe, rom = Path(exe).resolve(), Path(rom).resolve(strict=True)
    try:
        rom_arg = os.path.relpath(rom, exe.parent)
    except ValueError:  # ROM and executable can be on different Windows drives.
        rom_arg = str(rom)
    name = exe.name.replace("%", "%%")
    rom_arg = rom_arg.replace("%", "%%")
    launcher = exe.with_name("Start Game.bat")
    launcher.write_bytes(
        ('@echo off\r\nsetlocal DisableDelayedExpansion\r\nchcp 65001 >nul\r\n'
         f'cd /d "%~dp0"\r\n"%~dp0{name}" --rom "{rom_arg}"\r\n').encode("utf-8")
    )
    return launcher
