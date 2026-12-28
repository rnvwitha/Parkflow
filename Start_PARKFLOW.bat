@echo off
setlocal
pushd "%~dp0"
if errorlevel 1 goto folder_error
py -3 --version >nul 2>&1
if not errorlevel 1 goto py_launcher
python --version >nul 2>&1
if not errorlevel 1 goto python_command
echo Python 3 was not found. Install Python 3 and reopen this file.
goto failed

:py_launcher
py -3 -B main.py
goto check_result

:python_command
python -B main.py

:check_result
if errorlevel 1 goto failed
popd
exit /b 0

:failed
popd
pause
exit /b 1

:folder_error
echo Extract the entire ZIP into a writable folder and try again.
pause
exit /b 1
