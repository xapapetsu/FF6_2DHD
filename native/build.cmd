@echo off
rem Builds the graphics add-on and its stand-alone test. ..\local\env.cmd may hold settings for this PC.
if exist "%~dp0..\local\env.cmd" call "%~dp0..\local\env.cmd"
set VSCMD_SKIP_SENDTELEMETRY=1
cd /d "%~dp0" & if not exist bin mkdir bin
rem finds the newest Visual Studio with the C++ tools
set VS=
for /f "usebackq delims=" %%v in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set VS=%%v
if not defined VS echo Visual Studio with the C++ tools was not found& exit /b 1
call "%VS%\VC\Auxiliary\Build\vcvars64.bat" >nul
for %%s in (bright blurx blury final) do fxc /nologo /O3 /T ps_4_0 /E %%s /Vn g_%%s /Fh bin\%%s.h fx.hlsl >nul || exit /b 1
fxc /nologo /O3 /T vs_4_0 /E vs /Vn g_vs /Fh bin\vs.h fx.hlsl >nul || exit /b 1
for %%s in (vsWorld vsShadow vsFull vsDepth) do fxc /nologo /O3 /T vs_5_0 /E %%s /Vn w_%%s /Fh bin\w_%%s.h world.hlsl >nul || exit /b 1
for %%s in (psWorld psNothing psJoin psHot psDown psBlurX psBlurY psLast psHalf) do fxc /nologo /O3 /T ps_5_0 /E %%s /Vn w_%%s /Fh bin\w_%%s.h world.hlsl >nul || exit /b 1
cl /nologo /O2 /MT /W3 /EHsc /D_CRT_SECURE_NO_WARNINGS /Ibin /LD ff6fx.cpp /Fobin\ff6fx.obj /Febin\ff6fx.dll d3d11.lib || exit /b 1
cl /nologo /O2 /MT /W3 /EHsc /D_CRT_SECURE_NO_WARNINGS try.cpp /Fobin\try.obj /Febin\try.exe d3d11.lib d3dcompiler.lib || exit /b 1
cl /nologo /O2 /MT /W3 /EHsc /D_CRT_SECURE_NO_WARNINGS try_world.cpp /Fobin\try_world.obj /Febin\try_world.exe d3d11.lib d3dcompiler.lib || exit /b 1
echo built
