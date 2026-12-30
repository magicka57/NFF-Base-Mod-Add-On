@echo off
setlocal
cd /d "%~dp0"
if not exist config.bat goto noConfig
call config.bat
set "PC=%SKYRIM%\Papyrus Compiler\PapyrusCompiler.exe"
if not exist "%PC%" goto noCK
if not exist "%VANILLASRC%\TESV_Papyrus_Flags.flg" goto noVanilla
findstr /i /m "CreateStringArray" "%SKSESRC%\Utility.psc" >nul 2>&1
if errorlevel 1 goto noSKSE
if not exist "%NFFSRC%\nwsFollowerMCMScript.psc" goto noNFF
if not exist "build\mod\Source\Scripts\nwsFollowerHomeScript.psc" goto noBuild

set "IMP=%CD%\build\mod\Source\Scripts;%CD%\compile-only-stubs;%NFFSRC%;%SKSESRC%;%VANILLASRC%"
set "OUT=%CD%\build\mod\Scripts"
if not exist "%OUT%" mkdir "%OUT%"
del /q "%OUT%\*.pex" >nul 2>&1
for %%S in (nwsFollowerHomeScript nwsFollowerUILIBScript nwsFollowerStorageScript) do "%PC%" "%%S.psc" -f="TESV_Papyrus_Flags.flg" -i="%IMP%" -o="%OUT%"
for %%S in (nwsFollowerHomeScript nwsFollowerUILIBScript nwsFollowerStorageScript) do if not exist "%OUT%\%%S.pex" goto failed
echo.
echo SUCCESS. The finished mod is in build\mod.
goto end

:noConfig
echo Copy config.example.bat to config.bat and set your paths first.
goto end
:noCK
echo PapyrusCompiler.exe not found. Check SKYRIM in config.bat.
goto end
:noVanilla
echo Skyrim's script sources not found. Check VANILLASRC in config.bat.
goto end
:noSKSE
echo SKSE's script sources not found. Check SKSESRC in config.bat.
goto end
:noNFF
echo NFF's script sources not found. Check NFFSRC in config.bat.
goto end
:noBuild
echo Run build.py first.
goto end
:failed
echo COMPILE FAILED. See the errors above.
:end
pause
exit /b
