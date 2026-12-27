@echo off
setlocal
cd /d "%~dp0"
if exist "runtime\python\python.exe" goto portable
where python >nul 2>nul || (echo Python 3.10+ is required. & goto failed)
where node >nul 2>nul || (echo Node.js 20+ is required. & goto failed)
if not exist "node_modules\playwright-core\package.json" (
  call npm ci --ignore-scripts --no-audit --no-fund
  if errorlevel 1 goto failed
)
node studio\runner.cjs --check
if errorlevel 1 goto failed
python studio.py %*
if errorlevel 1 goto failed
exit /b 0

:portable
if not exist "runtime\node\node.exe" goto incomplete
if not exist "node_modules\playwright-core\package.json" goto incomplete
"runtime\node\node.exe" studio\runner.cjs --check
if errorlevel 1 goto failed
"runtime\python\python.exe" -X utf8 studio.py %*
if errorlevel 1 goto failed
exit /b 0

:incomplete
echo Extract the entire Windows x64 ZIP to a writable folder.
:failed
pause
exit /b 1
