@echo off
rem Deploy repository into the game mods folder and refresh Workshop staging.
setlocal

set "SRC=%~dp0.."
for /f "usebackq delims=" %%I in (`python "%~dp0_config.py" id`) do set "MOD_ID=%%I"
if "%MOD_ID%"=="" (
  echo [B4D] ERROR: could not read id from b4d.toml
  exit /b 1
)
set "DST=%USERPROFILE%\Zomboid\mods\%MOD_ID%"

if not exist "%SRC%\42\mod.info" (
  echo [B4D] ERROR: 42\mod.info not found in %SRC%
  echo [B4D] B42 reads the manifest only from the version folder.
  exit /b 1
)

if not exist "%USERPROFILE%\Zomboid\mods" mkdir "%USERPROFILE%\Zomboid\mods"

robocopy "%SRC%" "%DST%" /MIR /NFL /NDL /NJH /NJS /NP ^
  /XD ".git" "tools" "docs" "__pycache__" ".venv" "dist" ^
  /XF "AGENTS.md" "README.md" "CHANGELOG.md" ".gitignore" ".gitattributes" "b4d.toml" "*.zip" "*.log" >nul

set RC=%ERRORLEVEL%
if %RC% GEQ 8 (
  echo [B4D] ERROR: robocopy failed with code %RC%
  exit /b %RC%
)

echo [B4D] deployed %MOD_ID% to "%DST%"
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
  echo [B4D] WARN: stage_workshop.py failed — mods deployed, staging may be stale
  exit /b 0
)

exit /b 0
