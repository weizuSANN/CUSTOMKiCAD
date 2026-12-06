# KiCad 10 Fusion-Style UI (SCH)

Autodesk Fusion Electronics 風の **6 タブ・ネイティブリボンバー（デザイン / ドキュメント / 検証 / ライブラリ / ユーティリティ / KiCAD）** と **Fusion 風 SVG アイコン・SCH カラーテーマ** を KiCad 10 回路図エディタ（Eeschema）へ組み込むプロジェクトです。

## 構成
- `patch/eeschema/widgets/fusion_sch_ribbon.h` / `.cpp` — wxWidgets C++ ネイティブ 6 タブリボンバー（`m_toolManager->RunAction()` 直接実行、常に左端固定の「切り替え 2D PCB」、各グループ下部の日本語ラベル＋説明付き展開メニュー `▾`）
- `scripts/apply_kicad_patch.py` — KiCad 10.0.8 ソースコードへネイティブリボンを組み込み、旧 `TopMainToolbar` と差し替えるパッチスクリプト
- `svg/sch/` & `scripts/generate_svgs.py` / `scripts/build_icons.py` — Fusion 風＋KiCAD専用項目 SVG アイコン（全77種 × dark/light = 154 SVG）と `images.tar.gz` ビルダー
- `colors/fusion_sch.json` — Fusion SCH 風カラーテーマ（白背景・緑ネット・ディープレッドシンボル）
- `scripts/package_portable_zip.py` — ビルド済み KiCad を **ポータブル単体版 ZIP** と **軽量パッチ版 ZIP** の 2 種類にパッケージ化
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
2. GitHub リポジトリの **Actions** タブ → **Build KiCad 10 Fusion SCH (Windows x64 ZIP)** → **Run workflow** をクリックします（`kicad_tag` はデフォルト `10.0.8`）。
3. 完了後、**Artifacts** から以下の 2 種類の ZIP をダウンロードできます（`v1.0.0` のようなタグを push すれば自動で GitHub Release にも公開されます）：
   - `kicad-10.0.8-fusion-sch-win64-portable.zip` — 解凍して `Launch_KiCad_Fusion_SCH.bat` を開くだけで既存 KiCad を汚さず独立起動できるポータブル版
   - `kicad-10.0.8-fusion-sch-win64-patch.zip` — `_eeschema.dll`・`images.tar.gz`・`fusion_sch.json` の軽量差分パッケージ

## ツールバーのみ（無改造 KiCad 10 向け）の修復・復元
```powershell
# 単体ツールバー版の修復（KiCad全終了後に実行）
python scripts/fix_toolbar.py

# 導入前の状態へ完全復元
python scripts/restore_backup.py
```
