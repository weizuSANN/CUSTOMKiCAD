/*
 * Fusion Electronics-style Native 8-Tab Ribbon Bar for KiCad 10 Pcbnew (2D PCB)
 * Licensed under GPL-3.0-or-later (matching KiCad)
 */

#include <widgets/fusion_pcb_ribbon.h>

#include <algorithm>
#include <bitmaps.h>
#include <tool/tool_manager.h>

#include <wx/bmpbuttn.h>
#include <wx/button.h>
#include <wx/menu.h>
#include <wx/simplebook.h>
#include <wx/sizer.h>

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


FUSION_PCB_RIBBON::FUSION_PCB_RIBBON( wxWindow* aParent, TOOL_MANAGER* aToolManager ) :
        wxPanel( aParent, wxID_ANY, wxDefaultPosition, wxDefaultSize, wxBORDER_NONE ),
        m_toolManager( aToolManager )
{
    SetBackgroundColour( COL_RIBBON_BG );
    buildUI();
}


void FUSION_PCB_RIBBON::runAction( const std::string& aAction )
{
    if( m_toolManager && !aAction.empty() )
        m_toolManager->RunAction( aAction );
}


void FUSION_PCB_RIBBON::SelectTab( size_t aIndex )
{
    if( !m_book || aIndex >= m_tabButtons.size() )
        return;

    m_activeTab = aIndex;
    m_book->SetSelection( aIndex );
    updateTabStyles();
}


void FUSION_PCB_RIBBON::updateTabStyles()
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


