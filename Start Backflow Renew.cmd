@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 goto python_launcher
for /d %%R in ("%ProgramFiles%\WindowsApps\OpenAI.CodexPrimaryRuntime.*") do if exist "%%~fR\dependencies\python\python.exe" set "BACKFLOW_PYTHON=%%~fR\dependencies\python\python.exe"
if defined BACKFLOW_PYTHON (
  "%BACKFLOW_PYTHON%" server.py --seed
  goto finished
)
python server.py --seed
goto finished
:python_launcher
py -3 server.py --seed
:finished
echo.
echo Backflow Renew stopped. Read any messages above.
pause
