@echo off
echo ==============================================
echo Installing requirements...
pip install customtkinter tkinterdnd2 pyinstaller
echo.
echo ==============================================
echo Building RTX VSR Upscaler executable...
:: Adding tkinterdnd2 as hidden import and copy its hooks/data so it packages correctly inside --onefile
pyinstaller --noconfirm --onefile --windowed --name "RTX_VSR_Upscaler" --hidden-import tkinterdnd2 --collect-data tkinterdnd2 main.py
echo.
echo ==============================================
echo Build finished! Check the 'dist' folder for 'RTX_VSR_Upscaler.exe'.
pause
