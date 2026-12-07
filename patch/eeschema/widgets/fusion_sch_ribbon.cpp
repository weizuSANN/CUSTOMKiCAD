/*
 * Fusion Electronics-style Native 6-Tab Ribbon Bar for KiCad 10 Eeschema
 * Licensed under GPL-3.0-or-later (matching KiCad)
 */

#include <widgets/fusion_sch_ribbon.h>

#include <algorithm>
#include <bitmaps.h>
#include <tool/tool_manager.h>

#include <wx/bmpbuttn.h>
#include <wx/button.h>
#include <wx/menu.h>
#include <wx/simplebook.h>
#include <wx/sizer.h>
#include <wx/statline.h>

namespace
{
const wxColour COL_TAB_BG( 0x26, 0x2D, 0x36 );
const wxColour COL_TAB_ACTIVE_BG( 0x31, 0x39, 0x44 );
const wxColour COL_RIBBON_BG( 0x31, 0x39, 0x44 );
const wxColour COL_HOVER_BG( 0x46, 0x52, 0x61 );
const wxColour COL_SEP( 0x4A, 0x55, 0x68 );
const wxColour COL_TEXT( 0xE2, 0xE8, 0xF0 );
const wxColour COL_TEXT_MUTED( 0xB0, 0xBE, 0xC5 );
const wxColour COL_KICAD_ACCENT( 0x93, 0xC5, 0xFD );
} // namespace


FUSION_SCH_RIBBON::FUSION_SCH_RIBBON( wxWindow* aParent, TOOL_MANAGER* aToolManager ) :
        wxPanel( aParent, wxID_ANY, wxDefaultPosition, wxDefaultSize, wxBORDER_NONE ),
        m_toolManager( aToolManager )
{
    SetBackgroundColour( COL_RIBBON_BG );
    buildUI();
}


void FUSION_SCH_RIBBON::runAction( const std::string& aAction )
{
    if( m_toolManager && !aAction.empty() )
        m_toolManager->RunAction( aAction );
}


void FUSION_SCH_RIBBON::SelectTab( size_t aIndex )
{
    if( !m_book || aIndex >= m_tabButtons.size() )
        return;

    m_activeTab = aIndex;
    m_book->SetSelection( aIndex );
    updateTabStyles();
}


void FUSION_SCH_RIBBON::updateTabStyles()
{
    for( size_t i = 0; i < m_tabButtons.size(); ++i )
    {
        wxButton* btn = m_tabButtons[i];
        bool      active = ( i == m_activeTab );

        btn->SetBackgroundColour( active ? COL_TAB_ACTIVE_BG : COL_TAB_BG );
        if( active )
            btn->SetForegroundColour( m_isKiCadTab[i] ? COL_KICAD_ACCENT : *wxWHITE );
        else
            btn->SetForegroundColour( COL_TEXT_MUTED );

        wxFont font = btn->GetFont();
        font.SetWeight( active ? wxFONTWEIGHT_BOLD : wxFONTWEIGHT_NORMAL );
        btn->SetFont( font );
        btn->Refresh();
    }
}


