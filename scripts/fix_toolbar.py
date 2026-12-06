#!/usr/bin/env python3
"""
Restore the full single-row Fusion-style toolbar in KiCad 10 Eeschema.
Make sure ALL KiCad windows (including KiCad Project Manager) are closed before running!
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KICAD_CONFIG_DIR = Path(r"C:\Users\miken\AppData\Roaming\kicad\10.0")


def is_kicad_running() -> bool:
    out = subprocess.check_output(
        ["tasklist", "/FI", "IMAGENAME eq kicad.exe", "/FI", "IMAGENAME eq eeschema.exe"],
        text=True,
        errors="ignore",
    )
    out2 = subprocess.check_output(["tasklist"], text=True, errors="ignore").lower()
    return ("kicad.exe" in out2) or ("eeschema.exe" in out2)


def main():
    if is_kicad_running():
        print("[ERROR] KiCad (kicad.exe / eeschema.exe) がまだ起動中です！")
        print("KiCad の全ウィンドウ（プロジェクトマネージャー含む）を閉じてから再実行してください。")
        sys.exit(1)

    src_tb = ROOT / "toolbars" / "eeschema-toolbars.json"
    dst_tb = KICAD_CONFIG_DIR / "toolbars" / "eeschema-toolbars.json"
    shutil.copy2(src_tb, dst_tb)
    print(f"[fixed] {dst_tb}")

    sch_path = KICAD_CONFIG_DIR / "eeschema.json"
    cfg = json.loads(sch_path.read_text(encoding="utf-8"))
    for pane in cfg.get("window", {}).get("aui_state", {}).get("panes", []):
        if pane.get("name") == "RightToolbar":
            pane["hidden"] = True
            pane["dock"]["direction"] = 2
            pane["dock"]["row"] = 0
        elif pane.get("name") == "TopMainToolbar":
            pane["hidden"] = False
            pane["dock"]["size"] = 54
    sch_path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[fixed] {sch_path}")
    print("\n修復完了しました！KiCad を起動してご確認ください。")


if __name__ == "__main__":
    main()
