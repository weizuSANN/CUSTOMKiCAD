# KiCad 10 Fusion-Style UI (SCH + PCB)

Autodesk Fusion Electronics 風の **ネイティブ C++ リボンバー（SCH: 6 タブ / PCB: 8 タブ）** と **Fusion 風 SVG アイコン（全99種 × dark/light = 198 SVG）・カラーテーマ** を KiCad 10（Eeschema + Pcbnew）へ組み込み、GitHub Actions で Windows x64 ZIP を自動ビルドするプロジェクトです。

## 構成
- `patch/eeschema/widgets/fusion_sch_ribbon.h` / `.cpp` — SCH 用ネイティブ 6 タブリボン（`デザイン | ドキュメント | 検証 | ライブラリ | ユーティリティ | KiCAD`、左端固定「切り替え 2D PCB」）
- `patch/pcbnew/widgets/fusion_pcb_ribbon.h` / `.cpp` — PCB 用ネイティブ 8 タブリボン（`デザイン | ドキュメント | ルール | 製造 | シミュレーション | ライブラリ | ユーティリティ | KiCAD`、左端固定「切り替え SCH / 3D PCB」）
- `scripts/apply_kicad_patch.py` — KiCad 10.0.8 ソースコード（Eeschema + Pcbnew 両方）へネイティブリボンを組み込み、旧 `TopMainToolbar` と差し替えるパッチスクリプト
- `svg/sch/` & `scripts/generate_svgs.py` / `scripts/build_icons.py` — SCH・PCB・KiCAD専用項目 SVG アイコン（198 SVG）と `images.tar.gz` ビルダー
- `colors/fusion_sch.json` — Fusion 風 SCH（白背景・緑ネット）＆ PCB（黒背景・赤F.Cu・青B.Cu）カラーテーマ
- `scripts/package_portable_zip.py` — **ポータブル単体版 ZIP** と **軽量パッチ版 ZIP** の 2 種類にパッケージ化
- `.github/workflows/build-kicad-fusion-win64.yml` — GitHub Actions 上で KiCad 10.0.8 を自動ビルド＆ZIP 出力するワークフロー

## GitHub Actions で Windows 向け ZIP をビルドする手順
1. このフォルダ (`kicad-fusion-ui`) を GitHub の新規リポジトリに push します：
   ```powershell
   cd c:\Users\miken\Desktop\TestField\kicad-fusion-ui
   git init
   git add .
   git commit -m "Add KiCad 10 Fusion SCH native ribbon patch and CI build"
   git branch -M main
   git remote add origin https://github.com/<あなたのユーザー名>/<リポジトリ名>.git
   git push -u origin main
   ```
2. GitHub リポジトリの **Actions** タブ → **Build KiCad 10 Fusion SCH+PCB (Windows x64 ZIP)** → **Run workflow** をクリックします（`kicad_tag` はデフォルト `10.0.8`）。
3. 完了後、**Artifacts** から以下の 2 種類の ZIP をダウンロードできます（`v1.0.0` のようなタグを push すれば自動で GitHub Release にも公開されます）：
   - `kicad-10.0.8-fusion-win64-portable.zip` — 解凍して `Launch_KiCad_Fusion.bat` / `Launch_KiCad_Fusion_SCH.bat` / `Launch_KiCad_Fusion_PCB.bat` を開くだけで既存 KiCad を汚さず独立起動できるポータブル版
   - `kicad-10.0.8-fusion-win64-patch.zip` — `_eeschema.dll`・`_pcbnew.dll`・`images.tar.gz`・`fusion_sch.json` の軽量差分パッケージ

## ツールバーのみ（無改造 KiCad 10 向け）の修復・復元
```powershell
# 単体ツールバー版の修復（KiCad全終了後に実行）
python scripts/fix_toolbar.py

# 導入前の状態へ完全復元
python scripts/restore_backup.py
```
