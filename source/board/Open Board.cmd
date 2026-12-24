@echo off
setlocal
cd /d "%~dp0"
set "PATH=%~dp0tools;%PATH%"
where node >nul 2>&1 || (echo Install Node.js 22 or later. & pause & exit /b 1)
where gh >nul 2>&1 || (echo Install GitHub CLI. & pause & exit /b 1)
gh auth status -h github.com >nul 2>&1
if errorlevel 1 (
  echo Sign in through GitHub to allow GitHub CLI to read Project 2.
  echo Review the permissions in your browser. Press Ctrl+C to cancel.
  gh auth login --web --hostname github.com --git-protocol https --scopes read:project
  if errorlevel 1 (pause & exit /b 1)
)
node start.mjs --open
if errorlevel 1 pause
