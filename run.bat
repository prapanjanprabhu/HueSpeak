@echo off
rem Usage: run.bat PHOTO_FOLDER [OUTPUT.csv]
setlocal
set "ROOT=%~dp0"
set "PY=%ROOT%.venv\Scripts\python.exe"
if "%~1"=="" (
  echo Usage: run.bat PHOTO_FOLDER [OUTPUT.csv]
  exit /b 2
)
if not exist "%ROOT%.venv\ready" (
  echo First run: installing libraries. This needs the internet once.
  where py >nul 2>nul && (py -3 -m venv "%ROOT%.venv") || (python -m venv "%ROOT%.venv")
  "%PY%" -m pip install --quiet --disable-pip-version-check -r "%ROOT%requirements.txt" || exit /b 1
  echo ok> "%ROOT%.venv\ready"
)
set "PYTHONPATH=%ROOT%"
set "PYTHONUTF8=1"
rem A quoted folder ending in a backslash would swallow the next argument.
set "PHOTOS=%~1"
if "%PHOTOS:~-1%"=="\" set "PHOTOS=%PHOTOS%."
if "%~2"=="" (
  "%PY%" -m huespeak "%PHOTOS%"
) else (
  "%PY%" -m huespeak "%PHOTOS%" "%~2"
)
exit /b %errorlevel%
