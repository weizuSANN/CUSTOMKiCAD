#!/usr/bin/env python3
"""
Fusion Electronics-style Ribbon Bar for KiCad 10 Schematic Editor (Eeschema).

Features:
- 6 switchable top tabs: デザイン | ドキュメント | 検証 | ライブラリ | ユーティリティ | KiCAD
- Always-pinned left "切り替え (2D PCB)" group across all tabs
- Clear Japanese group labels + expandable dropdown menus with descriptions
- Direct Win32 WM_COMMAND dispatch (IME-independent) + hotkey fallback
- Automatic tracking and docking right below Eeschema's menu bar
"""
import ctypes
import sys
import time
from ctypes import wintypes
from pathlib import Path

from PyQt5.QtCore import Qt, QTimer, QSize, QRectF, QByteArray
from PyQt5.QtGui import QIcon, QPixmap, QPainter, QFont
from PyQt5.QtSvg import QSvgRenderer
from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QToolButton,
    QLabel,
    QFrame,
    QMenu,
    QAction,
    QSizePolicy,
    QStackedWidget,
)

ROOT = Path(__file__).resolve().parent.parent
SVG_DARK_DIR = ROOT / "svg" / "sch" / "dark"

# --- Win32 API setup ---
user32 = ctypes.windll.user32
WM_COMMAND = 0x0111
SWP_NOACTIVATE = 0x0010
SWP_NOZORDER = 0x0004
SWP_SHOWWINDOW = 0x0040
GWL_EXSTYLE = -20
GWLP_HWNDPARENT = -8
WS_EX_NOACTIVATE = 0x08000000
WS_EX_TOOLWINDOW = 0x00000080

SetWindowLongPtrW = getattr(user32, "SetWindowLongPtrW", user32.SetWindowLongW)
SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
SetWindowLongPtrW.restype = ctypes.c_ssize_t

class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                ("right", ctypes.c_long), ("bottom", ctypes.c_long)]

class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

# Virtual key map for hotkey fallback
VK_MAP = {
    "ESC": 0x1B, "F6": 0x75, "F8": 0x77, "DELETE": 0x2E,
    "CTRL": 0x11, "SHIFT": 0x10, "ALT": 0x12,
}
for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789":
    VK_MAP[ch] = ord(ch)


def find_eeschema_hwnd():
    """Find the visible KiCad Eeschema main window handle."""
    found = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        if not user32.GetMenu(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length <= 0:
            return True
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value
        if any(k in title for k in ("回路図 エディター", "Schematic Editor")):
            found.append(hwnd)
            return False
        return True

    user32.EnumWindows(cb, 0)
    return found[0] if found else None


def collect_menu_ids(hwnd):
    """Build {menu_item_text_without_shortcut: wID} from live Eeschema window."""
    hmenu = user32.GetMenu(hwnd)
    if not hmenu:
        return {}
    mapping = {}

    def walk(menu):
        cnt = user32.GetMenuItemCount(menu)
        for i in range(cnt):
            buf = ctypes.create_unicode_buffer(256)
            user32.GetMenuStringW(menu, i, buf, 256, 0x400)
            raw = buf.value.replace("&", "")
            sub = user32.GetSubMenu(menu, i)
            if sub:
                walk(sub)
            else:
                mid = user32.GetMenuItemID(menu, i)
                if raw and mid not in (-1, 0, 0xFFFFFFFF):
                    clean = raw.split("\t")[0].strip()
                    mapping[clean] = mid

    walk(hmenu)
    return mapping


def send_hotkey(hwnd, combo: str):
    """Activate Eeschema and send a key combination like 'M', 'Ctrl+Shift+C', 'F6'."""
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.03)
    parts = [p.strip().upper() for p in combo.split("+")]
    vks = [VK_MAP[p] for p in parts if p in VK_MAP]
    if not vks:
        return
    KEYEVENTF_KEYUP = 0x0002
    for vk in vks:
        user32.keybd_event(vk, 0, 0, 0)
    for vk in reversed(vks):
        user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)


def load_svg_icon(name: str, size: int = 32) -> QIcon:
    path = SVG_DARK_DIR / f"{name}.svg"
    if not path.exists():
        return QIcon()
    renderer = QSvgRenderer(QByteArray(path.read_bytes()))
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing, True)
    renderer.render(p, QRectF(0, 0, size, size))
    p.end()
    return QIcon(pm)


# --- Action helper definitions ---
# Each command: dict(icon, title, desc, menu=<substring of Eeschema menu>, hotkey=<fallback key>)
def cmd(icon, title, desc, menu=None, hotkey=None):
    return {"icon": icon, "title": title, "desc": desc, "menu": menu, "hotkey": hotkey}


# Always-pinned left Switch group (present on every tab)
SWITCH_GROUP = {
    "label": "切り替え",
    "buttons": [
        cmd("icon_pcbnew", "2D PCB に切り替え", "対応するPCBレイアウトを作成・起動", menu="PCB エディターに切り替え"),
    ],
    "dropdown": [
        cmd("icon_pcbnew", "2D PCB に切り替え", "PCBエディターを起動/切替", menu="PCB エディターに切り替え"),
        cmd("update_pcb_from_sch", "回路図から基板を更新 (F8)", "回路図の変更をPCBへ反映", menu="回路図から基板を更新"),
        cmd("update_sch_from_pcb", "基板から回路図を更新", "PCBの変更を回路図へ逆同期", menu="基板から回路図を更新"),
    ],
}

