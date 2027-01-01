
@echo off
title PrepPulse - Update All Downloads

cd /d "%~dp0"

echo.
echo ========================================
echo   PREPPULSE DOWNLOAD SYNCHRONIZER
echo ========================================
echo.

python update-all-downloads.py

if errorlevel 1 (
    echo.
    echo ERROR: Synchronization failed.
) else (
    echo.
    echo SUCCESS: Both applications updated!
)

echo.
pause
