#!/usr/bin/env python3
"""
Install Fusion-style UI for KiCad 10 Schematic Editor (Eeschema)
following the Talon non-destructive config + images.tar.gz approach.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KICAD_CONFIG_DIR = Path(r"C:\Users\miken\AppData\Roaming\kicad\10.0")
KICAD_RES_DIR = Path(r"C:\Users\miken\AppData\Local\Programs\KiCad\10.0\share\kicad\resources")
BACKUP_DIR = ROOT / "backup_before_fusion"


def backup_once(src: Path, rel_name: str):
    dst = BACKUP_DIR / rel_name
    if src.exists() and not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print(f"[backup] {src} -> {dst}")


def main():
    # 1. Ensure icons archive is built
    dist_images = ROOT / "dist" / "images.tar.gz"
    if not dist_images.exists():
        print("[build] Building SVG icons and images.tar.gz...")
        subprocess.check_call([sys.executable, str(ROOT / "scripts" / "build_icons.py")])

    # 2. Backup existing files before modifying
    target_images = KICAD_RES_DIR / "images.tar.gz"
    target_toolbar = KICAD_CONFIG_DIR / "toolbars" / "eeschema-toolbars.json"
    target_color = KICAD_CONFIG_DIR / "colors" / "fusion_sch.json"
    target_eeschema = KICAD_CONFIG_DIR / "eeschema.json"
    target_common = KICAD_CONFIG_DIR / "kicad_common.json"

    backup_once(target_images, "images.tar.gz")
    backup_once(target_toolbar, "toolbars/eeschema-toolbars.json")
    backup_once(target_eeschema, "eeschema.json")
    backup_once(target_common, "kicad_common.json")

    # 3. Install images.tar.gz
    shutil.copy2(dist_images, target_images)
    print(f"[install] {target_images}")

    # 4. Install eeschema-toolbars.json
    target_toolbar.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "toolbars" / "eeschema-toolbars.json", target_toolbar)
    print(f"[install] {target_toolbar}")

    # 5. Install fusion_sch.json color theme
    target_color.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "colors" / "fusion_sch.json", target_color)
    print(f"[install] {target_color}")

    # 6. Update eeschema.json (color theme, custom_toolbars, Fusion-like AUI layout)
    if target_eeschema.exists():
        sch_cfg = json.loads(target_eeschema.read_text(encoding="utf-8"))
        sch_cfg.setdefault("appearance", {})["color_theme"] = "fusion_sch"
        sch_cfg["appearance"]["custom_toolbars"] = True

        # Adjust AUI panes: dock TopMainToolbar (row 0) + RightToolbar (row 1) at top
        # to reserve exact 2-row (~86px) native height for the Fusion Ribbon Bar!
        panes = sch_cfg.get("window", {}).get("aui_state", {}).get("panes", [])
        for pane in panes:
            pname = pane.get("name")
            if pname == "TopMainToolbar":
                pane["hidden"] = False
                pane["dock"] = {
                    "direction": 1,
                    "layer": 6,
                    "position": 0,
                    "proportion": 0,
                    "row": 0,
                    "size": 43,
                }
            elif pname == "RightToolbar":
                pane["hidden"] = False
                pane["dock"] = {
                    "direction": 1,
                    "layer": 6,
                    "position": 0,
                    "proportion": 0,
                    "row": 1,
                    "size": 43,
                }
            elif pname == "LeftToolbar":
                pane["hidden"] = False
        target_eeschema.write_text(
            json.dumps(sch_cfg, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"[update] {target_eeschema}")

    # 7. Ensure Fusion-like dark toolbar UI & 32px icons in kicad_common.json
    if target_common.exists():
        com_cfg = json.loads(target_common.read_text(encoding="utf-8"))
        app_sec = com_cfg.setdefault("appearance", {})
        app_sec["app_theme"] = 1          # Dark UI chrome (like Fusion)
        app_sec["icon_theme"] = 1         # Dark-mode icons
        app_sec["toolbar_icon_size"] = 32 # Crisp 32px Fusion-sized toolbar icons
        target_common.write_text(
            json.dumps(com_cfg, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"[update] {target_common}")

    # 8. Register Fusion Ribbon Bar in Windows Startup so opening any .kicad_sch shows it immediately
    startup_dir = Path.home() / r"AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup"
    shortcut_path = startup_dir / "KiCadFusionRibbon.lnk"
    pythonw = shutil.which("pythonw") or sys.executable
    ribbon_script = ROOT / "scripts" / "fusion_ribbon.py"
    ps_cmd = (
        f"$ws = New-Object -ComObject WScript.Shell; "
        f"$s = $ws.CreateShortcut('{shortcut_path}'); "
        f"$s.TargetPath = '{pythonw}'; "
        f"$s.Arguments = '\"{ribbon_script}\"'; "
        f"$s.WorkingDirectory = '{ROOT}'; "
        f"$s.WindowStyle = 7; "
        f"$s.Save()"
    )
    subprocess.check_call(["powershell", "-NoProfile", "-Command", ps_cmd])
    print(f"[startup] Registered auto-start shortcut: {shortcut_path}")

    # 9. Start (or restart) the resident Fusion Ribbon Bar right now
    DETACHED_PROCESS = 0x00000008
    CREATE_NEW_PROCESS_GROUP = 0x00000200
    subprocess.Popen(
        [pythonw, str(ribbon_script)],
        creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP,
        close_fds=True,
    )
    print("[running] Fusion Ribbon Bar is now resident in background.")

    print("\nDone! Open any .kicad_sch file to use the Fusion-style SCH UI.")


if __name__ == "__main__":
    main()