DISPLAY_GROUP_DESIGN = {
    "label": "表示",
    "buttons": [
        cmd("edit", "情報 (プロパティ)", "選択したオブジェクトのプロパティを表示 (E)", hotkey="E"),
        cmd("net_highlight_schematic", "配線強調表示", "選択ネットの配線をハイライト / ネットナビゲーター", menu="ネット ナビゲーター"),
        cmd("grid", "グリッド表示", "グリッドの表示/非表示を切替 (F6)", hotkey="F6"),
    ],
    "dropdown": [
        cmd("edit", "情報 / プロパティ編集 (E)", "選択オブジェクトの詳細プロパティを開く", hotkey="E"),
        cmd("net_highlight_schematic", "ネット ナビゲーター", "回路図内のネット一覧を表示して強調", menu="ネット ナビゲーター"),
        cmd("grid", "グリッド表示切替 (F6)", "グリッドの表示ON/OFF", hotkey="F6"),
        cmd("zoom_fit_in_page", "全体表示 (合わせてズーム)", "回路図全体が収まるようズーム", menu="合わせてズーム"),
        cmd("zoom_in", "ズームイン", "拡大表示", menu="ズーム イン"),
        cmd("zoom_out", "ズームアウト", "縮小表示", menu="ズーム アウト"),
    ],
}

LAYERS_GROUP = {
    "label": "レイヤー",
    "buttons": [
        cmd("layers", "レイヤー / 表示パネル", "プロパティ・階層・隠しピン等の表示設定を開く", menu="プロパティ"),
    ],
    "dropdown": [
        cmd("layers", "プロパティ パネル (Ctrl+I)", "選択アイテムの属性パネルを表示/切替", menu="プロパティ"),
        cmd("hierarchy_nav", "階層ナビゲーター (Ctrl+H)", "シート階層ツリーを表示/切替", menu="階層ナビゲーター"),
        cmd("hidden_pin", "非表示ピンを表示", "電源ピン等の隠しピン表示を切替", menu="非表示ピンを表示"),
        cmd("edit_comp_ref", "非表示フィールドを表示", "非表示の部品フィールド表示を切替", menu="非表示フィールドを表示"),
        cmd("erc", "ERCエラー/警告を表示", "ERCマーカーの表示を切替", menu="ERC エラーを表示"),
    ],
}

DISPLAY_WITH_LAYERS = {
    "label": "表示",
    "buttons": [
        cmd("edit", "情報 (プロパティ)", "選択オブジェクトのプロパティを表示 (E)", hotkey="E"),
        cmd("net_highlight_schematic", "配線強調表示", "ネットナビゲーターで配線を強調表示", menu="ネット ナビゲーター"),
        cmd("grid", "グリッド表示", "グリッド表示ON/OFF (F6)", hotkey="F6"),
        cmd("layers", "レイヤー / パネル", "プロパティ・表示パネルを切替", menu="プロパティ"),
    ],
    "dropdown": DISPLAY_GROUP_DESIGN["dropdown"] + LAYERS_GROUP["dropdown"][1:],
}

SELECT_GROUP = {
    "label": "選択",
    "buttons": [
        cmd("cursor", "選択ツール (Esc)", "現在のツールを終了して選択モードへ戻る", hotkey="ESC"),
    ],
    "dropdown": [
        cmd("cursor", "選択モードへ戻る (Esc)", "実行中のコマンドをキャンセル", hotkey="ESC"),
        cmd("cursor", "すべて選択 (Ctrl+A)", "シート上の全オブジェクトを選択", menu="すべて選択"),
        cmd("cursor", "すべて選択解除", "選択状態をクリア", menu="すべて選択解除"),
    ],
}