void FUSION_SCH_RIBBON::buildUI()
{
    // Always-pinned left Switch group (2D PCB)
    const GROUP_SPEC switchGroup = {
        wxString::FromUTF8( "切り替え" ),
        {
            { BITMAPS::icon_pcbnew, wxString::FromUTF8( "2D PCB に切り替え" ),
              wxString::FromUTF8( "対応するPCBレイアウトを作成・起動" ),
              "eeschema.EditorControl.showPcbNew" },
        },
        {
            { BITMAPS::icon_pcbnew, wxString::FromUTF8( "2D PCB に切り替え" ),
              wxString::FromUTF8( "PCBエディターを起動/切替" ),
              "eeschema.EditorControl.showPcbNew" },
            { BITMAPS::update_pcb_from_sch, wxString::FromUTF8( "回路図から基板を更新 (F8)" ),
              wxString::FromUTF8( "回路図の変更をPCBへ反映" ),
              "common.Control.updatePcbFromSchematic" },
            { BITMAPS::update_sch_from_pcb, wxString::FromUTF8( "基板から回路図を更新" ),
              wxString::FromUTF8( "PCBの変更を回路図へ逆同期" ),
              "common.Control.updateSchematicFromPCB" },
        }
    };

    const GROUP_SPEC displayDesign = {
        wxString::FromUTF8( "表示" ),
        {
            { BITMAPS::edit, wxString::FromUTF8( "情報 (プロパティ)" ),
              wxString::FromUTF8( "選択したオブジェクトのプロパティを表示" ),
              "eeschema.InteractiveEdit.properties" },
            { BITMAPS::net_highlight_schematic, wxString::FromUTF8( "配線強調表示" ),
              wxString::FromUTF8( "選択ネットの配線をハイライト" ),
              "eeschema.EditorControl.highlightNetTool" },
            { BITMAPS::grid, wxString::FromUTF8( "グリッド表示" ),
              wxString::FromUTF8( "グリッドの表示/非表示を切替" ),
              "common.Control.toggleGrid" },
        },
        {
            { BITMAPS::edit, wxString::FromUTF8( "情報 / プロパティ編集" ),
              wxString::FromUTF8( "選択オブジェクトの詳細プロパティ" ),
              "eeschema.InteractiveEdit.properties" },
            { BITMAPS::net_highlight_schematic, wxString::FromUTF8( "配線強調表示" ),
              wxString::FromUTF8( "ネットハイライトツール" ),
              "eeschema.EditorControl.highlightNetTool" },
            { BITMAPS::grid, wxString::FromUTF8( "グリッド表示切替" ),
              wxString::FromUTF8( "グリッド表示ON/OFF" ),
              "common.Control.toggleGrid" },
            { BITMAPS::zoom_fit_in_page, wxString::FromUTF8( "全体表示" ),
              wxString::FromUTF8( "回路図全体が収まるようズーム" ),
              "common.Control.zoomFitScreen" },
            { BITMAPS::zoom_in, wxString::FromUTF8( "ズームイン" ),
              wxString::FromUTF8( "拡大表示" ), "common.Control.zoomInCenter" },
            { BITMAPS::zoom_out, wxString::FromUTF8( "ズームアウト" ),
              wxString::FromUTF8( "縮小表示" ), "common.Control.zoomOutCenter" },
        }
    };

    const GROUP_SPEC layersGroup = {
        wxString::FromUTF8( "レイヤー" ),
        {
            { BITMAPS::layers_manager, wxString::FromUTF8( "レイヤー / プロパティパネル" ),
              wxString::FromUTF8( "プロパティ・階層・隠しピン表示を切替" ),
              "common.Control.showProperties" },
        },
        {
            { BITMAPS::layers_manager, wxString::FromUTF8( "プロパティ パネル" ),
              wxString::FromUTF8( "選択アイテムの属性パネル切替" ),
              "common.Control.showProperties" },
            { BITMAPS::hierarchy_nav, wxString::FromUTF8( "階層ナビゲーター" ),
              wxString::FromUTF8( "シート階層ツリー切替" ),
              "eeschema.EditorTool.showHierarchy" },
            { BITMAPS::hidden_pin, wxString::FromUTF8( "非表示ピンを表示" ),
              wxString::FromUTF8( "電源ピン等の隠しピン表示切替" ),
              "eeschema.EditorControl.showHiddenPins" },
            { BITMAPS::edit_comp_ref, wxString::FromUTF8( "非表示フィールドを表示" ),
              wxString::FromUTF8( "非表示フィールド表示切替" ),
              "eeschema.EditorControl.showHiddenFields" },
            { BITMAPS::erc, wxString::FromUTF8( "ERCエラーを表示" ),
              wxString::FromUTF8( "ERCマーカー表示切替" ),
              "eeschema.EditorControl.showERCErrors" },
        }
    };

    GROUP_SPEC displayWithLayers = displayDesign;
    displayWithLayers.buttons.push_back( layersGroup.buttons[0] );
    for( const auto& d : layersGroup.dropdown )
        displayWithLayers.dropdown.push_back( d );

    const GROUP_SPEC selectGroup = {
        wxString::FromUTF8( "選択" ),
        {
            { BITMAPS::cursor, wxString::FromUTF8( "選択ツール" ),
              wxString::FromUTF8( "選択モードへ戻る" ),
              "common.InteractiveSelection.selectionTool" },
        },
        {
            { BITMAPS::cursor, wxString::FromUTF8( "選択モードへ戻る" ),
              wxString::FromUTF8( "現在のツールを終了" ),
              "common.InteractiveSelection.selectionTool" },
            { BITMAPS::cursor, wxString::FromUTF8( "すべて選択" ),
              wxString::FromUTF8( "シート上の全オブジェクトを選択" ),
              "common.Interactive.selectAll" },
            { BITMAPS::cursor, wxString::FromUTF8( "すべて選択解除" ),
              wxString::FromUTF8( "選択状態をクリア" ),
              "common.Interactive.unselectAll" },
        }
    };

    const std::vector<TAB_SPEC> tabs = {
        // 1. デザイン
        {
            wxString::FromUTF8( "デザイン" ), false,
            {
                switchGroup,
                displayDesign,
                {
                    wxString::FromUTF8( "編集" ),
                    {
                        { BITMAPS::copy, wxString::FromUTF8( "コピー" ), wxString::FromUTF8( "選択オブジェクトをコピー" ), "common.Interactive.copy" },
                        { BITMAPS::paste, wxString::FromUTF8( "貼り付け" ), wxString::FromUTF8( "コピーしたオブジェクトを貼り付け" ), "common.Interactive.paste" },
                        { BITMAPS::trash, wxString::FromUTF8( "削除" ), wxString::FromUTF8( "選択オブジェクトを削除" ), "common.Interactive.delete" },
                    },
                    {
                        { BITMAPS::copy, wxString::FromUTF8( "コピー" ), wxString::FromUTF8( "クリップボードへコピー" ), "common.Interactive.copy" },
                        { BITMAPS::paste, wxString::FromUTF8( "貼り付け" ), wxString::FromUTF8( "クリップボードから貼り付け" ), "common.Interactive.paste" },
                        { BITMAPS::duplicate, wxString::FromUTF8( "複製" ), wxString::FromUTF8( "選択項目をその場で複製" ), "common.Interactive.duplicate" },
                        { BITMAPS::trash, wxString::FromUTF8( "削除" ), wxString::FromUTF8( "選択項目を削除" ), "common.Interactive.delete" },
                        { BITMAPS::trash, wxString::FromUTF8( "インタラクティブ削除ツール" ), wxString::FromUTF8( "クリックで連続削除" ), "common.Interactive.deleteTool" },
                    }
                },
                layersGroup,
                {
                    wxString::FromUTF8( "配置" ),
                    {
                        { BITMAPS::add_component, wxString::FromUTF8( "コンポーネントを配置" ), wxString::FromUTF8( "ライブラリから部品シンボルを配置" ), "eeschema.InteractiveDrawing.placeSymbol" },
                        { BITMAPS::add_power, wxString::FromUTF8( "電源シンボルを配置" ), wxString::FromUTF8( "VCC / GND 等の電源ポートを配置" ), "eeschema.InteractiveDrawing.placePowerSymbol" },
                    },
                    {
                        { BITMAPS::add_component, wxString::FromUTF8( "コンポーネントを配置" ), wxString::FromUTF8( "部品シンボルを検索して配置" ), "eeschema.InteractiveDrawing.placeSymbol" },
                        { BITMAPS::add_power, wxString::FromUTF8( "電源シンボルを配置" ), wxString::FromUTF8( "電源シンボルを配置" ), "eeschema.InteractiveDrawing.placePowerSymbol" },
                        { BITMAPS::add_hierarchical_subsheet, wxString::FromUTF8( "階層シートを描画" ), wxString::FromUTF8( "サブシートを追加" ), "eeschema.InteractiveDrawing.drawSheet" },
                    }
                },
                {
                    wxString::FromUTF8( "接続" ),
                    {
                        { BITMAPS::add_line, wxString::FromUTF8( "ネット (ワイヤー)" ), wxString::FromUTF8( "ピン間を電気的に接続する配線を引く" ), "eeschema.InteractiveDrawingLineWireBus.drawWires" },
                        { BITMAPS::edit_comp_ref, wxString::FromUTF8( "ラベル名・リファレンス変更" ), wxString::FromUTF8( "選択中のラベル名やリファレンス名を変更" ), "eeschema.InteractiveEdit.editReference" },
                        { BITMAPS::add_label, wxString::FromUTF8( "ラベル配置" ), wxString::FromUTF8( "ネットにローカルラベルを配置" ), "eeschema.InteractiveDrawing.placeLabel" },
                    },
                    {
                        { BITMAPS::add_line, wxString::FromUTF8( "ネット (ワイヤー)" ), wxString::FromUTF8( "電気配線を描画" ), "eeschema.InteractiveDrawingLineWireBus.drawWires" },
                        { BITMAPS::edit_comp_ref, wxString::FromUTF8( "ラベル名・リファレンス変更" ), wxString::FromUTF8( "名前を変更" ), "eeschema.InteractiveEdit.editReference" },
                        { BITMAPS::add_label, wxString::FromUTF8( "ネットラベルを配置" ), wxString::FromUTF8( "シート内のネット名を付与" ), "eeschema.InteractiveDrawing.placeLabel" },
                        { BITMAPS::add_junction, wxString::FromUTF8( "ジャンクション配置" ), wxString::FromUTF8( "配線交差点に接続点を追加" ), "eeschema.InteractiveDrawing.placeJunction" },
                        { BITMAPS::add_bus, wxString::FromUTF8( "バスを描画" ), wxString::FromUTF8( "複数信号を束ねるバス線" ), "eeschema.InteractiveDrawingLineWireBus.drawBuses" },
                        { BITMAPS::noconn, wxString::FromUTF8( "未接続フラグ" ), wxString::FromUTF8( "意図的な未接続ピンに×マーク" ), "eeschema.InteractiveDrawing.placeNoConnect" },
                    }
                },
                {
                    wxString::FromUTF8( "シミュレーション" ),
                    {
                        { BITMAPS::simulator, wxString::FromUTF8( "シミュレーター" ), wxString::FromUTF8( "SPICE 回路シミュレーターを起動" ), "eeschema.EditorControl.showSimulator" },
                        { BITMAPS::sim_probe, wxString::FromUTF8( "動作点電圧を表示" ), wxString::FromUTF8( "DC動作点電圧の表示を切替" ), "eeschema.EditorControl.showOperatingPointVoltages" },
                    },
                    {
                        { BITMAPS::simulator, wxString::FromUTF8( "SPICE シミュレーター" ), wxString::FromUTF8( "過渡解析・AC解析を実行" ), "eeschema.EditorControl.showSimulator" },
                        { BITMAPS::sim_probe, wxString::FromUTF8( "動作点の電圧を表示" ), wxString::FromUTF8( "回路図上に電圧を表示" ), "eeschema.EditorControl.showOperatingPointVoltages" },
                        { BITMAPS::sim_probe, wxString::FromUTF8( "動作点の電流を表示" ), wxString::FromUTF8( "回路図上に電流を表示" ), "eeschema.EditorControl.showOperatingPointCurrents" },
                    }
                },
                {
                    wxString::FromUTF8( "やり直し" ),
                    {
                        { BITMAPS::undo, wxString::FromUTF8( "元に戻す" ), wxString::FromUTF8( "直前の操作を取り消す" ), "common.Interactive.undo" },
                        { BITMAPS::redo, wxString::FromUTF8( "やり直し" ), wxString::FromUTF8( "取り消した操作をやり直す" ), "common.Interactive.redo" },
                    },
                    {
                        { BITMAPS::undo, wxString::FromUTF8( "元に戻す" ), wxString::FromUTF8( "操作を1つ戻す" ), "common.Interactive.undo" },
                        { BITMAPS::redo, wxString::FromUTF8( "やり直し" ), wxString::FromUTF8( "戻した操作をやり直す" ), "common.Interactive.redo" },
                    }
                },
                {
                    wxString::FromUTF8( "修正" ),
                    {
                        { BITMAPS::move, wxString::FromUTF8( "移動" ), wxString::FromUTF8( "選択オブジェクトを移動" ), "eeschema.InteractiveMove.move" },
                        { BITMAPS::rotate_ccw, wxString::FromUTF8( "回転" ), wxString::FromUTF8( "選択オブジェクトを90度回転" ), "eeschema.InteractiveEdit.rotateCCW" },
                    },
                    {
                        { BITMAPS::move, wxString::FromUTF8( "移動" ), wxString::FromUTF8( "選択項目を移動" ), "eeschema.InteractiveMove.move" },
                        { BITMAPS::rotate_ccw, wxString::FromUTF8( "回転" ), wxString::FromUTF8( "90度回転" ), "eeschema.InteractiveEdit.rotateCCW" },
                        { BITMAPS::mirror_v, wxString::FromUTF8( "左右反転 / ミラー" ), wxString::FromUTF8( "選択項目を左右反転" ), "eeschema.InteractiveEdit.mirrorV" },
                        { BITMAPS::drag, wxString::FromUTF8( "配線ごとドラッグ" ), wxString::FromUTF8( "接続配線を保ったまま移動" ), "eeschema.InteractiveMove.drag" },
                        { BITMAPS::break_line, wxString::FromUTF8( "ワイヤー分割" ), wxString::FromUTF8( "配線を分割" ), "eeschema.InteractiveEdit.breakWire" },
                        { BITMAPS::exchange, wxString::FromUTF8( "シンボルを変更" ), wxString::FromUTF8( "配置済み部品を別シンボルへ差し替え" ), "eeschema.InteractiveEdit.changeSymbol" },
                    }
                },
                selectGroup,
            }
        },
        // 2. ドキュメント
        {
            wxString::FromUTF8( "ドキュメント" ), false,
            {
                switchGroup,
                displayWithLayers,
                {
                    wxString::FromUTF8( "バリアント" ),
                    {
                        { BITMAPS::spreadsheet, wxString::FromUTF8( "バリアントを追加" ), wxString::FromUTF8( "新しいアセンブリバリアントを作成" ), "eeschema.EditorControl.addVariant" },
                    },
                    {
                        { BITMAPS::spreadsheet, wxString::FromUTF8( "新しいバリアントを追加" ), wxString::FromUTF8( "実装バリエーション作成" ), "eeschema.EditorControl.addVariant" },
                        { BITMAPS::edit, wxString::FromUTF8( "バリアントの説明を編集" ), wxString::FromUTF8( "バリアント情報を編集" ), "eeschema.EditorControl.editVariantDescription" },
                        { BITMAPS::noconn, wxString::FromUTF8( "未実装 (DNP) を切替" ), wxString::FromUTF8( "選択部品をDNPに設定" ), "eeschema.EditorControl.setDNP" },
                    }
                },
                {
                    wxString::FromUTF8( "インポート" ),
                    {
                        { BITMAPS::open_project, wxString::FromUTF8( "グラフィックスをインポート" ), wxString::FromUTF8( "DXF/SVG等の図形を取り込み" ), "eeschema.EditorControl.importGraphics" },
                    },
                    {
                        { BITMAPS::open_project, wxString::FromUTF8( "グラフィックスをインポート" ), wxString::FromUTF8( "図形を取り込み" ), "eeschema.EditorControl.importGraphics" },
                        { BITMAPS::open_project, wxString::FromUTF8( "KiCad以外の回路図..." ), wxString::FromUTF8( "他CAD回路図を変換読込" ), "eeschema.EditorControl.importNonKicadSchematic" },
                    }
                },
                {
                    wxString::FromUTF8( "出力" ),
                    {
                        { BITMAPS::file_bom, wxString::FromUTF8( "部品表 (BOM) を生成" ), wxString::FromUTF8( "部品リスト(CSV等)を出力" ), "eeschema.EditorControl.generateBOM" },
                        { BITMAPS::print_button, wxString::FromUTF8( "印刷" ), wxString::FromUTF8( "回路図を印刷" ), "common.Control.print" },
                        { BITMAPS::plot, wxString::FromUTF8( "プロット (PDF/SVG)" ), wxString::FromUTF8( "PDF・SVG・DXF等で出力" ), "common.Control.plot" },
                    },
                    {
                        { BITMAPS::file_bom, wxString::FromUTF8( "部品表 (BOM) を生成" ), wxString::FromUTF8( "BOM出力" ), "eeschema.EditorControl.generateBOM" },
                        { BITMAPS::print_button, wxString::FromUTF8( "印刷" ), wxString::FromUTF8( "プリンターで印刷" ), "common.Control.print" },
                        { BITMAPS::plot, wxString::FromUTF8( "プロット (PDF/SVG)" ), wxString::FromUTF8( "ドキュメント出力" ), "common.Control.plot" },
                        { BITMAPS::netlist, wxString::FromUTF8( "ネットリスト出力" ), wxString::FromUTF8( "ネットリストを書き出し" ), "eeschema.EditorControl.exportNetlist" },
                    }
                },
                {
                    wxString::FromUTF8( "描画" ),
                    {
                        { BITMAPS::add_graphical_segments, wxString::FromUTF8( "線を描画" ), wxString::FromUTF8( "注釈用のグラフィック線" ), "eeschema.InteractiveDrawingLineWireBus.drawLines" },
                        { BITMAPS::text, wxString::FromUTF8( "テキスト" ), wxString::FromUTF8( "回路図上に文字テキストを配置" ), "eeschema.InteractiveDrawing.placeSchematicText" },
                        { BITMAPS::add_arc, wxString::FromUTF8( "円弧" ), wxString::FromUTF8( "グラフィック円弧を描画" ), "eeschema.InteractiveDrawing.drawArc" },
                        { BITMAPS::add_circle, wxString::FromUTF8( "円" ), wxString::FromUTF8( "グラフィック円を描画" ), "eeschema.InteractiveDrawing.drawCircle" },
                        { BITMAPS::add_rectangle, wxString::FromUTF8( "矩形" ), wxString::FromUTF8( "グラフィック四角形を描画" ), "eeschema.InteractiveDrawing.drawRectangle" },
                    },
                    {
                        { BITMAPS::add_graphical_segments, wxString::FromUTF8( "線を描画" ), wxString::FromUTF8( "直線・折れ線" ), "eeschema.InteractiveDrawingLineWireBus.drawLines" },
                        { BITMAPS::text, wxString::FromUTF8( "テキストを描画" ), wxString::FromUTF8( "文字注記" ), "eeschema.InteractiveDrawing.placeSchematicText" },
                        { BITMAPS::add_arc, wxString::FromUTF8( "円弧を描画" ), wxString::FromUTF8( "円弧" ), "eeschema.InteractiveDrawing.drawArc" },
                        { BITMAPS::add_circle, wxString::FromUTF8( "円を描画" ), wxString::FromUTF8( "円" ), "eeschema.InteractiveDrawing.drawCircle" },
                        { BITMAPS::add_rectangle, wxString::FromUTF8( "矩形を描画" ), wxString::FromUTF8( "枠線・四角形" ), "eeschema.InteractiveDrawing.drawRectangle" },
                    }
                },
                {
                    wxString::FromUTF8( "属性" ),
                    {
                        { BITMAPS::edit_comp_ref, wxString::FromUTF8( "リファレンス編集" ), wxString::FromUTF8( "R1/C1等の番号を編集" ), "eeschema.InteractiveEdit.editReference" },
                        { BITMAPS::edit_comp_value, wxString::FromUTF8( "値 (Value) 編集" ), wxString::FromUTF8( "10k等の定数を編集" ), "eeschema.InteractiveEdit.editValue" },
                        { BITMAPS::spreadsheet, wxString::FromUTF8( "フィールド一括編集" ), wxString::FromUTF8( "全部品の属性を表で一括編集" ), "eeschema.EditorControl.editSymbolFields" },
                    },
                    {
                        { BITMAPS::edit_comp_ref, wxString::FromUTF8( "リファレンス編集" ), wxString::FromUTF8( "記号番号を編集" ), "eeschema.InteractiveEdit.editReference" },
                        { BITMAPS::edit_comp_value, wxString::FromUTF8( "値編集" ), wxString::FromUTF8( "定数を編集" ), "eeschema.InteractiveEdit.editValue" },
                        { BITMAPS::spreadsheet, wxString::FromUTF8( "シンボルフィールド一括編集" ), wxString::FromUTF8( "BOM属性を表で編集" ), "eeschema.EditorControl.editSymbolFields" },
                    }
                },
                {
                    wxString::FromUTF8( "再番号付け" ),
                    {
                        { BITMAPS::annotate, wxString::FromUTF8( "アノテーション" ), wxString::FromUTF8( "部品番号(R?, C?)を自動で連番付与" ), "eeschema.EditorControl.annotate" },
                    },
                    {
                        { BITMAPS::annotate, wxString::FromUTF8( "回路図をアノテーション" ), wxString::FromUTF8( "自動採番" ), "eeschema.EditorControl.annotate" },
                        { BITMAPS::annotate, wxString::FromUTF8( "アノテーションの増分" ), wxString::FromUTF8( "番号をオフセット加算" ), "eeschema.EditorControl.incrementAnnotations" },
                    }
                },
                selectGroup,
            }
        },
        // 3. 検証
        {
            wxString::FromUTF8( "検証" ), false,
            {
                switchGroup,
                displayWithLayers,
                {
                    wxString::FromUTF8( "検証" ),
                    {
                        { BITMAPS::erc, wxString::FromUTF8( "ERC (電気ルールチェック)" ), wxString::FromUTF8( "未接続ピンや電源衝突を自動検査" ), "eeschema.InspectionTool.runERC" },
                        { BITMAPS::find, wxString::FromUTF8( "検索" ), wxString::FromUTF8( "部品・ネット・テキストを検索" ), "common.Interactive.find" },
                        { BITMAPS::list_nets, wxString::FromUTF8( "ネット ナビゲーター" ), wxString::FromUTF8( "全ネットの接続先を一覧確認" ), "eeschema.EditorControl.showNetNavigator" },
                    },
                    {
                        { BITMAPS::erc, wxString::FromUTF8( "ERC 実行" ), wxString::FromUTF8( "電気ルールチェッカー実行" ), "eeschema.InspectionTool.runERC" },
                        { BITMAPS::find, wxString::FromUTF8( "検索" ), wxString::FromUTF8( "回路図内を検索" ), "common.Interactive.find" },
                        { BITMAPS::find, wxString::FromUTF8( "検索と置換" ), wxString::FromUTF8( "テキストを一括置換" ), "common.Interactive.findAndReplace" },
                        { BITMAPS::list_nets, wxString::FromUTF8( "ネット ナビゲーター" ), wxString::FromUTF8( "ネット一覧パネル" ), "eeschema.EditorControl.showNetNavigator" },
                        { BITMAPS::exchange, wxString::FromUTF8( "ライブラリとシンボルを比較" ), wxString::FromUTF8( "差分確認" ), "eeschema.InspectionTool.diffSymbol" },
                    }
                },
                selectGroup,
            }
        },
        // 4. ライブラリ
        {
            wxString::FromUTF8( "ライブラリ" ), false,
            {
                switchGroup,
                {
                    wxString::FromUTF8( "ライブラリ" ),
                    {
                        { BITMAPS::libedit, wxString::FromUTF8( "シンボル エディター" ), wxString::FromUTF8( "部品シンボルを作成・編集" ), "common.Control.showSymbolEditor" },
                        { BITMAPS::library_table, wxString::FromUTF8( "ライブラリ管理" ), wxString::FromUTF8( "使用するシンボルライブラリを管理" ), "common.SuiteControl.showSymbolLibTable" },
                        { BITMAPS::refresh, wxString::FromUTF8( "ライブラリから更新" ), wxString::FromUTF8( "配置済みシンボルを最新へ更新" ), "eeschema.InteractiveEdit.updateSymbols" },
                        { BITMAPS::exchange, wxString::FromUTF8( "シンボルを変更" ), wxString::FromUTF8( "配置済み部品を別シンボルへ置換" ), "eeschema.InteractiveEdit.changeSymbols" },
                        { BITMAPS::module_editor, wxString::FromUTF8( "フットプリント エディター" ), wxString::FromUTF8( "フットプリントを編集" ), "common.Control.showFootprintEditor" },
                    },
                    {
                        { BITMAPS::libedit, wxString::FromUTF8( "シンボル エディター" ), wxString::FromUTF8( "シンボル作成・編集" ), "common.Control.showSymbolEditor" },
                        { BITMAPS::library_table, wxString::FromUTF8( "シンボル ライブラリを管理" ), wxString::FromUTF8( "ライブラリテーブル設定" ), "common.SuiteControl.showSymbolLibTable" },
                        { BITMAPS::refresh, wxString::FromUTF8( "ライブラリからシンボルを更新" ), wxString::FromUTF8( "最新定義を再反映" ), "eeschema.InteractiveEdit.updateSymbols" },
                        { BITMAPS::exchange, wxString::FromUTF8( "シンボルを変更" ), wxString::FromUTF8( "シンボル差し替え" ), "eeschema.InteractiveEdit.changeSymbols" },
                        { BITMAPS::module_editor, wxString::FromUTF8( "フットプリント エディター" ), wxString::FromUTF8( "フットプリント作成・編集" ), "common.Control.showFootprintEditor" },
                    }
                },
            }
        },
        // 5. ユーティリティ
        {
            wxString::FromUTF8( "ユーティリティ" ), false,
            {
                switchGroup,
                displayWithLayers,
                {
                    wxString::FromUTF8( "自動化・設定" ),
                    {
                        { BITMAPS::options_schematic, wxString::FromUTF8( "回路図の設定" ), wxString::FromUTF8( "ネットクラス・ERCルール・書式設定" ), "eeschema.EditorControl.schematicSetup" },
                        { BITMAPS::sheetset, wxString::FromUTF8( "ページ設定" ), wxString::FromUTF8( "用紙サイズ・表題欄の設定" ), "common.Control.pageSettings" },
                        { BITMAPS::icon_pcbcalculator, wxString::FromUTF8( "計算機ツール" ), wxString::FromUTF8( "配線幅・抵抗分圧・インピーダンス計算" ), "common.Control.showCalculatorTools" },
                    },
                    {
                        { BITMAPS::options_schematic, wxString::FromUTF8( "回路図の設定" ), wxString::FromUTF8( "プロジェクトの回路図ルール" ), "eeschema.EditorControl.schematicSetup" },
                        { BITMAPS::sheetset, wxString::FromUTF8( "ページ設定" ), wxString::FromUTF8( "用紙・表題欄" ), "common.Control.pageSettings" },
                        { BITMAPS::icon_pcbcalculator, wxString::FromUTF8( "KiCad 計算機ツール" ), wxString::FromUTF8( "基板設計計算ツール" ), "common.Control.showCalculatorTools" },
                    }
                },
                {
                    wxString::FromUTF8( "アドイン・環境" ),
                    {
                        { BITMAPS::preference, wxString::FromUTF8( "環境設定" ), wxString::FromUTF8( "KiCadのテーマ・操作・ホットキー設定" ), "common.SuiteControl.openPreferences" },
                        { BITMAPS::refresh, wxString::FromUTF8( "プラグインを更新" ), wxString::FromUTF8( "外部プラグインを再読み込み" ), "common.API.pluginsReload" },
                    },
                    {
                        { BITMAPS::preference, wxString::FromUTF8( "環境設定" ), wxString::FromUTF8( "KiCad全体の設定" ), "common.SuiteControl.openPreferences" },
                        { BITMAPS::refresh, wxString::FromUTF8( "プラグインを更新" ), wxString::FromUTF8( "プラグイン再読込" ), "common.API.pluginsReload" },
                        { BITMAPS::options_schematic, wxString::FromUTF8( "パスを設定" ), wxString::FromUTF8( "環境変数・ライブラリパス" ), "common.SuiteControl.configurePaths" },
                    }
                },
                selectGroup,
            }
        },
        // 6. KiCAD (FusionになくてKiCADにしかない機能まとめ)
        {
            wxString::FromUTF8( "KiCAD" ), true,
            {
                switchGroup,
                {
                    wxString::FromUTF8( "階層・ラベル" ),
                    {
                        { BITMAPS::add_glabel, wxString::FromUTF8( "グローバルラベル" ), wxString::FromUTF8( "全シート間で共通接続するラベル" ), "eeschema.InteractiveDrawing.placeGlobalLabel" },
                        { BITMAPS::add_hierarchical_label, wxString::FromUTF8( "階層ラベル" ), wxString::FromUTF8( "親子シート間を接続する階層ラベル" ), "eeschema.InteractiveDrawing.placeHierarchicalLabel" },
                        { BITMAPS::add_hierarchical_subsheet, wxString::FromUTF8( "階層シート" ), wxString::FromUTF8( "別ファイルのサブ回路図シートを配置" ), "eeschema.InteractiveDrawing.drawSheet" },
                        { BITMAPS::add_hierar_pin, wxString::FromUTF8( "シートピン" ), wxString::FromUTF8( "階層シートの外部接続ピンを配置" ), "eeschema.InteractiveDrawing.placeSheetPin" },
                    },
                    {
                        { BITMAPS::add_glabel, wxString::FromUTF8( "グローバルラベル" ), wxString::FromUTF8( "全階層共通ネットラベル" ), "eeschema.InteractiveDrawing.placeGlobalLabel" },
                        { BITMAPS::add_hierarchical_label, wxString::FromUTF8( "階層ラベル" ), wxString::FromUTF8( "サブシート入出力ラベル" ), "eeschema.InteractiveDrawing.placeHierarchicalLabel" },
                        { BITMAPS::add_hierarchical_subsheet, wxString::FromUTF8( "階層シートを描画" ), wxString::FromUTF8( "階層サブシート作成" ), "eeschema.InteractiveDrawing.drawSheet" },
                        { BITMAPS::add_hierar_pin, wxString::FromUTF8( "シートピンを配置" ), wxString::FromUTF8( "シート外部ピン配置" ), "eeschema.InteractiveDrawing.placeSheetPin" },
                        { BITMAPS::refresh, wxString::FromUTF8( "すべてのシートピンを同期" ), wxString::FromUTF8( "全階層ピン一括同期" ), "eeschema.InteractiveDrawing.syncAllSheetsPins" },
                    }
                },
                {
                    wxString::FromUTF8( "バス・ルール" ),
                    {
                        { BITMAPS::add_line2bus, wxString::FromUTF8( "バスエントリ" ), wxString::FromUTF8( "ワイヤーとバスを斜め接続" ), "eeschema.InteractiveDrawing.placeBusWireEntry" },
                        { BITMAPS::add_line_label, wxString::FromUTF8( "指示ラベル (ネットクラス)" ), wxString::FromUTF8( "特定ネットにネットクラス指示を付与" ), "eeschema.InteractiveDrawing.placeClassLabel" },
                        { BITMAPS::add_dashed_line, wxString::FromUTF8( "ルール領域" ), wxString::FromUTF8( "領域内のネットに設計ルールを一括適用" ), "eeschema.InteractiveDrawing.drawRuleArea" },
                    },
                    {
                        { BITMAPS::add_line2bus, wxString::FromUTF8( "ワイヤー-バス エントリー" ), wxString::FromUTF8( "バス引き出し線" ), "eeschema.InteractiveDrawing.placeBusWireEntry" },
                        { BITMAPS::add_line_label, wxString::FromUTF8( "指示ラベルを配置" ), wxString::FromUTF8( "ネットクラス指示" ), "eeschema.InteractiveDrawing.placeClassLabel" },
                        { BITMAPS::add_dashed_line, wxString::FromUTF8( "ルール領域を描画" ), wxString::FromUTF8( "範囲ルール適用" ), "eeschema.InteractiveDrawing.drawRuleArea" },
                    }
                },
                {
                    wxString::FromUTF8( "図形・文書" ),
                    {
                        { BITMAPS::add_textbox, wxString::FromUTF8( "テキストボックス" ), wxString::FromUTF8( "枠付き複数行テキストボックス" ), "eeschema.InteractiveDrawing.drawTextBox" },
                        { BITMAPS::table, wxString::FromUTF8( "表を描画" ), wxString::FromUTF8( "回路図上にテーブル(表)を配置" ), "eeschema.InteractiveDrawing.drawTable" },
                        { BITMAPS::image, wxString::FromUTF8( "画像を配置" ), wxString::FromUTF8( "PNG/JPG等の画像を貼り付け" ), "eeschema.InteractiveDrawing.placeImage" },
                    },
                    {
                        { BITMAPS::add_textbox, wxString::FromUTF8( "テキストボックスを描画" ), wxString::FromUTF8( "枠付き説明欄" ), "eeschema.InteractiveDrawing.drawTextBox" },
                        { BITMAPS::table, wxString::FromUTF8( "表を描画" ), wxString::FromUTF8( "仕様表・ピン表" ), "eeschema.InteractiveDrawing.drawTable" },
                        { BITMAPS::image, wxString::FromUTF8( "画像を配置" ), wxString::FromUTF8( "ロゴ・参考画像" ), "eeschema.InteractiveDrawing.placeImage" },
                    }
                },
                {
                    wxString::FromUTF8( "KiCad独自連携" ),
                    {
                        { BITMAPS::icon_cvpcb, wxString::FromUTF8( "フットプリント割当 (CvPcb)" ), wxString::FromUTF8( "全部品にPCBフットプリントを一括割当" ), "eeschema.EditorControl.assignFootprints" },
                        { BITMAPS::update_sch_from_pcb, wxString::FromUTF8( "基板から回路図を更新" ), wxString::FromUTF8( "PCBの変更を回路図へ逆反映" ), "common.Control.updateSchematicFromPCB" },
                        { BITMAPS::hierarchy_nav, wxString::FromUTF8( "デザインブロック" ), wxString::FromUTF8( "再利用回路ブロックパネル" ), "eeschema.SchDesignBlockControl.showDesignBlockPanel" },
                        { BITMAPS::hidden_pin, wxString::FromUTF8( "非表示ピン表示" ), wxString::FromUTF8( "隠し電源ピンの表示切替" ), "eeschema.EditorControl.showHiddenPins" },
                        { BITMAPS::icon_3d, wxString::FromUTF8( "3D ビューア" ), wxString::FromUTF8( "基板の3Dプレビューを起動" ), "common.Control.show3DViewer" },
                    },
                    {
                        { BITMAPS::icon_cvpcb, wxString::FromUTF8( "フットプリントを割り当て (CvPcb)" ), wxString::FromUTF8( "一覧割当" ), "eeschema.EditorControl.assignFootprints" },
                        { BITMAPS::update_sch_from_pcb, wxString::FromUTF8( "基板から回路図を更新" ), wxString::FromUTF8( "PCBから逆同期" ), "common.Control.updateSchematicFromPCB" },
                        { BITMAPS::hierarchy_nav, wxString::FromUTF8( "デザインブロック パネル" ), wxString::FromUTF8( "回路ブロック再利用" ), "eeschema.SchDesignBlockControl.showDesignBlockPanel" },
                        { BITMAPS::hidden_pin, wxString::FromUTF8( "非表示ピンを表示" ), wxString::FromUTF8( "隠しピン可視性切替" ), "eeschema.EditorControl.showHiddenPins" },
                        { BITMAPS::icon_3d, wxString::FromUTF8( "3D ビューア" ), wxString::FromUTF8( "3D基板ビューア" ), "common.Control.show3DViewer" },
                    }
                },
            }
        },
    };

    auto* rootSizer = new wxBoxSizer( wxVERTICAL );

    // --- Top Tab Strip ---
    auto* tabStrip = new wxPanel( this, wxID_ANY, wxDefaultPosition, wxSize( -1, FromDIP( 26 ) ) );
    tabStrip->SetBackgroundColour( COL_TAB_BG );
    auto* tabSizer = new wxBoxSizer( wxHORIZONTAL );
    tabSizer->AddSpacer( FromDIP( 8 ) );

    m_book = new wxSimplebook( this, wxID_ANY );
    m_book->SetBackgroundColour( COL_RIBBON_BG );

    for( size_t i = 0; i < tabs.size(); ++i )
    {
        auto* tbtn = new wxButton( tabStrip, wxID_ANY, tabs[i].name, wxDefaultPosition,
                                   wxSize( -1, FromDIP( 24 ) ), wxBORDER_NONE );
        tbtn->SetBackgroundColour( COL_TAB_BG );
        tbtn->SetForegroundColour( COL_TEXT_MUTED );
        tbtn->Bind( wxEVT_BUTTON, [this, i]( wxCommandEvent& ) { SelectTab( i ); } );

        tabSizer->Add( tbtn, 0, wxALIGN_CENTER_VERTICAL | wxRIGHT, FromDIP( 4 ) );
        m_tabButtons.push_back( tbtn );
        m_isKiCadTab.push_back( tabs[i].isKiCadTab );

        m_book->AddPage( buildTabPage( tabs[i].groups ), tabs[i].name );
    }

    tabSizer->AddStretchSpacer( 1 );
    tabStrip->SetSizer( tabSizer );

    rootSizer->Add( tabStrip, 0, wxEXPAND );
    rootSizer->Add( m_book, 1, wxEXPAND );
    SetSizer( rootSizer );

    SelectTab( 0 );
}


