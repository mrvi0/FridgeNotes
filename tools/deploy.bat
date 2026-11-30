@echo off
rem Fridge Notes — деплой репозитория в игровую папку модов + Workshop staging.
setlocal

set "SRC=%~dp0.."
set "DST=%USERPROFILE%\Zomboid\mods\FridgeNotes"

if not exist "%SRC%\42\mod.info" (
  echo [FN] ERROR: 42\mod.info not found in %SRC%
  exit /b 1
)

if not exist "%USERPROFILE%\Zomboid\mods" mkdir "%USERPROFILE%\Zomboid\mods"

robocopy "%SRC%" "%DST%" /MIR /NFL /NDL /NJH /NJS /NP ^
  /XD ".git" "tools" "docs" "dist" "__pycache__" ".venv" ^
  /XF "AGENTS.md" "README.md" "CHANGELOG.md" ".gitignore" ".gitattributes" "*.zip" "*.log" >nul

set RC=%ERRORLEVEL%
if %RC% GEQ 8 (
  echo [FN] ERROR: robocopy failed with code %RC%
  exit /b %RC%
)

echo [FN] deployed to "%DST%"
dir /b "%DST%"

set "STAGE_OK=0"
where py >nul 2>&1 && py -3 "%SRC%\tools\stage_workshop.py" && set "STAGE_OK=1"
if "%STAGE_OK%"=="0" (
  where python >nul 2>&1 && python "%SRC%\tools\stage_workshop.py" && set "STAGE_OK=1"
)
if "%STAGE_OK%"=="0" (
  where python3 >nul 2>&1 && python3 "%SRC%\tools\stage_workshop.py" && set "STAGE_OK=1"
)
if "%STAGE_OK%"=="0" (
  echo [FN] WARN: stage_workshop.py failed — mods deployed, staging may be stale
  exit /b 0
)

exit /b 0
