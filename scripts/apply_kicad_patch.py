#!/usr/bin/env python3
"""
Apply the native Fusion Electronics-style 6-tab Ribbon Bar patch
to a KiCad 10.0.x source tree.

Usage:
    python scripts/apply_kicad_patch.py <path-to-kicad-source>
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATCH_DIR = ROOT / "patch"


def patch_file(path: Path, replacements: list[tuple[str, str]], marker: str):
    text = path.read_text(encoding="utf-8")
    if marker in text:
        print(f"[skip] Already patched: {path}")
        return
    for old, new in replacements:
        if old not in text:
            raise RuntimeError(f"Anchor not found in {path}:\n{old}")
        text = text.replace(old, new, 1)
    path.write_text(text, encoding="utf-8")
    print(f"[patched] {path}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/apply_kicad_patch.py <kicad_source_dir>")
        sys.exit(1)

    kicad_dir = Path(sys.argv[1]).resolve()
    if not (kicad_dir / "eeschema" / "sch_edit_frame.cpp").exists():
        raise FileNotFoundError(f"KiCad source not found at: {kicad_dir}")

    # 1. Copy new C++ ribbon widget files
    for rel in (
        "eeschema/widgets/fusion_sch_ribbon.h",
        "eeschema/widgets/fusion_sch_ribbon.cpp",
    ):
        src = PATCH_DIR / rel
        dst = kicad_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print(f"[copy] {src} -> {dst}")

    # 2. Register fusion_sch_ribbon.cpp in eeschema/CMakeLists.txt
    patch_file(
        kicad_dir / "eeschema" / "CMakeLists.txt",
        [
            (
                "    toolbars_sch_editor.cpp\n",
                "    toolbars_sch_editor.cpp\n    widgets/fusion_sch_ribbon.cpp\n",
            )
        ],
        marker="widgets/fusion_sch_ribbon.cpp",
    )

    # 3. Add FUSION_SCH_RIBBON member to eeschema/sch_edit_frame.h
    patch_file(
        kicad_dir / "eeschema" / "sch_edit_frame.h",
        [
            (
                "class SCH_DESIGN_BLOCK_PANE;\n",
                "class SCH_DESIGN_BLOCK_PANE;\nclass FUSION_SCH_RIBBON;\n",
            ),
            (
                "    SCH_DESIGN_BLOCK_PANE*      m_designBlocksPane;\n",
                "    SCH_DESIGN_BLOCK_PANE*      m_designBlocksPane;\n"
                "    FUSION_SCH_RIBBON*          m_fusionRibbon = nullptr;\n",
            ),
        ],
        marker="m_fusionRibbon",
    )

    # 4. Dock FUSION_SCH_RIBBON in place of TopMainToolbar in eeschema/sch_edit_frame.cpp
    patch_file(
        kicad_dir / "eeschema" / "sch_edit_frame.cpp",
        [
            (
                "#include <widgets/sch_design_block_pane.h>\n",
                "#include <widgets/sch_design_block_pane.h>\n"
                "#include <widgets/fusion_sch_ribbon.h>\n",
            ),
            (
                "    m_auimgr.AddPane( m_tbTopMain, EDA_PANE().HToolbar().Name( wxS( \"TopMainToolbar\" ) )\n"
                "                      .Top().Layer( 6 ) );\n",
                "    m_auimgr.AddPane( m_tbTopMain, EDA_PANE().HToolbar().Name( wxS( \"TopMainToolbar\" ) )\n"
                "                      .Top().Layer( 6 ).Hide() );\n"
                "\n"
                "    m_fusionRibbon = new FUSION_SCH_RIBBON( this, m_toolManager );\n"
                "    m_auimgr.AddPane( m_fusionRibbon, EDA_PANE().Name( wxS( \"FusionSchRibbon\" ) )\n"
                "                      .Top().Layer( 6 ).Row( 0 )\n"
                "                      .CaptionVisible( false )\n"
                "                      .CloseButton( false )\n"
                "                      .DockFixed( true )\n"
                "                      .Gripper( false )\n"
                "                      .PaneBorder( false )\n"
                "                      .MinSize( FromDIP( wxSize( 640, 86 ) ) )\n"
                "                      .BestSize( FromDIP( wxSize( 1280, 86 ) ) ) );\n",
            ),
            (
                "    RestoreAuiLayout();\n"
                "    FinishAUIInitialization();\n",
                "    RestoreAuiLayout();\n"
                "    m_auimgr.GetPane( wxS( \"TopMainToolbar\" ) ).Hide();\n"
                "    m_auimgr.GetPane( wxS( \"FusionSchRibbon\" ) ).Show();\n"
                "    FinishAUIInitialization();\n",
            ),
        ],
        marker="FusionSchRibbon",
    )

    print("\nSuccessfully patched Eeschema with native Fusion 6-tab SCH Ribbon Bar!")

    # --- PCB (Pcbnew) Native 8-Tab Fusion Ribbon Patch ---
    if (kicad_dir / "pcbnew" / "pcb_edit_frame.cpp").exists():
        for rel in (
            "pcbnew/widgets/fusion_pcb_ribbon.h",
            "pcbnew/widgets/fusion_pcb_ribbon.cpp",
        ):
            src = PATCH_DIR / rel
            dst = kicad_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            print(f"[copy] {src} -> {dst}")

        patch_file(
            kicad_dir / "pcbnew" / "CMakeLists.txt",
            [
                (
                    "    toolbars_pcb_editor.cpp\n",
                    "    toolbars_pcb_editor.cpp\n    widgets/fusion_pcb_ribbon.cpp\n",
                )
            ],
            marker="widgets/fusion_pcb_ribbon.cpp",
        )

        patch_file(
            kicad_dir / "pcbnew" / "pcb_edit_frame.h",
            [
                (
                    "class PCB_DESIGN_BLOCK_PANE;\n",
                    "class PCB_DESIGN_BLOCK_PANE;\nclass FUSION_PCB_RIBBON;\n",
                ),
                (
                    "    PCB_DESIGN_BLOCK_PANE* m_designBlocksPane;\n",
                    "    PCB_DESIGN_BLOCK_PANE* m_designBlocksPane;\n"
                    "    FUSION_PCB_RIBBON*     m_fusionRibbon = nullptr;\n",
                ),
            ],
            marker="m_fusionRibbon",
        )

        patch_file(
            kicad_dir / "pcbnew" / "pcb_edit_frame.cpp",
            [
                (
                    "#include <widgets/pcb_design_block_pane.h>\n",
                    "#include <widgets/pcb_design_block_pane.h>\n"
                    "#include <widgets/fusion_pcb_ribbon.h>\n",
                ),
                (
                    "    m_auimgr.AddPane( m_tbTopMain, EDA_PANE().HToolbar().Name( wxS( \"TopMainToolbar\" ) )\n"
                    "                      .Top().Layer( 6 ) );\n",
                    "    m_auimgr.AddPane( m_tbTopMain, EDA_PANE().HToolbar().Name( wxS( \"TopMainToolbar\" ) )\n"
                    "                      .Top().Layer( 6 ).Hide() );\n"
                    "\n"
                    "    m_fusionRibbon = new FUSION_PCB_RIBBON( this, m_toolManager );\n"
                    "    m_auimgr.AddPane( m_fusionRibbon, EDA_PANE().Name( wxS( \"FusionPcbRibbon\" ) )\n"
                    "                      .Top().Layer( 6 ).Row( 0 )\n"
                    "                      .CaptionVisible( false )\n"
                    "                      .CloseButton( false )\n"
                    "                      .DockFixed( true )\n"
                    "                      .Gripper( false )\n"
                    "                      .PaneBorder( false )\n"
                    "                      .MinSize( FromDIP( wxSize( 640, 86 ) ) )\n"
                    "                      .BestSize( FromDIP( wxSize( 1280, 86 ) ) ) );\n",
                ),
                (
                    "    FinishAUIInitialization();\n",
                    "    m_auimgr.GetPane( wxS( \"TopMainToolbar\" ) ).Hide();\n"
                    "    m_auimgr.GetPane( wxS( \"FusionPcbRibbon\" ) ).Show();\n"
                    "    FinishAUIInitialization();\n",
                ),
            ],
            marker="FusionPcbRibbon",
        )
        print("Successfully patched Pcbnew with native Fusion 8-tab PCB Ribbon Bar!")


if __name__ == "__main__":
    main()
