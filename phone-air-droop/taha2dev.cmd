@echo off
REM Taha2Dev WiFiLab — Windows launcher (local simulation only)
setlocal
set "ROOT=%~dp0"
set "PYTHONPATH=%ROOT%src;%PYTHONPATH%"
where python >nul 2>&1
if %ERRORLEVEL%==0 (
  python -m taha2dev %*
  exit /b %ERRORLEVEL%
)
where py >nul 2>&1
if %ERRORLEVEL%==0 (
  py -3 -m taha2dev %*
  exit /b %ERRORLEVEL%
)
echo Taha2Dev WiFiLab
echo Python 3 is required. Install it from python.org and re-run.
exit /b 1
