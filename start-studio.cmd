@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>nul || (echo Python 3.10+ is required. & pause & exit /b 1)
where node >nul 2>nul || (echo Node.js 20+ is required. & pause & exit /b 1)
if not exist "node_modules\playwright-core\package.json" (
  call npm ci --ignore-scripts --no-audit --no-fund
  if errorlevel 1 (pause & exit /b 1)
)
node studio\runner.cjs --check
if errorlevel 1 (pause & exit /b 1)
python studio.py
if errorlevel 1 pause