# --- 6 Tabs Definition ---
TABS_SPEC = [
    (
        "デザイン",
        [
            SWITCH_GROUP,
            DISPLAY_GROUP_DESIGN,
            {
                "label": "編集",
                "buttons": [
                    cmd("copy", "コピー (Ctrl+C)", "選択オブジェクトをコピー", menu="コピー"),
                    cmd("paste", "貼り付け (Ctrl+V)", "コピーしたオブジェクトを貼り付け", menu="貼り付け"),
                    cmd("trash", "削除 (Delete)", "選択オブジェクトを削除", menu="削除"),
                ],
                "dropdown": [
                    cmd("copy", "コピー (Ctrl+C)", "選択項目をクリップボードへコピー", menu="コピー"),
                    cmd("paste", "貼り付け (Ctrl+V)", "クリップボードから貼り付け", menu="貼り付け"),
                    cmd("duplicate", "複製 (Ctrl+Shift+C)", "選択項目をその場で複製", hotkey="Ctrl+Shift+C"),
                    cmd("trash", "削除 (Delete)", "選択項目を削除", menu="削除"),
                    cmd("trash", "インタラクティブ削除ツール", "クリックした項目を連続削除", menu="インタラクティブ削除ツール"),
                ],
            },
            LAYERS_GROUP,
            {
                "label": "配置",
                "buttons": [
                    cmd("add_component", "コンポーネントを配置", "ライブラリから部品シンボルを配置", menu="シンボルを配置"),
                    cmd("add_power", "電源シンボルを配置 (P)", "VCC / GND 等の電源ポートを配置", menu="電源シンボルを配置"),
                ],
                "dropdown": [
                    cmd("add_component", "コンポーネントを配置", "部品シンボルを検索して配置", menu="シンボルを配置"),
                    cmd("add_power", "電源シンボルを配置 (P)", "電源シンボルを配置", menu="電源シンボルを配置"),
                    cmd("add_hierarchical_subsheet", "階層シートを描画 (S)", "サブシートを追加", menu="階層シートを描画"),
                ],
            },
            {
                "label": "接続",
                "buttons": [
                    cmd("add_line", "ネット (ワイヤー) (W)", "ピン間を電気的に接続する配線を引く", menu="ワイヤーをドラッグ"),
                    cmd("rename_label", "ラベル名・リファレンス変更", "選択中のラベル名やリファレンス名を変更 (E)", hotkey="E"),
                    cmd("add_label", "ラベル配置 (L)", "ネットにローカルラベルを配置", menu="ネット ラベルを配置"),
                ],
                "dropdown": [
                    cmd("add_line", "ネット (ワイヤー) (W)", "電気配線を描画", menu="ワイヤーをドラッグ"),
                    cmd("rename_label", "ラベル名・プロパティ変更 (E)", "選択中のネットラベルや部品の名前を変更", hotkey="E"),
                    cmd("add_label", "ネットラベルを配置 (L)", "シート内のネット名を付与", menu="ネット ラベルを配置"),
                    cmd("add_junction", "ジャンクション配置 (J)", "配線交差点に接続点を追加", menu="ジャンクション(接続点)を配置"),
                    cmd("add_bus", "バスを描画 (B)", "複数信号を束ねるバス線を描画", menu="バスを描画"),
                    cmd("noconn", "未接続フラグ (Q)", "意図的な未接続ピンに×マークを配置", menu="空き端子フラグを配置"),
                ],
            },
            {
                "label": "シミュレーション",
                "buttons": [
                    cmd("simulator", "シミュレーター", "SPICE 回路シミュレーターを起動", menu="シミュレーター"),
                    cmd("sim_probe", "動作点電圧を表示", "シミュレーションの動作点電圧表示を切替", menu="動作点の電圧を表示"),
                ],
                "dropdown": [
                    cmd("simulator", "SPICE シミュレーター", "過渡解析・AC解析等を実行", menu="シミュレーター"),
                    cmd("sim_probe", "動作点の電圧を表示", "回路図上にDC動作点電圧を表示", menu="動作点の電圧を表示"),
                    cmd("sim_probe", "動作点の電流を表示", "回路図上にDC動作点電流を表示", menu="動作点の電流を表示"),
                ],
            },
            {
                "label": "やり直し",
                "buttons": [
                    cmd("undo", "元に戻す (Ctrl+Z)", "直前の操作を取り消す", menu="元に戻す"),
                    cmd("redo", "やり直し (Ctrl+Y)", "取り消した操作をやり直す", menu="やり直し"),
                ],
                "dropdown": [
                    cmd("undo", "元に戻す (Ctrl+Z)", "操作を1つ戻す", menu="元に戻す"),
                    cmd("redo", "やり直し (Ctrl+Y)", "戻した操作をやり直す", menu="やり直し"),
                ],
            },
            {
                "label": "修正",
                "buttons": [
                    cmd("move", "移動 (M)", "選択オブジェクトを移動", hotkey="M"),
                    cmd("rotate_ccw", "回転 (R)", "選択オブジェクトを90度回転", hotkey="R"),
                ],
                "dropdown": [
                    cmd("move", "移動 (M)", "選択項目を移動", hotkey="M"),
                    cmd("rotate_ccw", "回転 (R)", "選択項目を反時計回りに90度回転", hotkey="R"),
                    cmd("mirror_v", "左右反転 / ミラー (Y)", "選択項目を左右反転", hotkey="Y"),
                    cmd("drag", "配線ごとドラッグ (G)", "接続配線を保ったまま移動", hotkey="G"),
                    cmd("exchange", "シンボルを変更...", "配置済み部品を別シンボルへ差し替え", menu="シンボルを変更"),
                ],
            },
            SELECT_GROUP,
        ],
    ),
    (
        "ドキュメント",
        [
            SWITCH_GROUP,
            DISPLAY_WITH_LAYERS,
            {
                "label": "アセンブリ バリアント",
                "buttons": [
                    cmd("variant", "バリアントを追加", "新しいアセンブリバリアントを作成", menu="新しいデザイン バリアントを追加"),
                ],
                "dropdown": [
                    cmd("variant", "新しいバリアントを追加...", "実装構成のバリエーションを作成", menu="新しいデザイン バリアントを追加"),
                    cmd("variant", "バリアントの説明を編集...", "バリアント情報を編集", menu="バリアントの説明を編集"),
                    cmd("variant", "未実装 (DNP) を切替", "選択部品を未実装(DNP)に設定", menu="'未実装(DNP)'"),
                ],
            },
            {
                "label": "インポート",
                "buttons": [
                    cmd("import_sch", "インポート", "他CAD回路図やグラフィックスを取り込み", menu="グラフィックス..."),
                ],
                "dropdown": [
                    cmd("import_sch", "グラフィックスをインポート...", "DXF/SVG等の図形を取り込み", menu="グラフィックス..."),
                    cmd("import_sch", "KiCad以外の回路図...", "Eagle/Altium等の回路図を変換読込", menu="KiCad以外の回路図"),
                    cmd("import_sch", "フットプリント割り当て...", "CMPファイルからフットプリント読込", menu="フットプリント割り当て..."),
                ],
            },
            {
                "label": "出力",
                "buttons": [
                    cmd("file_bom", "部品表 (BOM) を生成", "部品リスト(CSV等)を出力", menu="部品表(BOM)を生成"),
                    cmd("print_button", "印刷 (Ctrl+P)", "回路図を印刷", menu="印刷"),
                    cmd("plot", "プロット (PDF/SVG出力)", "PDF・SVG・DXF等で回路図を出力", menu="プロット"),
                ],
                "dropdown": [
                    cmd("file_bom", "部品表 (BOM) を生成...", "最新形式のBOMを出力", menu="部品表(BOM)を生成"),
                    cmd("print_button", "印刷 (Ctrl+P)", "プリンターで印刷", menu="印刷"),
                    cmd("plot", "プロット (PDF/SVG)...", "ドキュメント用にPDF等へ書き出し", menu="プロット"),
                    cmd("netlist", "ネットリストをエクスポート...", "SPICE/KiCadネットリストを書き出し", menu="ネットリスト"),
                ],
            },
            {
                "label": "描画",
                "buttons": [
                    cmd("add_graphical_segments", "線を描画", "注釈用のグラフィック線を描画", menu="線を描画"),
                    cmd("text", "テキストを描画", "回路図上に文字テキストを配置", menu="テキストを描画"),
                    cmd("add_arc", "円弧を描画", "グラフィック円弧を描画", menu="円弧を描画"),
                    cmd("add_circle", "円を描画", "グラフィック円を描画", menu="円を描画"),
                    cmd("add_rectangle", "矩形を描画", "グラフィック四角形を描画", menu="矩形を描画"),
                ],
                "dropdown": [
                    cmd("add_graphical_segments", "線を描画", "直線・折れ線を描画", menu="線を描画"),
                    cmd("text", "テキストを描画", "文字注記を配置", menu="テキストを描画"),
                    cmd("add_arc", "円弧を描画", "円弧を描画", menu="円弧を描画"),
                    cmd("add_circle", "円を描画", "円を描画", menu="円を描画"),
                    cmd("add_rectangle", "矩形を描画", "枠線・四角形を描画", menu="矩形を描画"),
                ],
            },
            {
                "label": "属性",
                "buttons": [
                    cmd("edit_comp_ref", "リファレンス編集 (U)", "選択部品のR1/C1等の番号を編集", hotkey="U"),
                    cmd("edit_comp_value", "値 (Value) 編集 (V)", "選択部品の定数(10k等)を編集", hotkey="V"),
                    cmd("spreadsheet", "フィールド一括編集", "全部品の属性を表形式で一括編集", menu="シンボル フィールドを一括編集"),
                ],
                "dropdown": [
                    cmd("edit_comp_ref", "リファレンス編集 (U)", "選択部品の記号番号を編集", hotkey="U"),
                    cmd("edit_comp_value", "値編集 (V)", "選択部品の値を編集", hotkey="V"),
                    cmd("spreadsheet", "シンボル フィールド一括編集...", "BOM属性やフットプリントを表で編集", menu="シンボル フィールドを一括編集"),
                ],
            },
            {
                "label": "再番号付け",
                "buttons": [
                    cmd("annotate", "回路図をアノテーション", "部品番号(R?, C?)を自動で連番付与", menu="回路図をアノテーション"),
                ],
                "dropdown": [
                    cmd("annotate", "回路図をアノテーション...", "全部品のリファレンス番号を自動採番", menu="回路図をアノテーション"),
                    cmd("annotate", "アノテーションの増分...", "番号を一括でオフセット加算", menu="アノテーションの増分"),
                ],
            },
            SELECT_GROUP,
        ],
    ),
    (
        "検証",
        [
            SWITCH_GROUP,
            DISPLAY_WITH_LAYERS,
            {
                "label": "検証",
                "buttons": [
                    cmd("erc", "ERC (電気ルールチェック)", "未接続ピンや電源衝突などを自動検査", menu="エレクトリカル ルール チェッカー"),
                    cmd("find", "検索 (Ctrl+F)", "部品・ネット・テキストを検索", menu="検索"),
                    cmd("list_nets", "ネット ナビゲーター", "全ネットの接続先を一覧確認", menu="ネット ナビゲーター"),
                ],
                "dropdown": [
                    cmd("erc", "ERC 実行 (Ctrl+Shift+D)", "電気ルールチェッカーを実行", menu="エレクトリカル ルール チェッカー"),
                    cmd("find", "検索 (Ctrl+F)", "回路図内を検索", menu="検索"),
                    cmd("find", "検索と置換 (Ctrl+Alt+F)", "テキストを一括置換", menu="検索と置換"),
                    cmd("list_nets", "ネット ナビゲーター", "ネット接続一覧パネルを開く", menu="ネット ナビゲーター"),
                    cmd("exchange", "ライブラリとシンボルを比較", "配置シンボルとライブラリの差分確認", menu="ライブラリとシンボルを比較"),
                ],
            },
            SELECT_GROUP,
        ],
    ),
    (
        "ライブラリ",
        [
            SWITCH_GROUP,
            {
                "label": "ライブラリ",
                "buttons": [
                    cmd("libedit", "シンボル エディター", "部品シンボルを作成・編集", menu="シンボル エディター"),
                    cmd("library_table", "シンボル ライブラリ管理", "使用するシンボルライブラリを追加・管理", menu="シンボル ライブラリを管理"),
                    cmd("refresh", "ライブラリから更新", "配置済みシンボルを最新ライブラリへ更新", menu="ライブラリからシンボルを更新"),
                    cmd("exchange", "シンボルを変更", "配置済み部品を別シンボルへ置換", menu="シンボルを変更"),
                    cmd("module_editor", "ライブラリ ブラウザー", "シンボルライブラリを一覧閲覧", menu="シンボル ライブラリ ブラウザー"),
                ],
                "dropdown": [
                    cmd("libedit", "シンボル エディター", "シンボル作成・編集画面を開く", menu="シンボル エディター"),
                    cmd("library_table", "シンボル ライブラリを管理...", "グローバル/プロジェクトのライブラリ設定", menu="シンボル ライブラリを管理"),
                    cmd("refresh", "ライブラリからシンボルを更新...", "変更されたシンボル定義を再反映", menu="ライブラリからシンボルを更新"),
                    cmd("exchange", "シンボルを変更...", "選択部品のシンボルを差し替え", menu="シンボルを変更"),
                    cmd("plot", "シンボルをエクスポート...", "回路図内シンボルをライブラリへ書き出し", menu="シンボル..."),
                ],
            },
        ],
    ),
    (
        "ユーティリティ",
        [
            SWITCH_GROUP,
            DISPLAY_WITH_LAYERS,
            {
                "label": "自動化・設定",
                "buttons": [
                    cmd("options_schematic", "回路図の設定", "ネットクラス・ERCルール・書式設定", menu="回路図の設定"),
                    cmd("sheetset", "ページ設定", "用紙サイズ・表題欄の設定", menu="ページ設定"),
                    cmd("icon_pcbcalculator", "計算機ツール", "配線幅・抵抗分圧・インピーダンス計算", menu="計算機 ツール"),
                ],
                "dropdown": [
                    cmd("options_schematic", "回路図の設定...", "プロジェクトの回路図ルール設定", menu="回路図の設定"),
                    cmd("sheetset", "ページ設定...", "シートサイズ・リビジョン・タイトル編集", menu="ページ設定"),
                    cmd("icon_pcbcalculator", "KiCad 計算機ツール", "電子回路・基板設計の計算ツール起動", menu="計算機 ツール"),
                ],
            },
            {
                "label": "アドイン・環境",
                "buttons": [
                    cmd("preference", "環境設定 (Ctrl+,)", "KiCadのテーマ・操作・ホットキー設定", menu="設定..."),
                    cmd("refresh", "プラグインを更新", "外部プラグインを再読み込み", menu="プラグインを更新"),
                ],
                "dropdown": [
                    cmd("preference", "環境設定 (Ctrl+,)", "KiCad全体の設定ダイアログを開く", menu="設定..."),
                    cmd("refresh", "プラグインを更新", "アクションプラグインを再読込", menu="プラグインを更新"),
                    cmd("options_schematic", "パスを設定...", "環境変数・ライブラリパス設定", menu="パスを設定"),
                ],
            },
            SELECT_GROUP,
        ],
    ),
    (
        "KiCAD",
        [
            SWITCH_GROUP,
            {
                "label": "階層・ラベル",
                "buttons": [
                    cmd("add_glabel", "グローバルラベル (Ctrl+L)", "全シート間で共通接続するラベルを配置", menu="グローバル ラベルを配置"),
                    cmd("add_hierarchical_label", "階層ラベル (H)", "親子シート間を接続する階層ラベルを配置", menu="階層ラベルを配置"),
                    cmd("add_hierarchical_subsheet", "階層シート (S)", "別ファイルのサブ回路図シートを配置", menu="階層シートを描画"),
                    cmd("add_hierar_pin", "シートピン配置", "階層シートの外部接続ピンを配置", menu="シートからピンを配置"),
                ],
                "dropdown": [
                    cmd("add_glabel", "グローバルラベル (Ctrl+L)", "全階層で共通のネットラベル", menu="グローバル ラベルを配置"),
                    cmd("add_hierarchical_label", "階層ラベル (H)", "サブシートの入出力ポートラベル", menu="階層ラベルを配置"),
                    cmd("add_hierarchical_subsheet", "階層シートを描画 (S)", "階層サブシートを作成", menu="階層シートを描画"),
                    cmd("add_hierar_pin", "シートからピンを配置", "階層ラベルに対応するシートピンを配置", menu="シートからピンを配置"),
                    cmd("refresh", "すべてのシートピンを同期...", "全階層シートのピンを一括同期", menu="すべてのシートピンを同期"),
                ],
            },
            {
                "label": "バス・ルール",
                "buttons": [
                    cmd("add_line2bus", "バスエントリ (Z)", "ワイヤーとバスを斜め接続するエントリ", menu="ワイヤー-バス エントリーを配置"),
                    cmd("add_line_label", "指示ラベル (ネットクラス)", "特定ネットにネットクラス指示を付与", menu="指示ラベルを配置"),
                    cmd("add_dashed_line", "ルール領域", "領域内のネットに設計ルールを一括適用", menu="ルール 領域を描画"),
                ],
                "dropdown": [
                    cmd("add_line2bus", "ワイヤー-バス エントリー (Z)", "バスへの引き出し線を作成", menu="ワイヤー-バス エントリーを配置"),
                    cmd("add_line_label", "指示ラベルを配置", "ネットクラス/差動ペア等の指示を配置", menu="指示ラベルを配置"),
                    cmd("add_dashed_line", "ルール領域を描画", "囲んだ範囲にネットクラスルールを適用", menu="ルール 領域を描画"),
                ],
            },
            {
                "label": "図形・文書",
                "buttons": [
                    cmd("add_textbox", "テキストボックス", "枠付き複数行テキストボックスを配置", menu="テキスト ボックスを描画"),
                    cmd("table", "表を描画", "回路図上にテーブル(表)を配置", menu="表を描画"),
                    cmd("image", "画像を配置", "PNG/JPG等の画像を回路図に貼り付け", menu="画像を配置"),
                ],
                "dropdown": [
                    cmd("add_textbox", "テキストボックスを描画", "枠付き説明欄を配置", menu="テキスト ボックスを描画"),
                    cmd("table", "表を描画", "仕様表やピン表を配置", menu="表を描画"),
                    cmd("image", "画像を配置", "ロゴや参考画像を配置", menu="画像を配置"),
                ],
            },
            {
                "label": "KiCad独自連携",
                "buttons": [
                    cmd("icon_cvpcb", "フットプリント割当 (CvPcb)", "部品ごとにPCBフットプリントを一括割当", menu="フットプリントを割り当て"),
                    cmd("update_sch_from_pcb", "基板から回路図を更新", "PCB側の変更を回路図へ逆反映", menu="基板から回路図を更新"),
                    cmd("hierarchy_nav", "デザインブロック", "再利用可能な回路ブロックパネルを開く", menu="デザインブロック"),
                    cmd("hidden_pin", "非表示ピン表示", "隠し電源ピン等の表示を切替", menu="非表示ピンを表示"),
                    cmd("icon_3d", "3D ビューア (Alt+3)", "基板の3Dプレビューを起動", hotkey="Alt+3"),
                ],
                "dropdown": [
                    cmd("icon_cvpcb", "フットプリントを割り当て (CvPcb)...", "全部品のフットプリントを一覧割当", menu="フットプリントを割り当て"),
                    cmd("update_sch_from_pcb", "基板から回路図を更新...", "PCBの変更をSCHへ逆同期", menu="基板から回路図を更新"),
                    cmd("hierarchy_nav", "デザインブロック パネル", "再利用回路ブロックパネルを表示", menu="デザインブロック"),
                    cmd("hidden_pin", "非表示ピンを表示", "隠しピンの可視性を切替", menu="非表示ピンを表示"),
                    cmd("icon_3d", "3D ビューア (Alt+3)", "3D基板ビューアを開く", hotkey="Alt+3"),
                ],
            },
        ],
    ),
]


