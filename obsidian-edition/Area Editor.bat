@echo off
setlocal
pushd "%~dp0"
call "%~dp0dsloader\find-python.bat"
if errorlevel 1 goto failed
%PY% -c "from PIL import ImageTk" 2>nul
if not errorlevel 1 goto run
rem Pillow draws the editor's pictures. Install it for this user, as Python was.
echo The area editor needs Pillow (free, from pypi.org). Installing it now...
%PY% -m pip --version >nul 2>nul || %PY% -m ensurepip --user
%PY% -m pip install --user --disable-pip-version-check Pillow
%PY% -c "from PIL import ImageTk" 2>nul
if not errorlevel 1 goto run
echo.
echo Pillow couldn't be installed. Check the internet connection, or run this
echo command yourself and try again:
echo %PY% -m pip install Pillow
pause
goto failed

:run
%PY% -m dsloader.editor %*
if errorlevel 1 (
  pause
  goto failed
)
popd
exit /b 0

:failed
popd
exit /b 1
