@echo off
echo ========================================
echo ChemLab - Windows Executable Builder
echo ========================================
echo.

REM Clean previous builds
if exist build (
    echo Cleaning old build files...
    rmdir /s /q build
)
if exist dist (
    rmdir /s /q dist
)
if exist ChemLab.spec (
    del ChemLab.spec
)

echo.
echo Installing PyInstaller...
pip install pyinstaller --quiet

echo.
echo ========================================
echo Building ChemLab.exe...
echo This may take 2-5 minutes...
echo ========================================
echo.

pyinstaller --onefile --windowed --name ChemLab main.py --add-data "data;data" --add-data "database;database" --hidden-import=customtkinter --hidden-import=PIL --hidden-import=matplotlib --hidden-import=numpy --hidden-import=reportlab

echo.
echo.
if exist dist\ChemLab.exe (
    echo ========================================
    echo     SUCCESS! ChemLab.exe Created!
    echo ========================================
    echo.
    echo Location: dist\ChemLab.exe
    for %%A in (dist\ChemLab.exe) do echo Size: %%~zA bytes
    echo.
    echo You can now share dist\ChemLab.exe with anyone!
    echo.
    echo Opening folder...
    explorer dist
) else (
    echo ========================================
    echo ERROR: Build failed!
    echo ========================================
    echo.
    echo Try running: python main.py
    echo to check if the app works first.
)

echo.
pause
