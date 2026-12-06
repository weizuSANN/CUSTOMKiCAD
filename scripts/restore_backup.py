#!/usr/bin/env python3
"""
Restore KiCad 10 configuration and icons from backup_before_fusion.
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KICAD_CONFIG_DIR = Path(r"C:\Users\miken\AppData\Roaming\kicad\10.0")
KICAD_RES_DIR = Path(r"C:\Users\miken\AppData\Local\Programs\KiCad\10.0\share\kicad\resources")
BACKUP_DIR = ROOT / "backup_before_fusion"

RESTORE_MAP = [
    ("images.tar.gz", KICAD_RES_DIR / "images.tar.gz"),
    ("toolbars/eeschema-toolbars.json", KICAD_CONFIG_DIR / "toolbars" / "eeschema-toolbars.json"),
    ("eeschema.json", KICAD_CONFIG_DIR / "eeschema.json"),
    ("kicad_common.json", KICAD_CONFIG_DIR / "kicad_common.json"),
]


def main():
    if not BACKUP_DIR.exists():
        print(f"Backup directory not found: {BACKUP_DIR}")
        return
    for rel, dst in RESTORE_MAP:
        src = BACKUP_DIR / rel
        if src.exists():
            shutil.copy2(src, dst)
            print(f"[restore] {src} -> {dst}")
    shortcut_path = (
        Path.home()
        / r"AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\KiCadFusionRibbon.lnk"
    )
    if shortcut_path.exists():
        shortcut_path.unlink()
        print(f"[remove] {shortcut_path}")
    print("\nRestored backup. Restart KiCad to apply.")


if __name__ == "__main__":
    main()
