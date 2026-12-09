@echo off
setlocal
cd /d "%~dp0"

echo ==========================================
echo          SANL 1.1 - Windows build
echo ==========================================

where python >nul 2>nul
if errorlevel 1 (
    echo ERROR: Python was not found in PATH.
    echo Install Python 3.11 or later and retry.
    exit /b 1
)

echo.
echo [1/3] Installing/updating PyInstaller...
python -m pip install --upgrade pyinstaller
if errorlevel 1 goto :error

echo.
echo [2/3] Building sanl.exe...
python -m PyInstaller --clean --noconfirm --onefile --console --name sanl --paths "." sanl_entry.py
if errorlevel 1 goto :error

echo.
echo [3/3] Checking generated executable...
if not exist "dist\sanl.exe" (
    echo ERROR: dist\sanl.exe was not generated.
    exit /b 1
)

dist\sanl.exe --version
if errorlevel 1 goto :error

echo.
echo BUILD SUCCESSFUL: %CD%\dist\sanl.exe
echo.
echo Test publication with:
echo dist\sanl.exe publish "examples\SANL_Official_Example.sla"
exit /b 0

:error
echo.
echo BUILD FAILED. Read the error messages above.
exit /b 1
