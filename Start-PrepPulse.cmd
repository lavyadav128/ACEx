@echo off
setlocal
pushd "%~dp0"
where dotnet >nul 2>nul
if errorlevel 1 (
  echo PrepPulse Setup requires the .NET 8 SDK.
  echo Install the .NET 8 SDK, then run this command again.
  pause
  popd
  exit /b 1
)
dotnet run --project "installer\PrepPulse.Setup.csproj" --configuration Release
set "setup_exit=%errorlevel%"
popd
if not "%setup_exit%"=="0" pause
exit /b %setup_exit%