class FusionRibbonWindow(QWidget):
    RIBBON_HEIGHT = 87  # Matches Eeschema's 2-row top toolbar (43 + 43 + 1px)

    def __init__(self):
        super().__init__()
        self.target_hwnd = None
        self.menu_ids = {}
        self.last_rect = None

        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.Tool
            | Qt.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.setFixedHeight(self.RIBBON_HEIGHT)
        self.owned_hwnd = None

        self._build_ui()
        self._apply_style()

        # Track Eeschema window at 20 Hz
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._sync_to_eeschema)
        self.timer.start(50)

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # --- Top Tab Strip ---
        tab_bar = QFrame()
        tab_bar.setObjectName("TabBar")
        tab_bar.setFixedHeight(26)
        tb_lay = QHBoxLayout(tab_bar)
        tb_lay.setContentsMargins(10, 0, 10, 0)
        tb_lay.setSpacing(4)

        self.tab_buttons = []
        self.stack = QStackedWidget()
        self.stack.setObjectName("RibbonBody")

        for idx, (tab_name, groups) in enumerate(TABS_SPEC):
            btn = QPushButton(tab_name)
            btn.setObjectName("TabButton")
            btn.setCheckable(True)
            btn.setFocusPolicy(Qt.NoFocus)
            btn.clicked.connect(lambda checked=False, i=idx: self._select_tab(i))
            if tab_name == "KiCAD":
                btn.setProperty("kicadTab", True)
            tb_lay.addWidget(btn)
            self.tab_buttons.append(btn)

            page = self._build_tab_page(groups)
            self.stack.addWidget(page)

        tb_lay.addStretch(1)

        self.status_lbl = QLabel("● KiCad SCH 待機中")
        self.status_lbl.setObjectName("StatusLabel")
        tb_lay.addWidget(self.status_lbl)

        close_btn = QPushButton("×")
        close_btn.setObjectName("CloseBtn")
        close_btn.setFixedSize(22, 22)
        close_btn.setToolTip("Fusion リボンバーを終了")
        close_btn.setFocusPolicy(Qt.NoFocus)
        close_btn.clicked.connect(QApplication.quit)
        tb_lay.addWidget(close_btn)

        root.addWidget(tab_bar)
        root.addWidget(self.stack)

        self._select_tab(0)

    def _build_tab_page(self, groups):
        page = QWidget()
        lay = QHBoxLayout(page)
        lay.setContentsMargins(8, 2, 8, 2)
        lay.setSpacing(0)

        for g_idx, grp in enumerate(groups):
            if g_idx > 0:
                sep = QFrame()
                sep.setObjectName("GroupSep")
                sep.setFrameShape(QFrame.VLine)
                sep.setFixedWidth(1)
                sep.setFixedHeight(50)
                lay.addWidget(sep)

            g_widget = QWidget()
            g_lay = QVBoxLayout(g_widget)
            g_lay.setContentsMargins(6, 2, 6, 1)
            g_lay.setSpacing(0)

            # Row of icon buttons
            btn_row = QHBoxLayout()
            btn_row.setContentsMargins(0, 0, 0, 0)
            btn_row.setSpacing(2)
            for item in grp["buttons"]:
                b = QToolButton()
                b.setObjectName("RibbonBtn")
                b.setIcon(load_svg_icon(item["icon"], 30))
                b.setIconSize(QSize(30, 30))
                b.setFixedSize(38, 38)
                b.setToolTip(f"<b>{item['title']}</b><br>{item['desc']}")
                b.setFocusPolicy(Qt.NoFocus)
                b.clicked.connect(lambda checked=False, c=item: self._execute(c))
                btn_row.addWidget(b)
            g_lay.addLayout(btn_row)

            # Bottom group label with expandable dropdown (▾)
            lbl_btn = QToolButton()
            lbl_btn.setObjectName("GroupLabelBtn")
            lbl_btn.setText(f"{grp['label']} ▾")
            lbl_btn.setFocusPolicy(Qt.NoFocus)
            lbl_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            lbl_btn.setFixedHeight(18)

            menu = QMenu(self)
            menu.setObjectName("RibbonMenu")
            for sub in grp.get("dropdown", grp["buttons"]):
                act = QAction(load_svg_icon(sub["icon"], 20), f"{sub['title']}  —  {sub['desc']}", menu)
                act.triggered.connect(lambda checked=False, c=sub: self._execute(c))
                menu.addAction(act)
            lbl_btn.clicked.connect(
                lambda checked=False, m=menu, w=lbl_btn: m.exec_(w.mapToGlobal(w.rect().bottomLeft()))
            )
            g_lay.addWidget(lbl_btn)
            lay.addWidget(g_widget)

        lay.addStretch(1)
        return page

    def _select_tab(self, idx: int):
        self.stack.setCurrentIndex(idx)
        for i, b in enumerate(self.tab_buttons):
            b.setChecked(i == idx)

    def _apply_style(self):
        self.setStyleSheet("""
            QWidget {
                font-family: "Yu Gothic UI", "Meiryo UI", "Segoe UI", sans-serif;
                color: #E2E8F0;
            }
            #TabBar {
                background-color: #262D36;
                border-bottom: 1px solid #1E242B;
            }
            #TabButton {
                background: transparent;
                border: none;
                border-bottom: 2px solid transparent;
                color: #B0BEC5;
                font-size: 12px;
                padding: 3px 12px 2px 12px;
            }
            #TabButton:hover {
                color: #FFFFFF;
                background-color: #323B46;
            }
            #TabButton:checked {
                color: #FFFFFF;
                font-weight: 600;
                border-bottom: 2px solid #FFFFFF;
            }
            #TabButton[kicadTab="true"]:checked {
                color: #93C5FD;
                border-bottom: 2px solid #4A7CFF;
            }
            #RibbonBody {
                background-color: #313944;
                border-bottom: 1px solid #1E242B;
            }
            #GroupSep {
                background-color: #4A5568;
                margin: 4px 2px 4px 2px;
            }
            #RibbonBtn {
                background: transparent;
                border: 1px solid transparent;
                border-radius: 4px;
                padding: 2px;
            }
            #RibbonBtn:hover {
                background-color: #465261;
                border: 1px solid #64748B;
            }
            #RibbonBtn:pressed {
                background-color: #2563EB;
            }
            #GroupLabelBtn {
                background: transparent;
                border: none;
                border-radius: 3px;
                color: #CBD5E1;
                font-size: 10.5px;
                padding: 0px 4px;
            }
            #GroupLabelBtn:hover {
                background-color: #465261;
                color: #FFFFFF;
            }
            #StatusLabel {
                color: #4ADE80;
                font-size: 10.5px;
                padding-right: 6px;
            }
            #CloseBtn {
                background: transparent;
                border: none;
                color: #94A3B8;
                font-size: 14px;
                border-radius: 3px;
            }
            #CloseBtn:hover {
                background-color: #DC2626;
                color: #FFFFFF;
            }
            QMenu#RibbonMenu {
                background-color: #2B323C;
                border: 1px solid #475569;
                padding: 4px;
            }
            QMenu#RibbonMenu::item {
                padding: 6px 14px 6px 8px;
                color: #E2E8F0;
                font-size: 12px;
            }
            QMenu#RibbonMenu::item:selected {
                background-color: #0284C7;
                color: #FFFFFF;
                border-radius: 3px;
            }
            QToolTip {
                background-color: #1E293B;
                color: #F8FAFC;
                border: 1px solid #475569;
                padding: 4px 6px;
                font-size: 11px;
            }
        """)

    def _execute(self, item: dict):
        if not self.target_hwnd or not user32.IsWindow(self.target_hwnd):
            self.target_hwnd = find_eeschema_hwnd()
            if self.target_hwnd:
                self.menu_ids = collect_menu_ids(self.target_hwnd)
        if not self.target_hwnd:
            return

        menu_key = item.get("menu")
        if menu_key:
            # Refresh menu cache if empty
            if not self.menu_ids:
                self.menu_ids = collect_menu_ids(self.target_hwnd)
            # Exact match first, then substring match
            wid = self.menu_ids.get(menu_key)
            if wid is None:
                for k, v in self.menu_ids.items():
                    if menu_key in k:
                        wid = v
                        break
            if wid is not None:
                user32.PostMessageW(self.target_hwnd, WM_COMMAND, wid, 0)
                return

        hk = item.get("hotkey")
        if hk:
            send_hotkey(self.target_hwnd, hk)

    def _sync_to_eeschema(self):
        hwnd = find_eeschema_hwnd()
        if not hwnd:
            self.target_hwnd = None
            self.menu_ids = {}
            self.status_lbl.setText("● KiCad SCH 待機中")
            self.status_lbl.setStyleSheet("color: #FBBF24; font-size: 10.5px; padding-right: 6px;")
            if self.isVisible():
                self.hide()
            return

        if hwnd != self.target_hwnd:
            self.target_hwnd = hwnd
            self.menu_ids = collect_menu_ids(hwnd)
            self.status_lbl.setText("● KiCad SCH 接続中")
            self.status_lbl.setStyleSheet("color: #4ADE80; font-size: 10.5px; padding-right: 6px;")

        # Hide if Eeschema is minimized
        if user32.IsIconic(hwnd):
            if self.isVisible():
                self.hide()
            return

        my_hwnd = int(self.winId())
        # Attach ribbon as an OS-level owned window of Eeschema so Z-order tracks natively!
        if self.owned_hwnd != hwnd:
            SetWindowLongPtrW(my_hwnd, GWLP_HWNDPARENT, hwnd)
            self.owned_hwnd = hwnd

        # Position right at the top of Eeschema's client area (directly below its menu bar)
        crect = RECT()
        user32.GetClientRect(hwnd, ctypes.byref(crect))
        pt = POINT(0, 0)
        user32.ClientToScreen(hwnd, ctypes.byref(pt))
        width = crect.right - crect.left
        if width < 300:
            return

        if not self.isVisible():
            self.show()
            ex = user32.GetWindowLongW(my_hwnd, GWL_EXSTYLE)
            user32.SetWindowLongW(my_hwnd, GWL_EXSTYLE, ex | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW)

        # Compute physical height matching Eeschema's reserved 2-row top toolbar space
        dpr = self.devicePixelRatioF()
        phys_h = int(self.RIBBON_HEIGHT * dpr)
        top_bars_bottom = 0
        @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        def _measure_cb(ch, _):
            nonlocal top_bars_bottom
            if not user32.IsWindowVisible(ch):
                return True
            r = RECT()
            user32.GetWindowRect(ch, ctypes.byref(r))
            rel_x = r.left - pt.x
            rel_y = r.top - pt.y
            w = r.right - r.left
            h = r.bottom - r.top
            if rel_x <= 2 and rel_y >= 0 and rel_y < int(110 * dpr) and w >= width - 20 and h <= int(65 * dpr):
                top_bars_bottom = max(top_bars_bottom, rel_y + h)
            return True
        user32.EnumChildWindows(hwnd, _measure_cb, 0)
        if top_bars_bottom >= int(70 * dpr):
            phys_h = top_bars_bottom + 1
            self.setFixedHeight(max(78, int(round(phys_h / dpr))))

        rect_key = (pt.x, pt.y, width, phys_h)
        if rect_key != self.last_rect:
            self.last_rect = rect_key
            user32.SetWindowPos(
                my_hwnd,
                0,
                pt.x,
                pt.y,
                width,
                phys_h,
                SWP_NOACTIVATE | SWP_NOZORDER | SWP_SHOWWINDOW,
            )


def acquire_single_instance_mutex():
    """Ensure only one FusionRibbon instance runs at a time."""
    kernel32 = ctypes.windll.kernel32
    mutex = kernel32.CreateMutexW(None, False, "Local\\KiCadFusionSchRibbonMutex")
    ERROR_ALREADY_EXISTS = 183
    if kernel32.GetLastError() == ERROR_ALREADY_EXISTS:
        return None
    return mutex


def main():
    mutex = acquire_single_instance_mutex()
    if mutex is None:
        return
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    win = FusionRibbonWindow()
    # Stay resident in background; auto-appears whenever KiCad SCH opens
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
