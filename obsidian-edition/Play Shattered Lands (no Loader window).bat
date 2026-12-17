@echo off
rem Starts Dark Sun: Shattered Lands with the in-game rolls, THAC0, saves, thief skills and spell slots,
rem and no Loader window (the dice log runs unseen until the game closes).
pushd "%~dp0"
call "%~dp0dsloader\find-python.bat"
if errorlevel 1 exit /b 1
start "" %PYW% -m dsloader play