wxWindow* FUSION_SCH_RIBBON::buildTabPage( const std::vector<GROUP_SPEC>& aGroups )
{
    auto* page = new wxPanel( m_book, wxID_ANY );
    page->SetBackgroundColour( COL_RIBBON_BG );
    auto* rowSizer = new wxBoxSizer( wxHORIZONTAL );
    rowSizer->AddSpacer( FromDIP( 6 ) );

    for( size_t g = 0; g < aGroups.size(); ++g )
    {
        if( g > 0 )
        {
            auto* sep = new wxPanel( page, wxID_ANY, wxDefaultPosition,
                                     wxSize( 1, FromDIP( 46 ) ) );
            sep->SetBackgroundColour( COL_SEP );
            rowSizer->Add( sep, 0, wxALIGN_CENTER_VERTICAL | wxLEFT | wxRIGHT, FromDIP( 4 ) );
        }

        const GROUP_SPEC& grp = aGroups[g];
        auto* grpPanel = new wxPanel( page, wxID_ANY );
        grpPanel->SetBackgroundColour( COL_RIBBON_BG );
        auto* grpSizer = new wxBoxSizer( wxVERTICAL );

        auto* btnRow = new wxBoxSizer( wxHORIZONTAL );
        for( const CMD_SPEC& item : grp.buttons )
        {
            auto* b = new wxBitmapButton( grpPanel, wxID_ANY, KiBitmapBundle( item.icon, 28 ),
                                          wxDefaultPosition, FromDIP( wxSize( 36, 36 ) ),
                                          wxBORDER_NONE | wxBU_EXACTFIT );
            b->SetBackgroundColour( COL_RIBBON_BG );
            b->SetToolTip( item.title + wxS( "\n" ) + item.desc );
            std::string actName = item.action;
            b->Bind( wxEVT_BUTTON, [this, actName]( wxCommandEvent& ) { runAction( actName ); } );
            b->Bind( wxEVT_ENTER_WINDOW, [b]( wxMouseEvent& e ) {
                b->SetBackgroundColour( COL_HOVER_BG );
                b->Refresh();
                e.Skip();
            } );
            b->Bind( wxEVT_LEAVE_WINDOW, [b]( wxMouseEvent& e ) {
                b->SetBackgroundColour( COL_RIBBON_BG );
                b->Refresh();
                e.Skip();
            } );
            btnRow->Add( b, 0, wxALIGN_CENTER_VERTICAL | wxLEFT | wxRIGHT, FromDIP( 1 ) );
        }
        grpSizer->Add( btnRow, 0, wxALIGN_CENTER_HORIZONTAL | wxTOP, FromDIP( 2 ) );

        // Bottom group label button with dropdown menu (▾)
        auto* lblBtn = new wxButton( grpPanel, wxID_ANY, grp.label + wxString::FromUTF8( " ▾" ),
                                     wxDefaultPosition, wxSize( -1, FromDIP( 18 ) ), wxBORDER_NONE );
        lblBtn->SetBackgroundColour( COL_RIBBON_BG );
        lblBtn->SetForegroundColour( COL_TEXT );
        wxFont smallFont = lblBtn->GetFont();
        smallFont.SetPointSize( std::max( 7, smallFont.GetPointSize() - 1 ) );
        lblBtn->SetFont( smallFont );

        std::vector<CMD_SPEC> menuItems = grp.dropdown.empty() ? grp.buttons : grp.dropdown;
        lblBtn->Bind( wxEVT_BUTTON, [this, lblBtn, menuItems]( wxCommandEvent& ) {
            wxMenu menu;
            for( size_t idx = 0; idx < menuItems.size(); ++idx )
            {
                const CMD_SPEC& sub = menuItems[idx];
                int             id = wxID_HIGHEST + 100 + static_cast<int>( idx );
                auto*           mi = new wxMenuItem( &menu, id,
                                                     sub.title + wxString::FromUTF8( "  —  " ) + sub.desc );
                mi->SetBitmap( KiBitmapBundle( sub.icon, 16 ) );
                menu.Append( mi );
                std::string actName = sub.action;
                menu.Bind( wxEVT_MENU, [this, actName]( wxCommandEvent& ) { runAction( actName ); }, id );
            }
            lblBtn->PopupMenu( &menu, 0, lblBtn->GetSize().GetHeight() );
        } );

        grpSizer->Add( lblBtn, 0, wxEXPAND | wxBOTTOM, FromDIP( 2 ) );
        grpPanel->SetSizer( grpSizer );
        rowSizer->Add( grpPanel, 0, wxALIGN_CENTER_VERTICAL | wxLEFT | wxRIGHT, FromDIP( 2 ) );
    }

    rowSizer->AddStretchSpacer( 1 );
    page->SetSizer( rowSizer );
    return page;
}
