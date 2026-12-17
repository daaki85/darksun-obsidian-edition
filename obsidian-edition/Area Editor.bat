@echo off
pushd "%~dp0"
call "%~dp0dsloader\find-python.bat"
if errorlevel 1 exit /b 1
%PY% -c "from PIL import ImageTk" 2>nul
if errorlevel 1 (
  echo The area editor needs Pillow. Install it with this command and try again.
  echo %PY% -m pip install Pillow
  pause
  exit /b 1
)
%PY% -m dsloader.editor %*
if errorlevel 1 pause
popd
