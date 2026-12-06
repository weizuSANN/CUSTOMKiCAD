#!/usr/bin/env python3
"""
Generate Fusion-style SVG icons for KiCad 10 Schematic Editor (Eeschema).
Includes Fusion Design/Document/Validate/Library/Utility icons and
KiCad-exclusive feature icons (grouped next to Utility as "KiCAD").
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG_DIR = ROOT / "svg" / "sch"

# Color palettes: dark UI (Fusion default dark gray toolbar) & light UI
PALETTES = {
    "dark": {
        "fg": "#E2E8F0",
        "fg2": "#94A3B8",
        "paper": "#DCE3EC",
        "paper_shade": "#B6C2D0",
        "blue": "#38BDF8",
        "blue_dark": "#0284C7",
        "green": "#4ADE80",
        "green_dark": "#16A34A",
        "red": "#F87171",
        "red_dark": "#DC2626",
        "orange": "#FB923C",
        "amber": "#FBBF24",
        "kicad": "#4A7CFF",
        "kicad_dark": "#2B4EA8",
        "ink": "#1E293B",
    },
    "light": {
        "fg": "#334155",
        "fg2": "#64748B",
        "paper": "#F1F5F9",
        "paper_shade": "#CBD5E1",
        "blue": "#0284C7",
        "blue_dark": "#0369A1",
        "green": "#16A34A",
        "green_dark": "#15803D",
        "red": "#DC2626",
        "red_dark": "#B91C1C",
        "orange": "#EA580C",
        "amber": "#D97706",
        "kicad": "#314CB0",
        "kicad_dark": "#1E3A8A",
        "ink": "#0F172A",
    },
}

SVG_HEADER = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">\n'
SVG_FOOTER = "\n</svg>\n"


def make_icons(p):
    """Return dict of {canonical_icon_name: inner_svg_markup}."""
    fg = p["fg"]
    fg2 = p["fg2"]
    paper = p["paper"]
    pshade = p["paper_shade"]
    blue = p["blue"]
    bdark = p["blue_dark"]
    green = p["green"]
    gdark = p["green_dark"]
    red = p["red"]
    orange = p["orange"]
    amber = p["amber"]
    kicad = p["kicad"]
    kdark = p["kicad_dark"]
    ink = p["ink"]

    icons = {}

    # --- 1. 切り替え (Switch) ---
    # Fusion green PCB switch icon
    icons["icon_pcbnew"] = f'''
      <path d="M12 14 H52 V50 H12 Z" rx="4" fill="{green}" stroke="{gdark}" stroke-width="2.5"/>
      <rect x="28" y="22" width="14" height="10" rx="2" fill="{ink}" opacity="0.75"/>
      <path d="M18 38 H32 V32 M36 32 V42 H46" fill="none" stroke="{ink}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" opacity="0.8"/>
      <circle cx="18" cy="38" r="3.5" fill="{paper}" stroke="{ink}" stroke-width="2"/>
      <circle cx="46" cy="42" r="3.5" fill="{paper}" stroke="{ink}" stroke-width="2"/>
    '''

    icons["update_pcb_from_sch"] = f'''
      <rect x="8" y="14" width="24" height="30" rx="3" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <path d="M13 24 H27 M20 24 V34" stroke="{bdark}" stroke-width="2.5" stroke-linecap="round"/>
      <rect x="34" y="22" width="22" height="28" rx="3" fill="{green}" stroke="{gdark}" stroke-width="2.2"/>
      <circle cx="41" cy="36" r="2.5" fill="{ink}"/>
      <circle cx="49" cy="42" r="2.5" fill="{ink}"/>
      <path d="M24 14 C36 8, 46 12, 48 20" fill="none" stroke="{blue}" stroke-width="3.5" stroke-linecap="round"/>
      <polygon points="52,22 43,19 49,13" fill="{blue}"/>
    '''

    # --- 2. 表示 (Display) ---
    # Fusion blue circle "i" info/properties icon
    icons["edit"] = f'''
      <circle cx="32" cy="32" r="22" fill="{blue}"/>
      <circle cx="32" cy="21" r="3.5" fill="#FFFFFF"/>
      <rect x="28.8" y="28" width="6.4" height="17" rx="3" fill="#FFFFFF"/>
    '''

    # Fusion eye (highlight net / visibility)
    icons["net_highlight_schematic"] = f'''
      <path d="M8 32 C15 18, 49 18, 56 32 C49 46, 15 46, 8 32 Z" fill="{paper}" stroke="{fg2}" stroke-width="2.5"/>
      <circle cx="32" cy="32" r="10" fill="{fg2}"/>
      <circle cx="32" cy="32" r="5" fill="{ink}"/>
      <circle cx="35" cy="29" r="2" fill="#FFFFFF"/>
    '''

    # Fusion grid icon
    icons["grid"] = f'''
      <g stroke="{fg}" stroke-width="3" stroke-linecap="round">
        <line x1="20" y1="10" x2="20" y2="54"/>
        <line x1="32" y1="10" x2="32" y2="54"/>
        <line x1="44" y1="10" x2="44" y2="54"/>
        <line x1="10" y1="20" x2="54" y2="20"/>
        <line x1="10" y1="32" x2="54" y2="32"/>
        <line x1="10" y1="44" x2="54" y2="44"/>
      </g>
    '''

    # Open / Save
    icons["directory_open"] = f'''
      <path d="M10 18 H26 L31 23 H54 V48 H10 Z" fill="{amber}" stroke="{orange}" stroke-width="2.5" stroke-linejoin="round"/>
      <path d="M10 27 H54 L50 48 H10 Z" fill="{paper}" opacity="0.25"/>
    '''

    icons["save"] = f'''
      <path d="M12 10 H46 L54 18 V54 H12 Z" rx="3" fill="{paper}" stroke="{fg2}" stroke-width="2.5" stroke-linejoin="round"/>
      <rect x="20" y="10" width="22" height="15" rx="1.5" fill="{blue}"/>
      <rect x="34" y="13" width="4.5" height="9" rx="1" fill="{paper}"/>
      <rect x="19" y="34" width="26" height="16" rx="2" fill="{pshade}"/>
    '''

    # Zoom icons (Fusion bottom bar style)
    icons["zoom_fit_in_page"] = f'''
      <circle cx="28" cy="28" r="16" fill="none" stroke="{fg}" stroke-width="3.5"/>
      <line x1="40" y1="40" x2="53" y2="53" stroke="{fg}" stroke-width="4.5" stroke-linecap="round"/>
      <path d="M21 25 V21 H25 M31 21 H35 V25 M35 31 V35 H31 M25 35 H21 V31" fill="none" stroke="{blue}" stroke-width="2.8" stroke-linecap="round"/>
    '''

    icons["zoom_in"] = f'''
      <circle cx="28" cy="28" r="16" fill="none" stroke="{fg}" stroke-width="3.5"/>
      <line x1="40" y1="40" x2="53" y2="53" stroke="{fg}" stroke-width="4.5" stroke-linecap="round"/>
      <path d="M28 21 V35 M21 28 H35" stroke="{blue}" stroke-width="3.5" stroke-linecap="round"/>
    '''

    icons["zoom_out"] = f'''
      <circle cx="28" cy="28" r="16" fill="none" stroke="{fg}" stroke-width="3.5"/>
      <line x1="40" y1="40" x2="53" y2="53" stroke="{fg}" stroke-width="4.5" stroke-linecap="round"/>
      <line x1="21" y1="28" x2="35" y2="28" stroke="{blue}" stroke-width="3.5" stroke-linecap="round"/>
    '''

    icons["zoom_area"] = f'''
      <rect x="10" y="10" width="32" height="32" rx="2" fill="none" stroke="{green}" stroke-width="3" stroke-dasharray="5 4"/>
      <circle cx="38" cy="38" r="11" fill="{ink}" fill-opacity="0.2" stroke="{fg}" stroke-width="3"/>
      <line x1="46" y1="46" x2="55" y2="55" stroke="{fg}" stroke-width="4" stroke-linecap="round"/>
    '''

    icons["hierarchy_nav"] = f'''
      <rect x="10" y="10" width="18" height="12" rx="2" fill="{blue}"/>
      <rect x="36" y="26" width="18" height="12" rx="2" fill="{paper}" stroke="{fg2}" stroke-width="2"/>
      <rect x="36" y="42" width="18" height="12" rx="2" fill="{paper}" stroke="{fg2}" stroke-width="2"/>
      <path d="M19 22 V48 H36 M19 32 H36" fill="none" stroke="{fg}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
    '''

    icons["list_nets"] = f'''
      <rect x="10" y="12" width="44" height="40" rx="4" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <circle cx="19" cy="23" r="3" fill="{green}"/>
      <line x1="26" y1="23" x2="46" y2="23" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>
      <circle cx="19" cy="32" r="3" fill="{blue}"/>
      <line x1="26" y1="32" x2="46" y2="32" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>
      <circle cx="19" cy="41" r="3" fill="{orange}"/>
      <line x1="26" y1="41" x2="42" y2="41" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>
    '''

    # --- 3. 編集 (Edit) ---
    # Fusion Copy (two stacked sheets)
    icons["copy"] = f'''
      <rect x="14" y="10" width="26" height="34" rx="3" fill="{pshade}" stroke="{fg2}" stroke-width="2"/>
      <rect x="24" y="18" width="26" height="36" rx="3" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <line x1="30" y1="28" x2="44" y2="28" stroke="{fg2}" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="30" y1="36" x2="44" y2="36" stroke="{fg2}" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="30" y1="44" x2="40" y2="44" stroke="{fg2}" stroke-width="2.5" stroke-linecap="round"/>
    '''

    # Fusion Paste (amber clipboard + sheet)
    icons["paste"] = f'''
      <rect x="13" y="14" width="32" height="40" rx="4" fill="{amber}" stroke="{orange}" stroke-width="2.2"/>
      <rect x="22" y="9" width="14" height="8" rx="2.5" fill="{fg2}"/>
      <rect x="24" y="22" width="27" height="32" rx="3" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <line x1="30" y1="32" x2="45" y2="32" stroke="{fg2}" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="30" y1="40" x2="45" y2="40" stroke="{fg2}" stroke-width="2.5" stroke-linecap="round"/>
    '''

    # Duplicate
    icons["duplicate"] = f'''
      <rect x="10" y="14" width="24" height="28" rx="3" fill="{pshade}" stroke="{fg2}" stroke-width="2"/>
      <rect x="28" y="22" width="24" height="28" rx="3" fill="{paper}" stroke="{blue}" stroke-width="2.5"/>
      <path d="M40 30 V42 M34 36 H46" stroke="{green}" stroke-width="3.2" stroke-linecap="round"/>
    '''

    # Fusion Delete (bold red X)
    icons["trash"] = f'''
      <path d="M16 16 L48 48 M48 16 L16 48" stroke="{red}" stroke-width="8" stroke-linecap="round"/>
    '''

    # --- 4. 配置 (Place) ---
    # Fusion Add Component (IC/box + green plus)
    icons["add_component"] = f'''
      <rect x="11" y="12" width="30" height="28" rx="3" fill="{paper}" stroke="{fg2}" stroke-width="2.5"/>
      <path d="M18 12 V7 M26 12 V7 M34 12 V7 M18 40 V45 M26 40 V45" stroke="{blue}" stroke-width="3" stroke-linecap="round"/>
      <circle cx="44" cy="44" r="13" fill="{green}" stroke="{gdark}" stroke-width="2"/>
      <path d="M44 37 V51 M37 44 H51" stroke="#FFFFFF" stroke-width="3.8" stroke-linecap="round"/>
    '''

    # Power symbol (+V red T + green plus)
    icons["add_power"] = f'''
      <path d="M14 20 H44 M29 20 V48" stroke="{red}" stroke-width="4.5" stroke-linecap="round"/>
      <circle cx="29" cy="48" r="3.5" fill="{red}"/>
      <circle cx="47" cy="45" r="11" fill="{green}" stroke="{gdark}" stroke-width="2"/>
      <path d="M47 39 V51 M41 45 H53" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round"/>
    '''

    # --- 5. 接続 (Connect) ---
    # Fusion Net / Wire (blue angled wire)
    icons["add_line"] = f'''
      <path d="M10 48 H28 L52 16" fill="none" stroke="{blue}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="10" cy="48" r="4" fill="{blue}"/>
      <circle cx="52" cy="16" r="4" fill="{blue}"/>
    '''

    # Fusion Rename Net/Label ("D1" over wire with cursor cross)
    icons["rename_label"] = f'''
      <path d="M16 14 V34 H24 C30 34, 32 30, 32 24 C32 18, 30 14, 24 14 Z" fill="none" stroke="{blue}" stroke-width="3.8" stroke-linejoin="round"/>
      <path d="M40 18 L45 14 V34 M40 34 H50" fill="none" stroke="{blue}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>
      <line x1="10" y1="46" x2="54" y2="46" stroke="{blue}" stroke-width="4" stroke-linecap="round"/>
      <path d="M22 41 L28 51 M28 41 L22 51" stroke="{fg}" stroke-width="2.4" stroke-linecap="round"/>
    '''

    # Fusion Place Net Label ("D1" inside tag flag over wire)
    icons["add_label"] = f'''
      <path d="M14 14 H44 L54 25 L44 36 H14 Z" fill="{blue}" fill-opacity="0.22" stroke="{blue}" stroke-width="3" stroke-linejoin="round"/>
      <path d="M20 19 V31 H26 C30 31, 31 28, 31 25 C31 22, 30 19, 26 19 Z" fill="none" stroke="{fg}" stroke-width="2.8" stroke-linejoin="round"/>
      <path d="M37 21 L40 19 V31 M37 31 H43" fill="none" stroke="{fg}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
      <line x1="10" y1="47" x2="54" y2="47" stroke="{blue}" stroke-width="3.8" stroke-linecap="round"/>
      <circle cx="14" cy="47" r="3.5" fill="{blue}"/>
    '''

    # Fusion Layers icon (stacked red/orange/cyan diamonds)
    icons["layers"] = f'''
      <polygon points="32,38 54,47 32,56 10,47" fill="{blue}" stroke="{bdark}" stroke-width="1.8" stroke-linejoin="round"/>
      <polygon points="32,27 54,36 32,45 10,36" fill="{paper}" stroke="{fg2}" stroke-width="1.8" stroke-linejoin="round"/>
      <polygon points="32,16 54,25 32,34 10,25" fill="{orange}" stroke="{amber}" stroke-width="1.8" stroke-linejoin="round"/>
      <polygon points="32,6 54,15 32,24 10,15" fill="{red}" stroke="#B91C1C" stroke-width="1.8" stroke-linejoin="round"/>
    '''

    # Fusion Sim Probe (sine wave inside magnifying glass)
    icons["sim_probe"] = f'''
      <circle cx="28" cy="28" r="18" fill="none" stroke="{fg2}" stroke-width="3.5"/>
      <line x1="41" y1="41" x2="54" y2="54" stroke="{fg}" stroke-width="5" stroke-linecap="round"/>
      <path d="M15 28 C19 16, 24 16, 28 28 C32 40, 37 40, 41 28" fill="none" stroke="{blue}" stroke-width="3.5" stroke-linecap="round"/>
    '''

    # Fusion Assembly Variant (table + pencil)
    icons["variant"] = f'''
      <rect x="10" y="10" width="38" height="36" rx="2" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <rect x="10" y="10" width="38" height="9" rx="1.5" fill="{fg2}"/>
      <rect x="10" y="27" width="38" height="9" fill="{blue}" fill-opacity="0.55"/>
      <line x1="25" y1="19" x2="25" y2="46" stroke="{fg2}" stroke-width="2"/>
      <path d="M36 52 L41 40 L52 29 L57 34 L46 45 Z" fill="{amber}" stroke="{ink}" stroke-width="1.8" stroke-linejoin="round"/>
    '''

    # Fusion Import (document + right arrow in)
    icons["import_sch"] = f'''
      <path d="M22 10 H44 L52 18 V52 H22 Z" fill="{paper}" stroke="{fg2}" stroke-width="2.2" stroke-linejoin="round"/>
      <path d="M8 32 H32" stroke="{blue}" stroke-width="5" stroke-linecap="round"/>
      <polygon points="38,32 26,23 26,41" fill="{blue}"/>
    '''

    # Junction
    icons["add_junction"] = f'''
      <line x1="10" y1="32" x2="54" y2="32" stroke="{blue}" stroke-width="4" stroke-linecap="round"/>
      <line x1="32" y1="10" x2="32" y2="54" stroke="{blue}" stroke-width="4" stroke-linecap="round"/>
      <circle cx="32" cy="32" r="9" fill="{green}" stroke="{gdark}" stroke-width="2.5"/>
    '''

    # Bus
    icons["add_bus"] = f'''
      <path d="M10 48 H26 L44 16 H54" fill="none" stroke="{bdark}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M10 48 H26 L44 16 H54" fill="none" stroke="{blue}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
    '''

    # No-connect flag
    icons["noconn"] = f'''
      <line x1="10" y1="32" x2="34" y2="32" stroke="{blue}" stroke-width="4" stroke-linecap="round"/>
      <path d="M36 20 L54 44 M54 20 L36 44" stroke="{red}" stroke-width="5" stroke-linecap="round"/>
    '''

    # --- 6. シミュレーション (Simulate) ---
    # Fusion Sine wave icon
    icons["simulator"] = f'''
      <line x1="10" y1="32" x2="54" y2="32" stroke="{fg2}" stroke-width="2" stroke-dasharray="4 3"/>
      <line x1="14" y1="12" x2="14" y2="52" stroke="{fg2}" stroke-width="2.5" stroke-linecap="round"/>
      <path d="M14 32 C20 10, 28 10, 34 32 C40 54, 48 54, 54 32" fill="none" stroke="{blue}" stroke-width="4.2" stroke-linecap="round"/>
    '''

    # --- 7. やり直し・修正 (Undo/Redo & Modify) ---
    icons["undo"] = f'''
      <path d="M48 44 C48 28, 36 22, 18 22" fill="none" stroke="{fg}" stroke-width="4.5" stroke-linecap="round"/>
      <polygon points="10,22 24,13 24,31" fill="{fg}"/>
    '''

    icons["redo"] = f'''
      <path d="M16 44 C16 28, 28 22, 46 22" fill="none" stroke="{fg}" stroke-width="4.5" stroke-linecap="round"/>
      <polygon points="54,22 40,13 40,31" fill="{fg}"/>
    '''

    # Fusion Move (4-way cross arrows)
    icons["move"] = f'''
      <path d="M32 10 V54 M10 32 H54" stroke="{fg}" stroke-width="4.5" stroke-linecap="round"/>
      <polygon points="32,6 24,17 40,17" fill="{fg}"/>
      <polygon points="32,58 24,47 40,47" fill="{fg}"/>
      <polygon points="6,32 17,24 17,40" fill="{fg}"/>
      <polygon points="58,32 47,24 47,40" fill="{fg}"/>
    '''

    # Fusion Rotate (circular arrow)
    icons["rotate_ccw"] = f'''
      <path d="M46 22 A18 18 0 1 0 50 34" fill="none" stroke="{fg}" stroke-width="4.5" stroke-linecap="round"/>
      <polygon points="48,12 52,26 38,24" fill="{fg}"/>
    '''

    # Mirror
    icons["mirror_v"] = f'''
      <line x1="32" y1="10" x2="32" y2="54" stroke="{blue}" stroke-width="3" stroke-dasharray="5 4"/>
      <polygon points="25,18 10,46 25,46" fill="{paper}" stroke="{fg2}" stroke-width="2"/>
      <polygon points="39,18 54,46 39,46" fill="{blue}" stroke="{bdark}" stroke-width="2"/>
    '''

    # Drag
    icons["drag"] = f'''
      <path d="M10 46 L28 32 L52 32" fill="none" stroke="{blue}" stroke-width="3.8" stroke-linecap="round"/>
      <circle cx="28" cy="32" r="5" fill="{green}"/>
      <path d="M28 12 V24 M22 18 L28 12 L34 18" fill="none" stroke="{fg}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
    '''

    # Break wire
    icons["break_line"] = f'''
      <line x1="8" y1="32" x2="24" y2="32" stroke="{blue}" stroke-width="4.5" stroke-linecap="round"/>
      <line x1="40" y1="32" x2="56" y2="32" stroke="{blue}" stroke-width="4.5" stroke-linecap="round"/>
      <path d="M26 16 L38 48 M38 16 L26 48" stroke="{red}" stroke-width="3.5" stroke-linecap="round"/>
    '''

    # Change / Exchange symbol
    icons["exchange"] = f'''
      <rect x="10" y="12" width="18" height="18" rx="3" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <rect x="36" y="34" width="18" height="18" rx="3" fill="{blue}" stroke="{bdark}" stroke-width="2.2"/>
      <path d="M34 18 H46 V28 M30 46 H18 V36" fill="none" stroke="{green}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
      <polygon points="46,31 41,24 51,24" fill="{green}"/>
      <polygon points="18,33 13,40 23,40" fill="{green}"/>
    '''

    # --- 8. 選択 (Select) ---
    # Fusion dashed green box + white cursor arrow
    icons["cursor"] = f'''
      <rect x="10" y="10" width="36" height="32" rx="2" fill="none" stroke="{green}" stroke-width="3" stroke-dasharray="6 4"/>
      <polygon points="34,26 34,54 42,46 49,56 54,53 47,43 56,43" fill="#FFFFFF" stroke="{ink}" stroke-width="2.2" stroke-linejoin="round"/>
    '''

    # --- 9. ドキュメント (Document) ---
    # Fusion BOM icon
    icons["file_bom"] = f'''
      <rect x="10" y="10" width="14" height="10" rx="2" fill="{blue}"/>
      <path d="M17 20 V46 H26 M17 32 H26" fill="none" stroke="{fg}" stroke-width="2.5"/>
      <rect x="28" y="18" width="26" height="34" rx="2" fill="{paper}" stroke="{fg2}" stroke-width="2"/>
      <line x1="28" y1="27" x2="54" y2="27" stroke="{fg2}" stroke-width="2"/>
      <line x1="28" y1="36" x2="54" y2="36" stroke="{fg2}" stroke-width="2"/>
      <line x1="28" y1="44" x2="54" y2="44" stroke="{fg2}" stroke-width="2"/>
      <line x1="39" y1="18" x2="39" y2="52" stroke="{fg2}" stroke-width="2"/>
    '''

    # Fusion Print icon
    icons["print_button"] = f'''
      <rect x="18" y="10" width="28" height="14" rx="1.5" fill="{paper}" stroke="{fg2}" stroke-width="2"/>
      <rect x="10" y="22" width="44" height="20" rx="4" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <rect x="18" y="34" width="28" height="18" rx="1.5" fill="{blue}" stroke="{bdark}" stroke-width="2"/>
    '''

    # Fusion Plot / Export icon
    icons["plot"] = f'''
      <path d="M14 10 H36 L44 18 V50 H14 Z" fill="{paper}" stroke="{fg2}" stroke-width="2.2" stroke-linejoin="round"/>
      <path d="M32 36 H52" stroke="{blue}" stroke-width="5" stroke-linecap="round"/>
      <polygon points="58,36 46,27 46,45" fill="{blue}"/>
    '''

    icons["netlist"] = f'''
      <rect x="14" y="10" width="36" height="44" rx="3" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <path d="M22 22 H42 M22 32 H38 M22 42 H44" stroke="{bdark}" stroke-width="3" stroke-linecap="round"/>
      <circle cx="44" cy="42" r="4" fill="{green}"/>
    '''

    # Fusion Drawing tools (Line, Text A, Arc, Circle, Rect)
    icons["add_graphical_segments"] = f'''
      <line x1="14" y1="50" x2="50" y2="14" stroke="{fg}" stroke-width="3.5" stroke-linecap="round"/>
      <circle cx="14" cy="50" r="4.5" fill="{blue}"/>
      <circle cx="50" cy="14" r="4.5" fill="{blue}"/>
    '''

    icons["text"] = f'''
      <path d="M16 50 L32 12 L48 50 M22 38 H42" fill="none" stroke="{fg}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
    '''

    icons["add_arc"] = f'''
      <path d="M16 50 A34 34 0 0 1 50 16" fill="none" stroke="{fg}" stroke-width="3.5" stroke-linecap="round"/>
      <circle cx="16" cy="50" r="4" fill="{blue}"/>
      <circle cx="50" cy="16" r="4" fill="{blue}"/>
      <circle cx="27" cy="27" r="3.5" fill="{blue}"/>
    '''

    icons["add_circle"] = f'''
      <circle cx="32" cy="32" r="20" fill="none" stroke="{fg}" stroke-width="3.5"/>
      <circle cx="32" cy="32" r="4" fill="{blue}"/>
      <circle cx="46" cy="46" r="4" fill="{blue}"/>
    '''

    icons["add_rectangle"] = f'''
      <rect x="12" y="16" width="40" height="32" rx="1" fill="none" stroke="{fg}" stroke-width="3.5"/>
      <circle cx="12" cy="16" r="4" fill="{blue}"/>
      <circle cx="52" cy="48" r="4" fill="{blue}"/>
    '''

    # Fusion Attributes (tags) & Renumber (1->6, 2->7)
    icons["edit_comp_ref"] = f'''
      <path d="M14 14 H30 L52 36 L36 52 L14 30 Z" fill="{paper}" stroke="{fg2}" stroke-width="2.5" stroke-linejoin="round"/>
      <circle cx="23" cy="23" r="3.5" fill="{ink}"/>
      <line x1="27" y1="34" x2="39" y2="34" stroke="{blue}" stroke-width="3" stroke-linecap="round"/>
    '''

    icons["edit_comp_value"] = f'''
      <path d="M14 14 H30 L52 36 L36 52 L14 30 Z" fill="{paper}" stroke="{fg2}" stroke-width="2.5" stroke-linejoin="round"/>
      <circle cx="23" cy="23" r="3.5" fill="{ink}"/>
      <path d="M29 31 L35 43 L41 31" fill="none" stroke="{bdark}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
    '''

    icons["spreadsheet"] = f'''
      <rect x="10" y="12" width="44" height="40" rx="3" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <rect x="10" y="12" width="44" height="10" rx="2" fill="{blue}"/>
      <line x1="10" y1="32" x2="54" y2="32" stroke="{fg2}" stroke-width="2"/>
      <line x1="10" y1="42" x2="54" y2="42" stroke="{fg2}" stroke-width="2"/>
      <line x1="26" y1="22" x2="26" y2="52" stroke="{fg2}" stroke-width="2"/>
      <line x1="40" y1="22" x2="40" y2="52" stroke="{fg2}" stroke-width="2"/>
    '''

    icons["annotate"] = f'''
      <path d="M12 16 L16 13 V27 M12 27 H20" fill="none" stroke="{fg}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M24 20 H37" stroke="{blue}" stroke-width="3" stroke-linecap="round"/>
      <polygon points="41,20 35,15 35,25" fill="{blue}"/>
      <path d="M52 14 C46 14, 44 18, 44 23 C44 26, 46 27, 49 27 C52 27, 53 25, 53 23 C53 20, 51 19, 48 19 C46 19, 45 20, 44 22" fill="none" stroke="{fg}" stroke-width="2.8" stroke-linecap="round"/>
      <path d="M12 39 C12 36, 19 36, 19 39 C19 42, 12 45, 12 49 H20" fill="none" stroke="{fg}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M24 43 H37" stroke="{blue}" stroke-width="3" stroke-linecap="round"/>
      <polygon points="41,43 35,38 35,48" fill="{blue}"/>
      <path d="M44 37 H53 L47 49" fill="none" stroke="{fg}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
    '''

    # --- 10. 検証 (Validate) ---
    # Fusion ERC + green check (pure vector paths)
    icons["erc"] = f'''
      <path d="M18 12 H11 V26 H18 M11 19 H17" fill="none" stroke="{fg}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M26 26 V12 H32 C35 12, 35 19, 32 19 H26 M31 19 L36 26" fill="none" stroke="{fg}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M52 14 C48 11, 42 13, 42 19 C42 25, 48 27, 52 24" fill="none" stroke="{fg}" stroke-width="3" stroke-linecap="round"/>
      <path d="M18 42 L28 52 L48 33" fill="none" stroke="{green}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
    '''

    icons["find"] = f'''
      <circle cx="27" cy="27" r="15" fill="none" stroke="{blue}" stroke-width="4"/>
      <line x1="38" y1="38" x2="53" y2="53" stroke="{fg}" stroke-width="5.5" stroke-linecap="round"/>
    '''

    # --- 11. ライブラリ (Library) ---
    # Fusion Book + blue gear
    icons["libedit"] = f'''
      <path d="M12 12 H44 V48 H16 C13 48, 12 46, 12 44 Z" fill="{paper}" stroke="{fg2}" stroke-width="2.2" stroke-linejoin="round"/>
      <rect x="12" y="44" width="32" height="6" rx="2" fill="{pshade}"/>
      <circle cx="44" cy="44" r="11" fill="{blue}" stroke="{bdark}" stroke-width="2"/>
      <circle cx="44" cy="44" r="4.5" fill="{paper}"/>
    '''

    icons["library_table"] = f'''
      <rect x="10" y="14" width="26" height="36" rx="2" fill="{pshade}" stroke="{fg2}" stroke-width="2"/>
      <rect x="20" y="10" width="28" height="38" rx="2" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <path d="M26 22 H42 M26 30 H42 M26 38 H38" stroke="{blue}" stroke-width="3" stroke-linecap="round"/>
    '''

    icons["refresh"] = f'''
      <path d="M12 12 H42 V48 H16 C13 48, 12 46, 12 44 Z" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <circle cx="44" cy="44" r="12" fill="{blue}"/>
      <path d="M49 41 A6 6 0 1 0 49 47" fill="none" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round"/>
      <polygon points="51,37 52,43 46,42" fill="#FFFFFF"/>
    '''

    icons["module_editor"] = f'''
      <path d="M12 12 H44 V48 H16 C13 48, 12 46, 12 44 Z" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <rect x="21" y="20" width="14" height="16" rx="2" fill="{ink}" opacity="0.75"/>
      <path d="M36 44 H53" stroke="{blue}" stroke-width="4.5" stroke-linecap="round"/>
      <polygon points="58,44 48,37 48,51" fill="{blue}"/>
    '''

    # --- 12. ユーティリティ (Utility) ---
    icons["sheetset"] = f'''
      <rect x="10" y="14" width="44" height="36" rx="2" fill="{paper}" stroke="{fg2}" stroke-width="2.5"/>
      <rect x="34" y="38" width="18" height="10" fill="{blue}" opacity="0.8"/>
      <rect x="14" y="18" width="36" height="28" fill="none" stroke="{fg2}" stroke-width="1.5"/>
    '''

    icons["options_schematic"] = f'''
      <rect x="10" y="12" width="38" height="32" rx="3" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <rect x="10" y="12" width="38" height="8" rx="2" fill="{fg2}"/>
      <path d="M16 28 L22 33 L16 38 M25 38 H33" fill="none" stroke="{ink}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="46" cy="45" r="10" fill="{fg}" stroke="{ink}" stroke-width="2"/>
      <circle cx="46" cy="45" r="4" fill="{blue}"/>
    '''

    icons["preference"] = icons["options_schematic"]

    icons["unit_mm"] = f'''
      <rect x="10" y="18" width="44" height="28" rx="4" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <path d="M16 39 V26 L21 34 L26 26 V39 M34 39 V26 L39 34 L44 26 V39" fill="none" stroke="{bdark}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
    '''

    icons["icon_pcbcalculator"] = f'''
      <rect x="14" y="8" width="36" height="48" rx="4" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <rect x="20" y="14" width="24" height="11" rx="2" fill="{blue}"/>
      <g fill="{fg2}">
        <rect x="20" y="30" width="6" height="6" rx="1"/>
        <rect x="29" y="30" width="6" height="6" rx="1"/>
        <rect x="38" y="30" width="6" height="6" rx="1"/>
        <rect x="20" y="40" width="6" height="6" rx="1"/>
        <rect x="29" y="40" width="6" height="6" rx="1"/>
        <rect x="38" y="40" width="6" height="6" rx="1" fill="{orange}"/>
      </g>
    '''

    # --- 13. KiCAD専用項目 (FusionになくてKiCADにしかない機能・ユーティリティの隣) ---
    # Primary face of the "KiCAD" group: Global Label with KiCAD royal-blue badge ("Ki" vector paths)
    icons["add_glabel"] = f'''
      <path d="M8 22 H40 L54 33 L40 44 H8 Z" fill="{kicad}" stroke="{kdark}" stroke-width="2.5" stroke-linejoin="round"/>
      <path d="M16 26 V40 M25 26 L17 33 L25 40 M32 31 V40" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="32" cy="27" r="1.7" fill="#FFFFFF"/>
      <circle cx="50" cy="14" r="9" fill="{orange}"/>
      <path d="M50 10 V18 M46 14 H54" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round"/>
    '''

    # Hierarchical Label ("H" vector path)
    icons["add_hierarchical_label"] = f'''
      <path d="M10 22 H40 L54 32 L40 42 H10 Z" fill="{amber}" stroke="{orange}" stroke-width="2.5" stroke-linejoin="round"/>
      <path d="M21 26 V38 M33 26 V38 M21 32 H33" fill="none" stroke="{ink}" stroke-width="3.2" stroke-linecap="round"/>
    '''

    # Hierarchical Subsheet
    icons["add_hierarchical_subsheet"] = f'''
      <rect x="12" y="14" width="40" height="36" rx="3" fill="{paper}" stroke="{kicad}" stroke-width="3"/>
      <rect x="12" y="14" width="40" height="10" rx="2" fill="{kicad}"/>
      <path d="M6 34 H16 M48 34 H58" stroke="{orange}" stroke-width="3.5" stroke-linecap="round"/>
    '''

    # Sheet Pin
    icons["add_hierar_pin"] = f'''
      <rect x="10" y="14" width="24" height="36" rx="2" fill="{paper}" stroke="{kicad}" stroke-width="2.5"/>
      <path d="M34 25 H48 L56 32 L48 39 H34 Z" fill="{amber}" stroke="{orange}" stroke-width="2.2" stroke-linejoin="round"/>
    '''

    # Bus Wire Entry
    icons["add_line2bus"] = f'''
      <line x1="46" y1="10" x2="46" y2="54" stroke="{kicad}" stroke-width="7" stroke-linecap="round"/>
      <path d="M12 20 H26 L44 38" fill="none" stroke="{green}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
    '''

    # Netclass Directive Label (pure vector)
    icons["add_line_label"] = f'''
      <line x1="8" y1="46" x2="44" y2="46" stroke="{blue}" stroke-width="3.5" stroke-linecap="round"/>
      <circle cx="24" cy="46" r="5" fill="{orange}"/>
      <rect x="24" y="13" width="30" height="19" rx="4" fill="{kicad}"/>
      <path d="M34 18 C30 18, 29 27, 34 27 M39 18 V27 H44 M49 18 H47 C46 18, 46 22, 48 22 C50 22, 50 27, 47 27" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
      <line x1="24" y1="41" x2="34" y2="32" stroke="{orange}" stroke-width="2.5"/>
    '''

    # Rule Area
    icons["add_dashed_line"] = f'''
      <polygon points="14,16 48,12 54,48 12,46" fill="{orange}" fill-opacity="0.22" stroke="{orange}" stroke-width="3" stroke-dasharray="6 4"/>
      <circle cx="14" cy="16" r="3.5" fill="{kicad}"/>
      <circle cx="48" cy="12" r="3.5" fill="{kicad}"/>
      <circle cx="54" cy="48" r="3.5" fill="{kicad}"/>
      <circle cx="12" cy="46" r="3.5" fill="{kicad}"/>
    '''

    # Text Box ("T" vector path)
    icons["add_textbox"] = f'''
      <rect x="10" y="14" width="44" height="36" rx="3" fill="{paper}" fill-opacity="0.18" stroke="{kicad}" stroke-width="3"/>
      <path d="M21 23 H43 M32 23 V42" fill="none" stroke="{fg}" stroke-width="4.2" stroke-linecap="round"/>
    '''

    # Table
    icons["table"] = f'''
      <rect x="10" y="12" width="44" height="40" rx="2" fill="none" stroke="{kicad}" stroke-width="3"/>
      <line x1="10" y1="24" x2="54" y2="24" stroke="{kicad}" stroke-width="2.5"/>
      <line x1="10" y1="38" x2="54" y2="38" stroke="{fg}" stroke-width="2"/>
      <line x1="25" y1="12" x2="25" y2="52" stroke="{fg}" stroke-width="2"/>
      <line x1="40" y1="12" x2="40" y2="52" stroke="{fg}" stroke-width="2"/>
    '''

    # Image
    icons["image"] = f'''
      <rect x="10" y="12" width="44" height="40" rx="3" fill="{paper}" stroke="{kicad}" stroke-width="2.5"/>
      <circle cx="22" cy="24" r="4.5" fill="{amber}"/>
      <polygon points="14,48 28,30 38,42 44,35 50,48" fill="{green}" stroke="{gdark}" stroke-width="1.5"/>
    '''

    # CvPcb (Assign Footprints)
    icons["icon_cvpcb"] = f'''
      <rect x="10" y="14" width="18" height="36" rx="2" fill="{paper}" stroke="{fg2}" stroke-width="2"/>
      <rect x="36" y="14" width="18" height="36" rx="2" fill="{kicad}" stroke="{kdark}" stroke-width="2"/>
      <path d="M22 32 H42" stroke="{orange}" stroke-width="4" stroke-linecap="round"/>
      <polygon points="46,32 37,26 37,38" fill="{orange}"/>
    '''

    # Update Schematic from PCB
    icons["update_sch_from_pcb"] = f'''
      <rect x="8" y="22" width="22" height="28" rx="3" fill="{green}" stroke="{gdark}" stroke-width="2.2"/>
      <rect x="34" y="14" width="22" height="30" rx="3" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <path d="M20 20 C22 10, 34 8, 42 14" fill="none" stroke="{kicad}" stroke-width="3.5" stroke-linecap="round"/>
      <polygon points="46,16 37,16 42,9" fill="{kicad}"/>
    '''

    # Hidden Pins
    icons["hidden_pin"] = f'''
      <line x1="10" y1="32" x2="36" y2="32" stroke="{kicad}" stroke-width="4" stroke-dasharray="5 4"/>
      <circle cx="42" cy="32" r="7" fill="none" stroke="{orange}" stroke-width="3.5"/>
    '''

    # 3D Viewer
    icons["icon_3d"] = f'''
      <polygon points="32,8 54,20 32,32 10,20" fill="{green}" stroke="{gdark}" stroke-width="2"/>
      <polygon points="10,20 32,32 32,56 10,44" fill="{kicad}" stroke="{kdark}" stroke-width="2"/>
      <polygon points="54,20 32,32 32,56 54,44" fill="{blue}" stroke="{bdark}" stroke-width="2"/>
    '''

    # --- 14. Fusion PCB (Pcbnew) Icons ---
    # Switch to Schematic (green diode/schematic box)
    icons["icon_eeschema"] = f'''
      <rect x="10" y="10" width="44" height="44" rx="4" fill="{green}" fill-opacity="0.2" stroke="{green}" stroke-width="3"/>
      <line x1="16" y1="32" x2="26" y2="32" stroke="{green}" stroke-width="3.2" stroke-linecap="round"/>
      <polygon points="26,22 26,42 40,32" fill="{green}"/>
      <line x1="40" y1="22" x2="40" y2="42" stroke="{green}" stroke-width="3.2" stroke-linecap="round"/>
      <line x1="40" y1="32" x2="48" y2="32" stroke="{green}" stroke-width="3.2" stroke-linecap="round"/>
    '''

    # Via (silver donut ring like Fusion)
    icons["add_via"] = f'''
      <circle cx="32" cy="32" r="20" fill="{paper}" stroke="{fg2}" stroke-width="2.5"/>
      <circle cx="32" cy="32" r="9" fill="{ink}" stroke="{fg2}" stroke-width="2"/>
    '''

    # Route track (blue angled trace + end pads)
    icons["add_tracks"] = f'''
      <path d="M12 14 H24 L40 44 H52" fill="none" stroke="{blue}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="12" cy="14" r="5" fill="{paper}" stroke="{blue}" stroke-width="2.5"/>
      <circle cx="52" cy="44" r="5" fill="{paper}" stroke="{blue}" stroke-width="2.5"/>
    '''

    # Quick route / Ratsnest (orange hub + blue fan-out)
    icons["general_ratsnest"] = f'''
      <path d="M14 18 L32 32 L50 16 M32 32 L22 50 M32 32 L48 48" fill="none" stroke="{blue}" stroke-width="3.5" stroke-linecap="round"/>
      <circle cx="32" cy="32" r="6.5" fill="{amber}" stroke="{orange}" stroke-width="2"/>
      <circle cx="14" cy="18" r="3.5" fill="{paper}"/>
      <circle cx="50" cy="16" r="3.5" fill="{paper}"/>
      <circle cx="22" cy="50" r="3.5" fill="{paper}"/>
      <circle cx="48" cy="48" r="3.5" fill="{paper}"/>
    '''

    # Copper Pour / Zone (cyan pentagon like Fusion)
    icons["add_zone"] = f'''
      <polygon points="32,10 54,26 46,52 18,52 10,26" fill="{blue}" stroke="{bdark}" stroke-width="2.5" stroke-linejoin="round"/>
    '''

    # Fill Zone (cyan pentagon + diagonal hatch)
    icons["fill_zone"] = f'''
      <polygon points="32,10 54,26 46,52 18,52 10,26" fill="{blue}" fill-opacity="0.35" stroke="{blue}" stroke-width="3" stroke-linejoin="round"/>
      <path d="M18 38 L38 18 M24 46 L46 24 M34 50 L48 36" stroke="{blue}" stroke-width="2.8" stroke-linecap="round"/>
    '''

    # Ripup / Unroute / Cleanup tracks (blue trace + red X)
    icons["cleanup_tracks_and_vias"] = f'''
      <path d="M12 14 H24 L42 46 H52" fill="none" stroke="{blue}" stroke-width="4" stroke-linecap="round"/>
      <circle cx="12" cy="14" r="4.5" fill="{paper}" stroke="{blue}" stroke-width="2"/>
      <circle cx="52" cy="46" r="4.5" fill="{paper}" stroke="{blue}" stroke-width="2"/>
      <path d="M26 22 L42 38 M42 22 L26 38" stroke="{red}" stroke-width="4.5" stroke-linecap="round"/>
    '''

    # Measure (yellow ruler like Fusion)
    icons["measurement"] = f'''
      <rect x="8" y="22" width="48" height="20" rx="2.5" fill="{amber}" stroke="{orange}" stroke-width="2.2"/>
      <path d="M16 22 V31 M24 22 V28 M32 22 V33 M40 22 V28 M48 22 V31" stroke="{ink}" stroke-width="2.4" stroke-linecap="round"/>
    '''

    # Aligned Dimension (two vertical bars + blue double arrow like Fusion)
    icons["add_aligned_dimension"] = f'''
      <line x1="12" y1="12" x2="12" y2="52" stroke="{fg}" stroke-width="3" stroke-linecap="round"/>
      <line x1="52" y1="12" x2="52" y2="52" stroke="{fg}" stroke-width="3" stroke-linecap="round"/>
      <line x1="16" y1="32" x2="48" y2="32" stroke="{blue}" stroke-width="3.2"/>
      <polygon points="14,32 23,26 23,38" fill="{blue}"/>
      <polygon points="50,32 41,26 41,38" fill="{blue}"/>
    '''

    # DRC (caliper + green check like Fusion)
    icons["drc"] = f'''
      <path d="M12 16 H48 M20 16 V32 M36 16 V28" fill="none" stroke="{fg}" stroke-width="3.5" stroke-linecap="round"/>
      <circle cx="20" cy="36" r="6" fill="none" stroke="{fg}" stroke-width="3"/>
      <path d="M28 44 L37 53 L54 34" fill="none" stroke="{green}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
    '''

    # Board Setup / DRC Rules (caliper + blue gear like Fusion)
    icons["options_board"] = f'''
      <path d="M10 16 H46 M18 16 V32 M34 16 V26" fill="none" stroke="{fg}" stroke-width="3.5" stroke-linecap="round"/>
      <circle cx="18" cy="36" r="6" fill="none" stroke="{fg}" stroke-width="3"/>
      <circle cx="44" cy="43" r="11" fill="{blue}" stroke="{bdark}" stroke-width="2"/>
      <circle cx="44" cy="43" r="4.5" fill="{paper}"/>
    '''

    # Gerber / CAM Export (PCB traces + blue export arrow like Fusion)
    icons["gerber_file"] = f'''
      <rect x="10" y="10" width="34" height="42" rx="3" fill="{paper}" fill-opacity="0.2" stroke="{fg2}" stroke-width="2.5"/>
      <path d="M18 18 V32 L26 40 M28 18 V28" fill="none" stroke="{fg}" stroke-width="2.6" stroke-linecap="round"/>
      <circle cx="18" cy="18" r="3" fill="{fg}"/>
      <circle cx="28" cy="28" r="3" fill="{fg}"/>
      <path d="M34 42 H52" stroke="{blue}" stroke-width="4.5" stroke-linecap="round"/>
      <polygon points="58,42 47,34 47,50" fill="{blue}"/>
    '''

    # Python / Automation script console (>PY)
    icons["py_script"] = f'''
      <rect x="10" y="14" width="44" height="36" rx="4" fill="{paper}" stroke="{fg2}" stroke-width="2.2"/>
      <path d="M18 26 L26 32 L18 38 M30 38 H44" fill="none" stroke="{ink}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
    '''

    # Footprint / Module place (IC footprint + green plus)
    icons["module"] = f'''
      <rect x="14" y="14" width="26" height="26" rx="3" fill="{paper}" stroke="{fg2}" stroke-width="2.5"/>
      <path d="M8 21 H14 M8 33 H14 M40 21 H46 M40 33 H46" stroke="{amber}" stroke-width="3.5" stroke-linecap="round"/>
      <circle cx="45" cy="45" r="12" fill="{green}" stroke="{gdark}" stroke-width="2"/>
      <path d="M45 39 V51 M39 45 H51" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round"/>
    '''

    # Flip board / footprint (top red <-> bottom blue)
    icons["flip_board"] = f'''
      <rect x="10" y="14" width="20" height="36" rx="3" fill="{red}" stroke="#B91C1C" stroke-width="2"/>
      <rect x="34" y="14" width="20" height="36" rx="3" fill="{blue}" stroke="{bdark}" stroke-width="2"/>
      <path d="M22 32 H42" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round"/>
      <polygon points="46,32 38,26 38,38" fill="#FFFFFF"/>
      <polygon points="18,32 26,26 26,38" fill="#FFFFFF"/>
    '''

    # Lock / Unlock
    icons["lock_unlock"] = f'''
      <path d="M22 28 V20 A10 10 0 0 1 42 20 V28" fill="none" stroke="{fg}" stroke-width="4" stroke-linecap="round"/>
      <rect x="16" y="28" width="32" height="24" rx="4" fill="{amber}" stroke="{orange}" stroke-width="2.2"/>
      <circle cx="32" cy="40" r="3.5" fill="{ink}"/>
    '''

    # Keepout / Rule Area (PCB)
    icons["add_keepout_area"] = f'''
      <polygon points="12,16 50,12 52,50 14,48" fill="{red}" fill-opacity="0.22" stroke="{red}" stroke-width="3" stroke-dasharray="6 4"/>
      <path d="M20 44 L44 20 M28 46 L48 26" stroke="{red}" stroke-width="2.5" stroke-linecap="round"/>
    '''

    # Length Tuner (meander trace)
    icons["ps_tune_length"] = f'''
      <path d="M8 32 H16 V16 H26 V48 H36 V16 H46 V32 H56" fill="none" stroke="{kicad}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
    '''

    # Differential Pair routing
    icons["ps_diff_pair"] = f'''
      <path d="M10 18 H22 L38 40 H54" fill="none" stroke="{kicad}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M10 28 H18 L34 50 H54" fill="none" stroke="{blue}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
    '''

    # Export STEP / 3D
    icons["export_step"] = f'''
      <polygon points="28,10 46,20 28,30 10,20" fill="{green}" stroke="{gdark}" stroke-width="2"/>
      <polygon points="10,20 28,30 28,50 10,40" fill="{kicad}" stroke="{kdark}" stroke-width="2"/>
      <polygon points="46,20 28,30 28,50 46,40" fill="{blue}" stroke="{bdark}" stroke-width="2"/>
      <path d="M38 44 H54" stroke="{orange}" stroke-width="4.5" stroke-linecap="round"/>
      <polygon points="60,44 49,36 49,52" fill="{orange}"/>
    '''

    # PCB Target
    icons["add_pcb_target"] = f'''
      <circle cx="32" cy="32" r="18" fill="none" stroke="{kicad}" stroke-width="3"/>
      <path d="M32 8 V56 M8 32 H56" stroke="{fg}" stroke-width="2.8" stroke-linecap="round"/>
      <circle cx="32" cy="32" r="6" fill="{orange}"/>
    '''

    # Teardrops
    icons["teardrop_rect_sizes"] = f'''
      <path d="M10 32 H26 L40 20 A14 14 0 1 1 40 44 L26 32 Z" fill="{kicad}" stroke="{kdark}" stroke-width="2.5" stroke-linejoin="round"/>
      <circle cx="42" cy="32" r="6" fill="{paper}"/>
    '''

    return icons


# Map KiCad archive icon basenames to our canonical SVG icon names
ICON_ALIASES = {
    "icon_pcbnew": ["icon_pcbnew", "icon_pcbnew_24", "icon_pcbnew_32", "export_to_pcbnew"],
    "update_pcb_from_sch": ["update_pcb_from_sch"],
    "edit": ["edit", "part_properties"],
    "net_highlight_schematic": ["net_highlight_schematic", "net_highlight"],
    "grid": ["grid"],
    "directory_open": ["directory_open", "open_project"],
    "save": ["save", "save_all"],
    "zoom_fit_in_page": ["zoom_fit_in_page", "zoom_fit_to_objects", "zoom_auto_fit_in_page"],
    "zoom_in": ["zoom_in"],
    "zoom_out": ["zoom_out"],
    "zoom_area": ["zoom_area"],
    "hierarchy_nav": ["hierarchy_nav"],
    "list_nets": ["list_nets", "list_nets_16"],
    "copy": ["copy"],
    "paste": ["paste"],
    "duplicate": ["duplicate"],
    "trash": ["trash", "general_deletions", "delete_cursor"],
    "add_component": ["add_component", "add_symbol_to_schematic"],
    "add_power": ["add_power"],
    "add_line": ["add_line"],
    "add_label": ["add_label"],
    "rename_label": ["rename_label"],
    "layers": ["layers", "layers_manager"],
    "sim_probe": ["sim_probe"],
    "variant": ["variant"],
    "import_sch": ["import_sch"],
    "add_junction": ["add_junction"],
    "add_bus": ["add_bus"],
    "noconn": ["noconn"],
    "simulator": ["simulator"],
    "undo": ["undo"],
    "redo": ["redo"],
    "move": ["move"],
    "rotate_ccw": ["rotate_ccw", "rotate_cw"],
    "mirror_v": ["mirror_v", "mirror_h"],
    "drag": ["drag"],
    "break_line": ["break_line", "slice_line"],
    "exchange": ["exchange"],
    "cursor": ["cursor"],
    "file_bom": ["file_bom", "post_bom"],
    "print_button": ["print_button"],
    "plot": ["plot"],
    "netlist": ["netlist"],
    "add_graphical_segments": ["add_graphical_segments", "lines_any"],
    "text": ["text"],
    "add_arc": ["add_arc"],
    "add_circle": ["add_circle"],
    "add_rectangle": ["add_rectangle"],
    "edit_comp_ref": ["edit_comp_ref"],
    "edit_comp_value": ["edit_comp_value"],
    "spreadsheet": ["spreadsheet"],
    "annotate": ["annotate"],
    "erc": ["erc"],
    "find": ["find", "find_replace"],
    "libedit": ["libedit", "icon_libedit", "icon_libedit_24", "icon_libedit_32"],
    "library_table": ["library_table", "library"],
    "refresh": ["refresh"],
    "module_editor": ["module_editor", "icon_modedit", "icon_modedit_24", "icon_modedit_32"],
    "sheetset": ["sheetset"],
    "options_schematic": ["options_schematic"],
    "preference": ["preference"],
    "unit_mm": ["unit_mm", "unit_inch", "unit_mil"],
    "icon_pcbcalculator": ["icon_pcbcalculator", "icon_pcbcalculator_24"],
    "add_glabel": ["add_glabel"],
    "add_hierarchical_label": ["add_hierarchical_label"],
    "add_hierarchical_subsheet": ["add_hierarchical_subsheet"],
    "add_hierar_pin": ["add_hierar_pin"],
    "add_line2bus": ["add_line2bus"],
    "add_line_label": ["add_line_label"],
    "add_dashed_line": ["add_dashed_line", "add_zone"],
    "add_textbox": ["add_textbox"],
    "table": ["table"],
    "image": ["image"],
    "icon_cvpcb": ["icon_cvpcb", "icon_cvpcb_24"],
    "update_sch_from_pcb": ["update_sch_from_pcb"],
    "hidden_pin": ["hidden_pin"],
    "icon_3d": ["icon_3d"],
    "icon_eeschema": ["icon_eeschema", "icon_eeschema_24", "icon_eeschema_32"],
    "add_via": ["add_via"],
    "add_tracks": ["add_tracks", "width_track_via"],
    "general_ratsnest": ["general_ratsnest"],
    "add_zone": ["add_zone"],
    "fill_zone": ["fill_zone"],
    "cleanup_tracks_and_vias": ["cleanup_tracks_and_vias"],
    "measurement": ["measurement"],
    "add_aligned_dimension": ["add_aligned_dimension"],
    "drc": ["drc"],
    "options_board": ["options_board"],
    "gerber_file": ["gerber_file"],
    "py_script": ["py_script"],
    "module": ["module"],
    "flip_board": ["flip_board", "swap_layer"],
    "lock_unlock": ["lock_unlock"],
    "add_keepout_area": ["add_keepout_area"],
    "ps_tune_length": ["ps_tune_length", "router_len_tuner_setup"],
    "ps_diff_pair": ["ps_diff_pair"],
    "export_step": ["export_step"],
    "add_pcb_target": ["add_pcb_target"],
    "teardrop_rect_sizes": ["teardrop_rect_sizes"],
}


def generate_all():
    (SVG_DIR / "dark").mkdir(parents=True, exist_ok=True)
    (SVG_DIR / "light").mkdir(parents=True, exist_ok=True)
    count = 0
    for theme, palette in PALETTES.items():
        icons = make_icons(palette)
        for name, body in icons.items():
            svg_text = SVG_HEADER + body.strip() + SVG_FOOTER
            out_path = SVG_DIR / theme / f"{name}.svg"
            out_path.write_text(svg_text, encoding="utf-8")
            count += 1
    print(f"Generated {count} SVG files in {SVG_DIR}")


if __name__ == "__main__":
    generate_all()