void FUSION_PCB_RIBBON::buildUI()
{
    // Always-pinned left Switch group (Schematic + 3D PCB)
    const GROUP_SPEC switchGroup = {
        wxString::FromUTF8( "切り替え" ),
        {
            { BITMAPS::icon_eeschema, wxString::FromUTF8( "回路図に切り替え" ),
              wxString::FromUTF8( "対応する回路図エディター (SCH) を開く" ),
              "pcbnew.EditorControl.showEeschema" },
            { BITMAPS::icon_3d, wxString::FromUTF8( "3D PCB に切り替え" ),
              wxString::FromUTF8( "3D ビューアーで基板を確認" ),
              "common.Control.show3DViewer" },
        },
        {
            { BITMAPS::icon_eeschema, wxString::FromUTF8( "回路図に切り替え" ),
              wxString::FromUTF8( "回路図エディターを起動/切替" ),
              "pcbnew.EditorControl.showEeschema" },
            { BITMAPS::icon_3d, wxString::FromUTF8( "3D ビューアーを起動" ),
              wxString::FromUTF8( "立体基板プレビュー" ),
              "common.Control.show3DViewer" },
            { BITMAPS::update_pcb_from_sch, wxString::FromUTF8( "回路図から基板を更新 (F8)" ),
              wxString::FromUTF8( "回路図の最新変更をPCBへ反映" ),
              "common.Control.updatePcbFromSchematic" },
            { BITMAPS::update_sch_from_pcb, wxString::FromUTF8( "基板から回路図を更新" ),
              wxString::FromUTF8( "PCBの変更を回路図へ逆反映" ),
              "common.Control.updateSchematicFromPCB" },
            { BITMAPS::export_step, wxString::FromUTF8( "STEP 3D モデルを出力" ),
              wxString::FromUTF8( "3D CAD用にSTEPファイルを書き出し" ),
              "pcbnew.EditorControl.exportSTEP" },
        }
    };

    const GROUP_SPEC displayGroup = {
        wxString::FromUTF8( "表示" ),
        {
            { BITMAPS::grid, wxString::FromUTF8( "グリッド表示" ),
              wxString::FromUTF8( "グリッドの表示/非表示を切替" ),
              "common.Control.toggleGrid" },
        },
        {
            { BITMAPS::grid, wxString::FromUTF8( "グリッド表示切替" ),
              wxString::FromUTF8( "グリッドON/OFF" ), "common.Control.toggleGrid" },
            { BITMAPS::edit, wxString::FromUTF8( "情報 / プロパティ" ),
              wxString::FromUTF8( "選択オブジェクトのプロパティを表示" ),
              "pcbnew.InteractiveEdit.properties" },
            { BITMAPS::net_highlight_schematic, wxString::FromUTF8( "ネット強調表示" ),
              wxString::FromUTF8( "選択ネットをハイライト" ),
              "pcbnew.EditorControl.highlightNetSelection" },
            { BITMAPS::zoom_fit_in_page, wxString::FromUTF8( "全体表示" ),
              wxString::FromUTF8( "基板全体が収まるようズーム" ),
              "common.Control.zoomFitScreen" },
            { BITMAPS::zoom_in, wxString::FromUTF8( "ズームイン" ),
              wxString::FromUTF8( "拡大表示" ), "common.Control.zoomInCenter" },
            { BITMAPS::zoom_out, wxString::FromUTF8( "ズームアウト" ),
              wxString::FromUTF8( "縮小表示" ), "common.Control.zoomOutCenter" },
        }
    };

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
              wxString::FromUTF8( "基板上の全オブジェクトを選択" ),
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
                displayGroup,
                {
                    wxString::FromUTF8( "編集" ),
                    {
                        { BITMAPS::copy, wxString::FromUTF8( "コピー" ), wxString::FromUTF8( "選択オブジェクトをコピー" ), "common.Interactive.copy" },
                    },
                    {
                        { BITMAPS::copy, wxString::FromUTF8( "コピー" ), wxString::FromUTF8( "クリップボードへコピー" ), "common.Interactive.copy" },
                        { BITMAPS::paste, wxString::FromUTF8( "貼り付け" ), wxString::FromUTF8( "クリップボードから貼り付け" ), "common.Interactive.paste" },
                        { BITMAPS::duplicate, wxString::FromUTF8( "複製" ), wxString::FromUTF8( "選択項目をその場で複製" ), "common.Interactive.duplicate" },
                        { BITMAPS::trash, wxString::FromUTF8( "削除" ), wxString::FromUTF8( "選択項目を削除" ), "common.Interactive.delete" },
                    }
                },
                {
                    wxString::FromUTF8( "レイヤー" ),
                    {
                        { BITMAPS::layers_manager, wxString::FromUTF8( "レイヤー / 外観パネル" ), wxString::FromUTF8( "レイヤー表示・外観パネルを切替" ), "pcbnew.Control.showLayersManager" },
                    },
                    {
                        { BITMAPS::layers_manager, wxString::FromUTF8( "外観 (レイヤー) パネル" ), wxString::FromUTF8( "銅箔・シルク等の表示管理" ), "pcbnew.Control.showLayersManager" },
                        { BITMAPS::flip_board, wxString::FromUTF8( "表面 / 裏面レイヤー切替" ), wxString::FromUTF8( "F.Cu と B.Cu を切替" ), "pcbnew.Control.layerToggle" },
                        { BITMAPS::options_board, wxString::FromUTF8( "基板設定 (層構成)" ), wxString::FromUTF8( "スタックアップ・層数設定" ), "pcbnew.EditorControl.boardSetup" },
                        { BITMAPS::edit, wxString::FromUTF8( "プロパティ パネル" ), wxString::FromUTF8( "選択項目の属性パネル" ), "common.Control.showProperties" },
                    }
                },
                {
                    wxString::FromUTF8( "ボード形状" ),
                    {
                        { BITMAPS::add_rectangle, wxString::FromUTF8( "基板外形 (矩形)" ), wxString::FromUTF8( "Edge.Cuts 等の矩形を描画" ), "pcbnew.InteractiveDrawing.rectangle" },
                    },
                    {
                        { BITMAPS::add_rectangle, wxString::FromUTF8( "矩形を描画" ), wxString::FromUTF8( "四角形の外形・図形" ), "pcbnew.InteractiveDrawing.rectangle" },
                        { BITMAPS::add_graphical_segments, wxString::FromUTF8( "線を描画" ), wxString::FromUTF8( "直線・折れ線外形" ), "pcbnew.InteractiveDrawing.line" },
                        { BITMAPS::add_arc, wxString::FromUTF8( "円弧を描画" ), wxString::FromUTF8( "円弧外形" ), "pcbnew.InteractiveDrawing.arc" },
                        { BITMAPS::add_circle, wxString::FromUTF8( "円を描画" ), wxString::FromUTF8( "丸基板・穴外形" ), "pcbnew.InteractiveDrawing.circle" },
                    }
                },
                {
                    wxString::FromUTF8( "配置" ),
                    {
                        { BITMAPS::add_via, wxString::FromUTF8( "ビアを配置" ), wxString::FromUTF8( "層間接続用のビアを配置" ), "pcbnew.InteractiveDrawing.via" },
                    },
                    {
                        { BITMAPS::add_via, wxString::FromUTF8( "ビアを配置" ), wxString::FromUTF8( "スルーホール/ブラインドビア配置" ), "pcbnew.InteractiveDrawing.via" },
                        { BITMAPS::module, wxString::FromUTF8( "フットプリントを配置" ), wxString::FromUTF8( "ライブラリからフットプリントを直接配置" ), "pcbnew.EditorControl.placeFootprint" },
                        { BITMAPS::add_pcb_target, wxString::FromUTF8( "基板ターゲット配置" ), wxString::FromUTF8( "基準マークを配置" ), "pcbnew.InteractiveDrawing.setAnchor" },
                    }
                },
                {
                    wxString::FromUTF8( "配線" ),
                    {
                        { BITMAPS::add_tracks, wxString::FromUTF8( "配線 (シングル)" ), wxString::FromUTF8( "銅箔パターンを引く" ), "pcbnew.InteractiveRouter.SingleTrack" },
                    },
                    {
                        { BITMAPS::add_tracks, wxString::FromUTF8( "シングル配線" ), wxString::FromUTF8( "通常パターン配線" ), "pcbnew.InteractiveRouter.SingleTrack" },
                        { BITMAPS::ps_diff_pair, wxString::FromUTF8( "差動ペア配線" ), wxString::FromUTF8( "USB/高速信号の差動ペア配線" ), "pcbnew.InteractiveRouter.DiffPair" },
                        { BITMAPS::width_track_via, wxString::FromUTF8( "配線とビアを一括編集" ), wxString::FromUTF8( "配線幅・ビア径を一括変更" ), "pcbnew.GlobalEdit.editTracksAndVias" },
                    }
                },
                {
                    wxString::FromUTF8( "クイックルート" ),
                    {
                        { BITMAPS::general_ratsnest, wxString::FromUTF8( "ラッツネスト表示切替" ), wxString::FromUTF8( "未配線ガイド線(ラッツネスト)表示切替" ), "pcbnew.Control.showRatsnest" },
                    },
                    {
                        { BITMAPS::general_ratsnest, wxString::FromUTF8( "ラッツネスト表示切替" ), wxString::FromUTF8( "未配線ガイド線ON/OFF" ), "pcbnew.Control.showRatsnest" },
                        { BITMAPS::add_tracks, wxString::FromUTF8( "選択アイテムから配線" ), wxString::FromUTF8( "選択パッド/配線から即ルート" ), "pcbnew.InteractiveRouter.RouteSelected" },
                        { BITMAPS::ps_tune_length, wxString::FromUTF8( "配線長を調整" ), wxString::FromUTF8( "等長配線ミアンダ挿入" ), "pcbnew.LengthTuner.TuneSingleTrack" },
                    }
                },
                {
                    wxString::FromUTF8( "銅箔ベタ" ),
                    {
                        { BITMAPS::add_zone, wxString::FromUTF8( "銅箔ベタ (ゾーン) 配置" ), wxString::FromUTF8( "GNDベタ等の塗りつぶしゾーンを描画" ), "pcbnew.InteractiveDrawing.zone" },
                    },
                    {
                        { BITMAPS::add_zone, wxString::FromUTF8( "塗りつぶしゾーンを追加" ), wxString::FromUTF8( "銅箔ベタ領域を作成" ), "pcbnew.InteractiveDrawing.zone" },
                        { BITMAPS::fill_zone, wxString::FromUTF8( "すべてのゾーンを塗りつぶし (B)" ), wxString::FromUTF8( "全ベタを再計算・塗りつぶし" ), "pcbnew.ZoneFiller.zoneFillAll" },
                        { BITMAPS::add_keepout_area, wxString::FromUTF8( "ゾーン塗りつぶしを解除" ), wxString::FromUTF8( "全ベタの塗りつぶしを一時解除" ), "pcbnew.ZoneFiller.zoneUnfillAll" },
                        { BITMAPS::add_keepout_area, wxString::FromUTF8( "ルール領域 (キープアウト)" ), wxString::FromUTF8( "配線/ベタ禁止エリアを作成" ), "pcbnew.InteractiveDrawing.ruleArea" },
                    }
                },
                {
                    wxString::FromUTF8( "配線を解除" ),
                    {
                        { BITMAPS::cleanup_tracks_and_vias, wxString::FromUTF8( "選択配線を解除" ), wxString::FromUTF8( "選択中の配線を削除・解除" ), "pcbnew.InteractiveSelection.unrouteSelected" },
                    },
                    {
                        { BITMAPS::cleanup_tracks_and_vias, wxString::FromUTF8( "選択配線を解除" ), wxString::FromUTF8( "選択ネット/配線をアンルート" ), "pcbnew.InteractiveSelection.unrouteSelected" },
                        { BITMAPS::break_line, wxString::FromUTF8( "配線を分割" ), wxString::FromUTF8( "選択箇所で配線を切断" ), "pcbnew.InteractiveRouter.BreakTrack" },
                        { BITMAPS::cleanup_tracks_and_vias, wxString::FromUTF8( "配線とビアのクリーンアップ" ), wxString::FromUTF8( "不要ビア・重複配線を自動整理" ), "pcbnew.GlobalEdit.cleanupTracksAndVias" },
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
                        { BITMAPS::move, wxString::FromUTF8( "移動" ), wxString::FromUTF8( "選択オブジェクトを移動" ), "pcbnew.InteractiveMove.move" },
                    },
                    {
                        { BITMAPS::move, wxString::FromUTF8( "移動 (M)" ), wxString::FromUTF8( "選択項目を移動" ), "pcbnew.InteractiveMove.move" },
                        { BITMAPS::rotate_ccw, wxString::FromUTF8( "回転 (R)" ), wxString::FromUTF8( "選択項目を回転" ), "pcbnew.InteractiveEdit.rotateCcw" },
                        { BITMAPS::flip_board, wxString::FromUTF8( "裏面へ反転 (F)" ), wxString::FromUTF8( "部品を表面/裏面で反転" ), "pcbnew.InteractiveEdit.flip" },
                        { BITMAPS::drag, wxString::FromUTF8( "配線ごとドラッグ (D)" ), wxString::FromUTF8( "配線を維持してドラッグ移動" ), "pcbnew.InteractiveRouter.Drag45Degree" },
                        { BITMAPS::lock_unlock, wxString::FromUTF8( "ロック / ロック解除" ), wxString::FromUTF8( "位置固定を切替" ), "pcbnew.EditorControl.toggleLock" },
                        { BITMAPS::exchange, wxString::FromUTF8( "フットプリントを変更" ), wxString::FromUTF8( "別フットプリントへ置換" ), "pcbnew.GlobalEdit.changeFootprint" },
                    }
                },
                {
                    wxString::FromUTF8( "検査" ),
                    {
                        { BITMAPS::measurement, wxString::FromUTF8( "距離を測定" ), wxString::FromUTF8( "2点間の距離・角度を測定" ), "common.Interactive.measureTool" },
                    },
                    {
                        { BITMAPS::measurement, wxString::FromUTF8( "距離測定ツール" ), wxString::FromUTF8( "寸法・クリアランス計測" ), "common.Interactive.measureTool" },
                        { BITMAPS::list_nets, wxString::FromUTF8( "ネット インスペクター" ), wxString::FromUTF8( "全ネット長・ビア数を一覧確認" ), "pcbnew.Control.showNetInspector" },
                        { BITMAPS::drc, wxString::FromUTF8( "DRC 実行" ), wxString::FromUTF8( "デザインルールチェック" ), "pcbnew.DRCTool.runDRC" },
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
                displayGroup,
                {
                    wxString::FromUTF8( "レイヤー" ),
                    {
                        { BITMAPS::layers_manager, wxString::FromUTF8( "外観パネル" ), wxString::FromUTF8( "レイヤー表示切替" ), "pcbnew.Control.showLayersManager" },
                        { BITMAPS::flip_board, wxString::FromUTF8( "表裏レイヤー切替" ), wxString::FromUTF8( "アクティブ層を表裏切替" ), "pcbnew.Control.layerToggle" },
                        { BITMAPS::options_board, wxString::FromUTF8( "基板設定 / 層構成" ), wxString::FromUTF8( "スタックアップ設定" ), "pcbnew.EditorControl.boardSetup" },
                    },
                    {
                        { BITMAPS::layers_manager, wxString::FromUTF8( "外観 (レイヤー) パネル" ), wxString::FromUTF8( "表示レイヤー管理" ), "pcbnew.Control.showLayersManager" },
                        { BITMAPS::flip_board, wxString::FromUTF8( "表裏レイヤー切替" ), wxString::FromUTF8( "F.Cu / B.Cu 切替" ), "pcbnew.Control.layerToggle" },
                        { BITMAPS::options_board, wxString::FromUTF8( "基板設定 (スタックアップ)" ), wxString::FromUTF8( "板厚・銅箔層構成" ), "pcbnew.EditorControl.boardSetup" },
                        { BITMAPS::flip_board, wxString::FromUTF8( "レイヤーを入れ替え" ), wxString::FromUTF8( "一括レイヤー移動" ), "pcbnew.GlobalEdit.swapLayers" },
                    }
                },
                {
                    wxString::FromUTF8( "注記" ),
                    {
                        { BITMAPS::text, wxString::FromUTF8( "テキストを配置" ), wxString::FromUTF8( "シルク・銅箔文字を配置" ), "pcbnew.InteractiveDrawing.text" },
                        { BITMAPS::edit_comp_ref, wxString::FromUTF8( "テキストと図形を一括編集" ), wxString::FromUTF8( "シルク文字サイズ等を一括変更" ), "pcbnew.GlobalEdit.editTextAndGraphics" },
                    },
                    {
                        { BITMAPS::text, wxString::FromUTF8( "テキストを配置" ), wxString::FromUTF8( "文字注記を追加" ), "pcbnew.InteractiveDrawing.text" },
                        { BITMAPS::edit_comp_ref, wxString::FromUTF8( "テキストと図形を一括編集" ), wxString::FromUTF8( "文字サイズ・線幅一括変更" ), "pcbnew.GlobalEdit.editTextAndGraphics" },
                        { BITMAPS::add_textbox, wxString::FromUTF8( "テキストボックス" ), wxString::FromUTF8( "枠付きテキスト配置" ), "pcbnew.InteractiveDrawing.textbox" },
                    }
                },
                {
                    wxString::FromUTF8( "インポート" ),
                    {
                        { BITMAPS::open_project, wxString::FromUTF8( "グラフィックスをインポート" ), wxString::FromUTF8( "DXF/SVG外形・ロゴを取り込み" ), "pcbnew.InteractiveDrawing.placeImportedGraphics" },
                    },
                    {
                        { BITMAPS::open_project, wxString::FromUTF8( "グラフィックスをインポート (DXF/SVG)" ), wxString::FromUTF8( "基板外形やロゴを読込" ), "pcbnew.InteractiveDrawing.placeImportedGraphics" },
                        { BITMAPS::update_pcb_from_sch, wxString::FromUTF8( "回路図から基板を更新 (F8)" ), wxString::FromUTF8( "回路図ネットリストを同期" ), "common.Control.updatePcbFromSchematic" },
                    }
                },
                {
                    wxString::FromUTF8( "出力" ),
                    {
                        { BITMAPS::print_button, wxString::FromUTF8( "印刷" ), wxString::FromUTF8( "基板レイアウトを印刷" ), "common.Control.print" },
                        { BITMAPS::file_bom, wxString::FromUTF8( "BOM 出力" ), wxString::FromUTF8( "部品表CSVを出力" ), "pcbnew.EditorControl.generateBOM" },
                        { BITMAPS::plot, wxString::FromUTF8( "プロット (PDF/SVG/ガーバー)" ), wxString::FromUTF8( "図面・製造ファイルを出力" ), "common.Control.plot" },
                    },
                    {
                        { BITMAPS::print_button, wxString::FromUTF8( "印刷" ), wxString::FromUTF8( "プリンター出力" ), "common.Control.print" },
                        { BITMAPS::file_bom, wxString::FromUTF8( "BOM を生成" ), wxString::FromUTF8( "部品表出力" ), "pcbnew.EditorControl.generateBOM" },
                        { BITMAPS::plot, wxString::FromUTF8( "プロット..." ), wxString::FromUTF8( "PDF/SVG/DXF/ガーバー" ), "common.Control.plot" },
                    }
                },
                {
                    wxString::FromUTF8( "描画" ),
                    {
                        { BITMAPS::add_graphical_segments, wxString::FromUTF8( "線を描画" ), wxString::FromUTF8( "グラフィック線" ), "pcbnew.InteractiveDrawing.line" },
                        { BITMAPS::add_arc, wxString::FromUTF8( "円弧" ), wxString::FromUTF8( "グラフィック円弧" ), "pcbnew.InteractiveDrawing.arc" },
                        { BITMAPS::add_circle, wxString::FromUTF8( "円" ), wxString::FromUTF8( "グラフィック円" ), "pcbnew.InteractiveDrawing.circle" },
                        { BITMAPS::add_aligned_dimension, wxString::FromUTF8( "寸法線 (整列)" ), wxString::FromUTF8( "2点間の寸法線を描画" ), "pcbnew.InteractiveDrawing.alignedDimension" },
                    },
                    {
                        { BITMAPS::add_graphical_segments, wxString::FromUTF8( "線を描画" ), wxString::FromUTF8( "直線・折れ線" ), "pcbnew.InteractiveDrawing.line" },
                        { BITMAPS::add_arc, wxString::FromUTF8( "円弧を描画" ), wxString::FromUTF8( "円弧" ), "pcbnew.InteractiveDrawing.arc" },
                        { BITMAPS::add_circle, wxString::FromUTF8( "円を描画" ), wxString::FromUTF8( "円" ), "pcbnew.InteractiveDrawing.circle" },
                        { BITMAPS::add_rectangle, wxString::FromUTF8( "矩形を描画" ), wxString::FromUTF8( "四角形" ), "pcbnew.InteractiveDrawing.rectangle" },
                        { BITMAPS::add_aligned_dimension, wxString::FromUTF8( "整列寸法線" ), wxString::FromUTF8( "斜め/任意方向寸法" ), "pcbnew.InteractiveDrawing.alignedDimension" },
                        { BITMAPS::add_aligned_dimension, wxString::FromUTF8( "直交寸法線" ), wxString::FromUTF8( "水平・垂直寸法" ), "pcbnew.InteractiveDrawing.orthogonalDimension" },
                    }
                },
                {
                    wxString::FromUTF8( "属性" ),
                    {
                        { BITMAPS::edit_comp_ref, wxString::FromUTF8( "プロパティ編集" ), wxString::FromUTF8( "選択項目のプロパティを編集" ), "pcbnew.InteractiveEdit.properties" },
                        { BITMAPS::spreadsheet, wxString::FromUTF8( "プロパティ パネル" ), wxString::FromUTF8( "サイドプロパティパネル切替" ), "common.Control.showProperties" },
                    },
                    {
                        { BITMAPS::edit_comp_ref, wxString::FromUTF8( "プロパティ編集 (E)" ), wxString::FromUTF8( "詳細プロパティを開く" ), "pcbnew.InteractiveEdit.properties" },
                        { BITMAPS::spreadsheet, wxString::FromUTF8( "プロパティ パネル" ), wxString::FromUTF8( "パネル表示切替" ), "common.Control.showProperties" },
                    }
                },
                {
                    wxString::FromUTF8( "再番号付け" ),
                    {
                        { BITMAPS::annotate, wxString::FromUTF8( "地理的再アノテーション" ), wxString::FromUTF8( "基板上の配置順に部品番号を振り直し" ), "pcbnew.ReannotateTool.ShowReannotateDialog" },
                    },
                    {
                        { BITMAPS::annotate, wxString::FromUTF8( "地理的再アノテーション..." ), wxString::FromUTF8( "基板座標順にリファレンス再採番" ), "pcbnew.ReannotateTool.ShowReannotateDialog" },
                    }
                },
                selectGroup,
            }
        },
        // 3. ルール
        {
            wxString::FromUTF8( "ルール" ), false,
            {
                switchGroup,
                displayGroup,
                {
                    wxString::FromUTF8( "ルール" ),
                    {
                        { BITMAPS::options_board, wxString::FromUTF8( "デザインルール設定" ), wxString::FromUTF8( "クリアランス・配線幅・カスタムルール設定" ), "pcbnew.EditorControl.boardSetup" },
                        { BITMAPS::drc, wxString::FromUTF8( "DRC (デザインルールチェック)" ), wxString::FromUTF8( "クリアランス違反・未配線を自動検査" ), "pcbnew.DRCTool.runDRC" },
                    },
                    {
                        { BITMAPS::options_board, wxString::FromUTF8( "基板設定 (デザインルール)" ), wxString::FromUTF8( "制約・ネットクラス・カスタムルール" ), "pcbnew.EditorControl.boardSetup" },
                        { BITMAPS::drc, wxString::FromUTF8( "DRC 実行" ), wxString::FromUTF8( "デザインルールチェッカー実行" ), "pcbnew.DRCTool.runDRC" },
                    }
                },
                {
                    wxString::FromUTF8( "基本設定" ),
                    {
                        { BITMAPS::list_nets, wxString::FromUTF8( "ネット インスペクター" ), wxString::FromUTF8( "ネット別の配線長・ビア・クラス確認" ), "pcbnew.Control.showNetInspector" },
                        { BITMAPS::layers_manager, wxString::FromUTF8( "外観パネル" ), wxString::FromUTF8( "レイヤーと色の表示設定" ), "pcbnew.Control.showLayersManager" },
                    },
                    {
                        { BITMAPS::options_board, wxString::FromUTF8( "基板設定 (スタックアップ)" ), wxString::FromUTF8( "層構成と設計制約" ), "pcbnew.EditorControl.boardSetup" },
                        { BITMAPS::list_nets, wxString::FromUTF8( "ネット インスペクター" ), wxString::FromUTF8( "ネット詳細一覧" ), "pcbnew.Control.showNetInspector" },
                        { BITMAPS::layers_manager, wxString::FromUTF8( "外観パネル" ), wxString::FromUTF8( "レイヤー管理" ), "pcbnew.Control.showLayersManager" },
                    }
                },
                selectGroup,
            }
        },
        // 4. 製造
        {
            wxString::FromUTF8( "製造" ), false,
            {
                switchGroup,
                displayGroup,
                {
                    wxString::FromUTF8( "製造" ),
                    {
                        { BITMAPS::gerber_file, wxString::FromUTF8( "ガーバー出力 (プロット)" ), wxString::FromUTF8( "基板製造用ガーバーファイルを出力" ), "pcbnew.EditorControl.generateGerbers" },
                        { BITMAPS::add_via, wxString::FromUTF8( "ドリルファイル出力" ), wxString::FromUTF8( "Excellon ドリルファイルを生成" ), "pcbnew.EditorControl.generateDrillFiles" },
                        { BITMAPS::plot, wxString::FromUTF8( "ODB++ 出力" ), wxString::FromUTF8( "ODB++ 製造データを出力" ), "pcbnew.EditorControl.generateODBPPFile" },
                    },
                    {
                        { BITMAPS::gerber_file, wxString::FromUTF8( "ガーバーファイル出力..." ), wxString::FromUTF8( "JLCPCB等向けガーバー出力" ), "pcbnew.EditorControl.generateGerbers" },
                        { BITMAPS::add_via, wxString::FromUTF8( "ドリルファイル出力..." ), wxString::FromUTF8( "穴あけデータ生成" ), "pcbnew.EditorControl.generateDrillFiles" },
                        { BITMAPS::plot, wxString::FromUTF8( "ODB++ 出力..." ), wxString::FromUTF8( "統合製造データODB++" ), "pcbnew.EditorControl.generateODBPPFile" },
                        { BITMAPS::plot, wxString::FromUTF8( "IPC-2581 出力..." ), wxString::FromUTF8( "IPC-2581 製造データ" ), "pcbnew.EditorControl.generateIPC2581File" },
                    }
                },
                {
                    wxString::FromUTF8( "出力" ),
                    {
                        { BITMAPS::module, wxString::FromUTF8( "部品位置ファイル (POS)" ), wxString::FromUTF8( "SMT実装機用のPick & Place座標を出力" ), "pcbnew.EditorControl.generatePosFile" },
                        { BITMAPS::file_bom, wxString::FromUTF8( "BOM 出力" ), wxString::FromUTF8( "部品表CSVを出力" ), "pcbnew.EditorControl.generateBOM" },
                    },
                    {
                        { BITMAPS::module, wxString::FromUTF8( "部品位置ファイル (.pos)..." ), wxString::FromUTF8( "SMT実装座標出力" ), "pcbnew.EditorControl.generatePosFile" },
                        { BITMAPS::file_bom, wxString::FromUTF8( "BOM を生成..." ), wxString::FromUTF8( "実装用部品表" ), "pcbnew.EditorControl.generateBOM" },
                        { BITMAPS::spreadsheet, wxString::FromUTF8( "IPC-D-356 ネットリスト..." ), wxString::FromUTF8( "電気検査用テストデータ" ), "pcbnew.EditorControl.generateD356File" },
                        { BITMAPS::export_step, wxString::FromUTF8( "STEP 3D 出力..." ), wxString::FromUTF8( "筐体設計用3Dモデル" ), "pcbnew.EditorControl.exportSTEP" },
                    }
                },
                selectGroup,
            }
        },
        // 5. シミュレーション
        {
            wxString::FromUTF8( "シミュレーション" ), false,
            {
                switchGroup,
                displayGroup,
                {
                    wxString::FromUTF8( "解析・計算" ),
                    {
                        { BITMAPS::icon_pcbcalculator, wxString::FromUTF8( "計算機ツール" ), wxString::FromUTF8( "配線幅・特性インピーダンス・ビア電流計算" ), "common.Control.showCalculatorTools" },
                        { BITMAPS::list_nets, wxString::FromUTF8( "ネット インスペクター" ), wxString::FromUTF8( "配線長・遅延・ビア数解析" ), "pcbnew.Control.showNetInspector" },
                    },
                    {
                        { BITMAPS::icon_pcbcalculator, wxString::FromUTF8( "KiCad 計算機ツール" ), wxString::FromUTF8( "インピーダンス・電流容量計算" ), "common.Control.showCalculatorTools" },
                        { BITMAPS::list_nets, wxString::FromUTF8( "ネット インスペクター" ), wxString::FromUTF8( "配線長・ビア解析" ), "pcbnew.Control.showNetInspector" },
                        { BITMAPS::general_ratsnest, wxString::FromUTF8( "ラッツネスト表示切替" ), wxString::FromUTF8( "未配線ガイド線切替" ), "pcbnew.Control.showRatsnest" },
                    }
                },
                selectGroup,
            }
        },
        // 6. ライブラリ
        {
            wxString::FromUTF8( "ライブラリ" ), false,
            {
                switchGroup,
                {
                    wxString::FromUTF8( "ライブラリ" ),
                    {
                        { BITMAPS::module_editor, wxString::FromUTF8( "フットプリント エディター" ), wxString::FromUTF8( "フットプリントを作成・編集" ), "common.Control.showFootprintEditor" },
                        { BITMAPS::library_table, wxString::FromUTF8( "フットプリント ライブラリ管理" ), wxString::FromUTF8( "使用するフットプリントライブラリを管理" ), "common.SuiteControl.showFootprintLibTable" },
                        { BITMAPS::refresh, wxString::FromUTF8( "ライブラリから更新" ), wxString::FromUTF8( "配置済みフットプリントを最新へ更新" ), "pcbnew.GlobalEdit.updateFootprints" },
                        { BITMAPS::exchange, wxString::FromUTF8( "フットプリントを変更" ), wxString::FromUTF8( "配置済み部品を別フットプリントへ置換" ), "pcbnew.GlobalEdit.changeFootprints" },
                    },
                    {
                        { BITMAPS::module_editor, wxString::FromUTF8( "フットプリント エディター" ), wxString::FromUTF8( "フットプリント作成・編集" ), "common.Control.showFootprintEditor" },
                        { BITMAPS::library_table, wxString::FromUTF8( "フットプリント ライブラリを管理" ), wxString::FromUTF8( "ライブラリテーブル設定" ), "common.SuiteControl.showFootprintLibTable" },
                        { BITMAPS::refresh, wxString::FromUTF8( "ライブラリからフットプリントを更新" ), wxString::FromUTF8( "最新定義を再反映" ), "pcbnew.GlobalEdit.updateFootprints" },
                        { BITMAPS::exchange, wxString::FromUTF8( "フットプリントを変更" ), wxString::FromUTF8( "一括差し替え" ), "pcbnew.GlobalEdit.changeFootprints" },
                        { BITMAPS::libedit, wxString::FromUTF8( "フットプリント ブラウザー" ), wxString::FromUTF8( "ライブラリ一覧閲覧" ), "common.Control.showFootprintBrowser" },
                    }
                },
            }
        },
        // 7. ユーティリティ
        {
            wxString::FromUTF8( "ユーティリティ" ), false,
            {
                switchGroup,
                displayGroup,
                {
                    wxString::FromUTF8( "自動化" ),
                    {
                        { BITMAPS::py_script, wxString::FromUTF8( "Python コンソール" ), wxString::FromUTF8( "pcbnew Python スクリプトコンソールを開く" ), "pcbnew.Control.showPythonConsole" },
                        { BITMAPS::refresh, wxString::FromUTF8( "プラグインを更新" ), wxString::FromUTF8( "外部プラグインを再読み込み" ), "common.API.pluginsReload" },
                    },
                    {
                        { BITMAPS::py_script, wxString::FromUTF8( "Python スクリプトコンソール" ), wxString::FromUTF8( "対話型スクリプト実行" ), "pcbnew.Control.showPythonConsole" },
                        { BITMAPS::refresh, wxString::FromUTF8( "プラグインを更新" ), wxString::FromUTF8( "プラグイン再読込" ), "common.API.pluginsReload" },
                        { BITMAPS::open_project, wxString::FromUTF8( "プラグインフォルダを開く" ), wxString::FromUTF8( "アクションプラグイン配置先" ), "pcbnew.ScriptingTool.pluginsShowFolder" },
                    }
                },
                {
                    wxString::FromUTF8( "アドイン" ),
                    {
                        { BITMAPS::preference, wxString::FromUTF8( "環境設定" ), wxString::FromUTF8( "KiCadのテーマ・操作・ホットキー設定" ), "common.SuiteControl.openPreferences" },
                    },
                    {
                        { BITMAPS::preference, wxString::FromUTF8( "環境設定" ), wxString::FromUTF8( "KiCad全体の設定" ), "common.SuiteControl.openPreferences" },
                        { BITMAPS::options_board, wxString::FromUTF8( "基板設定" ), wxString::FromUTF8( "プロジェクトの基板設定" ), "pcbnew.EditorControl.boardSetup" },
                    }
                },
                selectGroup,
            }
        },
        // 8. KiCAD (FusionになくKiCad PCBにしかない独自機能まとめ)
        {
            wxString::FromUTF8( "KiCAD" ), true,
            {
                switchGroup,
                {
                    wxString::FromUTF8( "高度配線・調整" ),
                    {
                        { BITMAPS::ps_diff_pair, wxString::FromUTF8( "差動ペア配線" ), wxString::FromUTF8( "高速信号の差動ペアを同時配線" ), "pcbnew.InteractiveRouter.DiffPair" },
                        { BITMAPS::ps_tune_length, wxString::FromUTF8( "配線長調整 (単線)" ), wxString::FromUTF8( "ミアンダを挿入して等長配線" ), "pcbnew.LengthTuner.TuneSingleTrack" },
                        { BITMAPS::router_len_tuner_setup, wxString::FromUTF8( "差動ペア長・スキュー調整" ), wxString::FromUTF8( "差動ペアの位相・長さを調整" ), "pcbnew.LengthTuner.TuneDiffPair" },
                        { BITMAPS::teardrop_rect_sizes, wxString::FromUTF8( "ティアドロップ編集" ), wxString::FromUTF8( "パッド・ビア接続部にティアドロップを追加" ), "pcbnew.GlobalEdit.editTeardrops" },
                    },
                    {
                        { BITMAPS::ps_diff_pair, wxString::FromUTF8( "差動ペア配線" ), wxString::FromUTF8( "差動信号ペアを配線" ), "pcbnew.InteractiveRouter.DiffPair" },
                        { BITMAPS::ps_tune_length, wxString::FromUTF8( "単線配線長調整" ), wxString::FromUTF8( "等長ミアンダ生成" ), "pcbnew.LengthTuner.TuneSingleTrack" },
                        { BITMAPS::router_len_tuner_setup, wxString::FromUTF8( "差動ペア配線長調整" ), wxString::FromUTF8( "差動ペア等長調整" ), "pcbnew.LengthTuner.TuneDiffPair" },
                        { BITMAPS::router_len_tuner_setup, wxString::FromUTF8( "差動ペア スキュー調整" ), wxString::FromUTF8( "ペア内位相差補正" ), "pcbnew.LengthTuner.TuneDiffPairSkew" },
                        { BITMAPS::teardrop_rect_sizes, wxString::FromUTF8( "ティアドロップ編集" ), wxString::FromUTF8( "一括ティアドロップ設定" ), "pcbnew.GlobalEdit.editTeardrops" },
                        { BITMAPS::width_track_via, wxString::FromUTF8( "配線とビアを一括編集" ), wxString::FromUTF8( "幅・径の一括変更" ), "pcbnew.GlobalEdit.editTracksAndVias" },
                    }
                },
                {
                    wxString::FromUTF8( "特殊配置・形状" ),
                    {
                        { BITMAPS::add_keepout_area, wxString::FromUTF8( "ルール領域 (キープアウト)" ), wxString::FromUTF8( "配線・ビア・ベタ禁止領域を配置" ), "pcbnew.InteractiveDrawing.ruleArea" },
                        { BITMAPS::add_textbox, wxString::FromUTF8( "テキストボックス" ), wxString::FromUTF8( "枠付きテキストボックスを配置" ), "pcbnew.InteractiveDrawing.textbox" },
                        { BITMAPS::table, wxString::FromUTF8( "表を描画" ), wxString::FromUTF8( "製造注記などのテーブルを配置" ), "pcbnew.InteractiveDrawing.drawTable" },
                        { BITMAPS::add_pcb_target, wxString::FromUTF8( "基板ターゲット" ), wxString::FromUTF8( "アライメントターゲットを配置" ), "pcbnew.InteractiveDrawing.setAnchor" },
                        { BITMAPS::export_step, wxString::FromUTF8( "STEP 3D 出力" ), wxString::FromUTF8( "3D CAD用STEPファイルをエクスポート" ), "pcbnew.EditorControl.exportSTEP" },
                    },
                    {
                        { BITMAPS::add_keepout_area, wxString::FromUTF8( "ルール領域を描画" ), wxString::FromUTF8( "キープアウト・カスタムルール領域" ), "pcbnew.InteractiveDrawing.ruleArea" },
                        { BITMAPS::add_textbox, wxString::FromUTF8( "テキストボックス" ), wxString::FromUTF8( "枠付き注記" ), "pcbnew.InteractiveDrawing.textbox" },
                        { BITMAPS::table, wxString::FromUTF8( "表を描画" ), wxString::FromUTF8( "テーブル作成" ), "pcbnew.InteractiveDrawing.drawTable" },
                        { BITMAPS::add_zone, wxString::FromUTF8( "グラフィックポリゴン" ), wxString::FromUTF8( "任意多角形を描画" ), "pcbnew.InteractiveDrawing.graphicPolygon" },
                        { BITMAPS::add_pcb_target, wxString::FromUTF8( "ドリル/配置原点設定" ), wxString::FromUTF8( "製造出力の基準原点" ), "pcbnew.EditorControl.drillOrigin" },
                        { BITMAPS::export_step, wxString::FromUTF8( "STEP 3D 出力" ), wxString::FromUTF8( "3Dモデル出力" ), "pcbnew.EditorControl.exportSTEP" },
                    }
                },
                {
                    wxString::FromUTF8( "KiCad独自連携" ),
                    {
                        { BITMAPS::update_pcb_from_sch, wxString::FromUTF8( "回路図から基板を更新 (F8)" ), wxString::FromUTF8( "SCHの変更をPCBへ同期" ), "common.Control.updatePcbFromSchematic" },
                        { BITMAPS::update_sch_from_pcb, wxString::FromUTF8( "基板から回路図を更新" ), wxString::FromUTF8( "PCBの変更をSCHへ逆反映" ), "common.Control.updateSchematicFromPCB" },
                        { BITMAPS::hierarchy_nav, wxString::FromUTF8( "デザインブロック" ), wxString::FromUTF8( "再利用PCBブロックパネル" ), "pcbnew.PcbDesignBlockControl.showDesignBlockPanel" },
                        { BITMAPS::cleanup_tracks_and_vias, wxString::FromUTF8( "配線・ビア一括整理" ), wxString::FromUTF8( "冗長な配線・ビアを自動クリーンアップ" ), "pcbnew.GlobalEdit.cleanupTracksAndVias" },
                    },
                    {
                        { BITMAPS::update_pcb_from_sch, wxString::FromUTF8( "回路図から基板を更新 (F8)" ), wxString::FromUTF8( "SCH→PCB同期" ), "common.Control.updatePcbFromSchematic" },
                        { BITMAPS::update_sch_from_pcb, wxString::FromUTF8( "基板から回路図を更新" ), wxString::FromUTF8( "PCB→SCH逆同期" ), "common.Control.updateSchematicFromPCB" },
                        { BITMAPS::hierarchy_nav, wxString::FromUTF8( "デザインブロック パネル" ), wxString::FromUTF8( "レイアウトブロック再利用" ), "pcbnew.PcbDesignBlockControl.showDesignBlockPanel" },
                        { BITMAPS::cleanup_tracks_and_vias, wxString::FromUTF8( "配線とビアのクリーンアップ" ), wxString::FromUTF8( "不要配線・ビア削除" ), "pcbnew.GlobalEdit.cleanupTracksAndVias" },
                        { BITMAPS::cleanup_tracks_and_vias, wxString::FromUTF8( "未使用パッドを削除" ), wxString::FromUTF8( "内層未使用パッド除去" ), "pcbnew.GlobalEdit.removeUnusedPads" },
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


wxWindow* FUSION_PCB_RIBBON::buildTabPage( const std::vector<GROUP_SPEC>& aGroups )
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
                int             id = wxID_HIGHEST + 200 + static_cast<int>( idx );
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
