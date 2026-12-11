@echo off
rem Live Search do PoE 2 - avisa quando aparece item novo no trade
chcp 65001 >nul
title Live Search PoE 2
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (py -3 live.py %*) else (python live.py %*)
echo.
pause
