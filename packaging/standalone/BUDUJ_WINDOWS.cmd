@echo off
setlocal
rem Build host only. The generated kit supplies its own version/source metadata.
py -3.13 "%~dp0repo\packaging\standalone\start_windows_kit.py"
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" echo Budowanie nieudane. Zachowaj komunikaty oraz katalog work. Nie pomijaj testow.
exit /b %RESULT%
