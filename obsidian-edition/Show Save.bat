@echo off
rem Drag a save file (SAVE01.SAV, SAVB01.SAV and on; Shattered Lands' or Wake of the Ravager's)
rem onto this file to see the party stored in it.
if "%~1"=="" (
  echo Drag a save file such as SAVE01.SAV onto "Show Save.bat" to see its party.
  pause
  exit /b 1
)
pushd "%~dp0"
call "%~dp0dsloader\find-python.bat"
if errorlevel 1 exit /b 1
%PY% -m dsloader save "%~1"
pause
