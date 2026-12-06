#!/usr/bin/env python3
"""
Package a built KiCad 10 Fusion-UI install directory into:
  1. Portable standalone ZIP (extract & run without touching existing KiCad)
  2. Lightweight drop-in patch ZIP (_eeschema.kiface/.dll + _pcbnew.kiface/.dll + images.tar.gz + fusion_sch.json)

Usage:
    python scripts/package_portable_zip.py <kicad_install_dir> <output_dir> [version_tag]
"""
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def zip_dir(src_dir: Path, zip_path: Path, root_folder_name: str):
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for file_path in sorted(src_dir.rglob("*")):
            if file_path.is_file():
                arcname = Path(root_folder_name) / file_path.relative_to(src_dir)
                zf.write(file_path, arcname)
    size_mb = zip_path.stat().st_size / (1024 * 1024)
    print(f"[zip] Created {zip_path} ({size_mb:.1f} MB)")


def main():
    if len(sys.argv) < 3:
        print("Usage: python scripts/package_portable_zip.py <install_dir> <out_dir> [version]")
        sys.exit(1)

    install_dir = Path(sys.argv[1]).resolve()
    out_dir = Path(sys.argv[2]).resolve()
    version = sys.argv[3] if len(sys.argv) >= 4 else "10.0.8"

    out_dir.mkdir(parents=True, exist_ok=True)

    # Locate bin directory automatically (handles both install_dir/bin and nested layouts)
    eeschema_matches = list(install_dir.rglob("eeschema.exe"))
    if not eeschema_matches:
        print(f"[error] eeschema.exe not found anywhere under {install_dir}")
        for p in sorted(install_dir.glob("*"))[:30]:
            print("  entry:", p)
        sys.exit(1)

    bin_dir = eeschema_matches[0].parent
    bin_rel = bin_dir.relative_to(install_dir)
    print(f"[info] Found KiCad binaries at: {bin_dir} (rel={bin_rel})")

    # 1. Inject Fusion SVG icons into images.tar.gz if present
    img_matches = list(install_dir.rglob("images.tar.gz"))
    res_archive = img_matches[0] if img_matches else None
    if res_archive and res_archive.exists():
        print(f"[info] Patching icon archive: {res_archive}")
        orig_copy = out_dir / "images.tar.gz.orig"
        shutil.copy2(res_archive, orig_copy)
        subprocess.check_call(
            [
                sys.executable,
                str(ROOT / "scripts" / "build_icons.py"),
                "--base-archive",
                str(orig_copy),
                "--output",
                str(res_archive),
                "--no-preview",
            ]
        )
        orig_copy.unlink(missing_ok=True)
    else:
        print("[warn] images.tar.gz not found in install_dir; skipping icon archive injection.")

    # 2. Bundle portable_config with Fusion dark chrome + fusion_sch color theme
    p_cfg_dir = install_dir / "portable_config" / "10.0"
    (p_cfg_dir / "colors").mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "colors" / "fusion_sch.json", p_cfg_dir / "colors" / "fusion_sch.json")

    (p_cfg_dir / "kicad_common.json").write_text(
        json.dumps(
            {
                "appearance": {
                    "app_theme": 1,
                    "icon_theme": 1,
                    "toolbar_icon_size": 32,
                }
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    for ed in ("eeschema.json", "pcbnew.json"):
        (p_cfg_dir / ed).write_text(
            json.dumps(
                {
                    "appearance": {
                        "color_theme": "fusion_sch",
                        "custom_toolbars": False,
                    }
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    # 3. Create portable launcher batch files
    bin_win_rel = str(bin_rel).replace("/", "\\")
    if bin_win_rel == ".":
        bin_prefix = "%~dp0"
    else:
        bin_prefix = f"%~dp0{bin_win_rel}\\"

    (install_dir / "Launch_KiCad_Fusion_SCH.bat").write_text(
        "@echo off\r\n"
        "set \"KICAD_CONFIG_HOME=%~dp0portable_config\"\r\n"
        f"start \"\" \"{bin_prefix}eeschema.exe\" %*\r\n",
        encoding="utf-8",
    )
    (install_dir / "Launch_KiCad_Fusion_PCB.bat").write_text(
        "@echo off\r\n"
        "set \"KICAD_CONFIG_HOME=%~dp0portable_config\"\r\n"
        f"start \"\" \"{bin_prefix}pcbnew.exe\" %*\r\n",
        encoding="utf-8",
    )
    (install_dir / "Launch_KiCad_Fusion.bat").write_text(
        "@echo off\r\n"
        "set \"KICAD_CONFIG_HOME=%~dp0portable_config\"\r\n"
        f"start \"\" \"{bin_prefix}kicad.exe\" %*\r\n",
        encoding="utf-8",
    )

    # 4. Build Portable Standalone ZIP
    portable_name = f"kicad-{version}-fusion-win64-portable"
    zip_dir(install_dir, out_dir / f"{portable_name}.zip", portable_name)

    # 5. Build Lightweight Drop-in Patch ZIP
    patch_stage = out_dir / "_patch_stage"
    if patch_stage.exists():
        shutil.rmtree(patch_stage)
    (patch_stage / "bin").mkdir(parents=True)
    (patch_stage / "share" / "kicad" / "resources").mkdir(parents=True)
    (patch_stage / "colors").mkdir(parents=True)

    for fname in (
        "_eeschema.dll",
        "_eeschema.kiface",
        "eeschema.exe",
        "_pcbnew.dll",
        "_pcbnew.kiface",
        "pcbnew.exe",
    ):
        src_bin = bin_dir / fname
        if src_bin.exists():
            shutil.copy2(src_bin, patch_stage / "bin" / fname)

    if res_archive and res_archive.exists():
        shutil.copy2(res_archive, patch_stage / "share" / "kicad" / "resources" / "images.tar.gz")
    shutil.copy2(ROOT / "colors" / "fusion_sch.json", patch_stage / "colors" / "fusion_sch.json")

    patch_name = f"kicad-{version}-fusion-win64-patch"
    zip_dir(patch_stage, out_dir / f"{patch_name}.zip", patch_name)
    shutil.rmtree(patch_stage, ignore_errors=True)


if __name__ == "__main__":
    main()
