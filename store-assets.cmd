@echo off
rem For cmd and PowerShell on Windows. Everything happens in store-assets.py.
setlocal
for %%P in (py python python3) do (
  %%P -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>&1 && (
    set "SA_PYTHON=%%P"
    goto run
  )
)
echo store-assets: needs Python 3.9 or newer, https://www.python.org/downloads/ 1>&2
exit /b 1
:run
"%SA_PYTHON%" "%~dp0store-assets.py" %*
exit /b %ERRORLEVEL%
