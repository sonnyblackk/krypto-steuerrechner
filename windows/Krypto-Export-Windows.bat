@echo off
setlocal EnableExtensions
title Krypto-Export
rem Krypto-Export fuer Windows: startet den gefuehrten Assistenten von krypto_api_export.py.
rem Laedt Spot-Trades, Futures-Ergebnisse und Ein-/Auszahlungen ueber die Boersen-API
rem und speichert sie als CSV im Download-Ordner. Nur API-Schluessel mit Leserechten verwenden.
rem Gespeichert wird nichts. Diese Datei muss im selben Ordner wie krypto_api_export.py liegen.

set "HERE=%~dp0"
set "SCRIPT=%HERE%krypto_api_export.py"
if not exist "%SCRIPT%" set "SCRIPT=%HERE%..\krypto_api_export.py"
if not exist "%SCRIPT%" goto noscript

set "PY="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>nul && set "PY=python"
if not defined PY goto nopython

%PY% -c "import ccxt; ccxt.bitget().privateUtaGetV3TradeFills" >nul 2>nul
if not errorlevel 1 goto run
echo Installiere bzw. aktualisiere ccxt, einmalig, dauert etwa eine Minute ...
echo Installing or updating ccxt, one time, takes about a minute ...
%PY% -m pip install --user --disable-pip-version-check ccxt==4.5.97
if errorlevel 1 goto pipfail

:run
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
%PY% "%SCRIPT%" --assistent
echo.
pause
exit /b 0

:nopython
echo Python 3.9 oder neuer fehlt. Installiere Python von python.org und hake dabei
echo "Add python.exe to PATH" an. Danach diese Datei erneut starten.
echo.
echo Python 3.9 or newer is missing. Install it from python.org and tick
echo "Add python.exe to PATH". Then start this file again.
start "" "https://www.python.org/downloads/windows/"
pause
exit /b 1

:pipfail
echo Die Installation von ccxt ist fehlgeschlagen, Details stehen oben.
echo Installing ccxt failed, see the details above.
pause
exit /b 1

:noscript
echo krypto_api_export.py fehlt. Bitte zuerst die ganze ZIP-Datei entpacken
echo mit Rechtsklick und "Alle extrahieren", dann die .bat im entpackten Ordner starten.
echo krypto_api_export.py not found. Please unzip the whole ZIP file first
echo with right-click and "Extract all", then start the .bat in the unzipped folder.
pause
exit /b 1
