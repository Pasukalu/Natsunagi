@echo off
setlocal EnableExtensions DisableDelayedExpansion
if not exist "Natsunagi\Assets\Nagi\Natsunagi.unity" (
  echo Please run from the Natsunagi workspace root.
  exit /b 1
)
if exist "Natsunagi\Temp\UnityLockfile" (
  echo If the world is open, choose Natsunagi - Walk in ClientSim from Unity.
  exit /b 1
)
if not exist "Natsunagi\Packages\com.vrchat.worlds\package.json" (
  echo Restore the VRChat Worlds SDK with Creator Companion before opening this project.
  exit /b 4
)
if not exist "QA\" mkdir "QA"
set "LETTER="
for %%L in (N J Q V W X Y Z) do if not defined LETTER (
  if not exist "%%L:\" (
    "%SystemRoot%\System32\subst.exe" %%L: "%CD%" >nul 2>&1
    if not errorlevel 1 set "LETTER=%%L:"
  )
)
if not defined LETTER (
  echo Could not allocate a temporary drive letter. Open Natsunagi from an ASCII path instead.
  exit /b 2
)
set "UNITYEXE=%LETTER%\Work\Unity22\Editor\Unity.exe"
if not exist "%UNITYEXE%" set "UNITYEXE=%ProgramFiles%\Unity\Hub\Editor\2022.3.22f1\Editor\Unity.exe"
if not exist "%UNITYEXE%" set "UNITYEXE=%ProgramFiles%\Unity\Hub\Editor\2022.3.22f1c1\Editor\Unity.exe"
if defined NATSUNAGI_EDITOR if exist "%NATSUNAGI_EDITOR%" set "UNITYEXE=%NATSUNAGI_EDITOR%"
if not exist "%UNITYEXE%" (
  echo Install Unity 2022.3.22f1 or set NATSUNAGI_EDITOR to the full path to Unity.exe.
  set "RESULT=3"
  goto done
)
set "STAGE=NagiOpen.Run"
if /i "%~1"=="Walk" set "STAGE=NagiWalk.Run"
if /i "%~1"=="Check" set "STAGE=NagiWalk.Run -batchmode -force-d3d11 -logFile %LETTER%\QA\LaunchCheck.log"
echo Opening Natsunagi. Leave this console open until you exit Unity.
start "" /wait "%UNITYEXE%" -projectPath "%LETTER%\Natsunagi" -buildTarget Win64 -executeMethod %STAGE%
set "RESULT=%ERRORLEVEL%"
:done
"%SystemRoot%\System32\subst.exe" %LETTER% /D >nul
exit /b %RESULT%
