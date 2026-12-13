@echo off
cd /d "%~dp0"
py -3 refresh.py
if errorlevel 1 echo Refresh failed. Previous snapshots are unchanged.
pause
