@echo off
setlocal
py -m venv .venv 2>nul || python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt pyinstaller

pyinstaller --onefile --noconfirm --clean ^
  --name mrs-intel ^
  --collect-all phonenumbers ^
  --collect-submodules dns ^
  --collect-submodules whois ^
  --collect-all rich ^
  main.py

echo.
echo Built: dist\mrs-intel.exe
echo Double-click it, or run "mrs-intel.exe user somehandle" from a terminal.
pyinstaller --onefile --windowed --noconfirm --clean ^
  --name mrs-intelligence ^
  --icon mrs_intel\assets\icon.ico ^
  --add-data "mrs_intel\assets;mrs_intel\assets" ^
  --collect-all phonenumbers ^
  --collect-submodules dns ^
  --collect-submodules whois ^
  --collect-all rich ^
  gui_main.py

echo Built GUI: dist\mrs-intelligence.exe
endlocal
