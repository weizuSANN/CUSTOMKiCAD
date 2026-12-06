@echo off
REM Launch Fusion-style Ribbon Bar (background) + KiCad 10 Schematic Editor
start "" pythonw "%~dp0scripts\fusion_ribbon.py"
start "" "C:\Users\miken\AppData\Local\Programs\KiCad\10.0\bin\eeschema.exe" %*
