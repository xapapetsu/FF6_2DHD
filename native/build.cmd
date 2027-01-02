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
rem all shaders at the same time, then wait until each has left its .ok file
del /q bin\*.ok bin\*.log 2>nul
for %%s in (bright blurx blury final) do start "" /b cmd /c "fxc /nologo /O3 /T ps_4_0 /E %%s /Vn g_%%s /Fh bin\%%s.h fx.hlsl >bin\g_%%s.log 2>&1 && echo 1 >bin\g_%%s.ok || echo 1 >bin\g_%%s.bad"
start "" /b cmd /c "fxc /nologo /O3 /T vs_4_0 /E vs /Vn g_vs /Fh bin\vs.h fx.hlsl >bin\g_vs.log 2>&1 && echo 1 >bin\g_vs.ok || echo 1 >bin\g_vs.bad"
for %%s in (vsWorld vsShadow vsFull vsDepth vsIce vsRing) do start "" /b cmd /c "fxc /nologo /O3 /T vs_5_0 /E %%s /Vn w_%%s /Fh bin\w_%%s.h world.hlsl >bin\w_%%s.log 2>&1 && echo 1 >bin\w_%%s.ok || echo 1 >bin\w_%%s.bad"
for %%s in (psWorld psNothing psJoin psHot psDown psBlurX psBlurY psLast psHalf psIceSkin psIceDeep psFrozen psRing psRingDepth) do start "" /b cmd /c "fxc /nologo /O3 /T ps_5_0 /E %%s /Vn w_%%s /Fh bin\w_%%s.h world.hlsl >bin\w_%%s.log 2>&1 && echo 1 >bin\w_%%s.ok || echo 1 >bin\w_%%s.bad"
rem the desert: the same file with DRY
for %%s in (vsWorld vsShadow vsDepth) do start "" /b cmd /c "fxc /nologo /O3 /D DRY=1 /T vs_5_0 /E %%s /Vn d_%%s /Fh bin\d_%%s.h world.hlsl >bin\d_%%s.log 2>&1 && echo 1 >bin\d_%%s.ok || echo 1 >bin\d_%%s.bad"
for %%s in (psWorld psJoin psLast) do start "" /b cmd /c "fxc /nologo /O3 /D DRY=1 /T ps_5_0 /E %%s /Vn d_%%s /Fh bin\d_%%s.h world.hlsl >bin\d_%%s.log 2>&1 && echo 1 >bin\d_%%s.ok || echo 1 >bin\d_%%s.bad"
rem the dunes as a battlefield: DRY=2
for %%s in (psWorld psJoin psLast) do start "" /b cmd /c "fxc /nologo /O3 /D DRY=2 /T ps_5_0 /E %%s /Vn b_%%s /Fh bin\b_%%s.h world.hlsl >bin\b_%%s.log 2>&1 && echo 1 >bin\b_%%s.ok || echo 1 >bin\b_%%s.bad"
rem the open desert that one rides through: DRY=3
start "" /b cmd /c "fxc /nologo /O3 /D DRY=3 /T vs_5_0 /E vsWorld /Vn r_vsWorld /Fh bin\r_vsWorld.h world.hlsl >bin\r_vsWorld.log 2>&1 && echo 1 >bin\r_vsWorld.ok || echo 1 >bin\r_vsWorld.bad"
for %%s in (psWorld psJoin psLast) do start "" /b cmd /c "fxc /nologo /O3 /D DRY=3 /T ps_5_0 /E %%s /Vn r_%%s /Fh bin\r_%%s.h world.hlsl >bin\r_%%s.log 2>&1 && echo 1 >bin\r_%%s.ok || echo 1 >bin\r_%%s.bad"
rem a harbour town by day, and the wide world: HARBOUR
for %%s in (psWorld psThin psFront psJoin psLast psIceSkin psFrozen) do start "" /b cmd /c "fxc /nologo /O3 /D HARBOUR=1 /T ps_5_0 /E %%s /Vn p_%%s /Fh bin\p_%%s.h world.hlsl >bin\p_%%s.log 2>&1 && echo 1 >bin\p_%%s.ok || echo 1 >bin\p_%%s.bad"
set /a TRIES=0
:wait
if exist bin\*.bad (for %%f in (bin\*.bad) do echo error in shader %%~nf
for %%f in (bin\*.log) do findstr /c:"error" "%%f"
del /q bin\*.bad & exit /b 1)
set /a N=0
for %%f in (bin\*.ok) do set /a N+=1
if %N% lss 45 (set /a TRIES+=1 & if %TRIES% geq 420 (echo the shaders take too long& exit /b 1) else (ping -n 2 127.0.0.1 >nul & goto wait))
cl /nologo /O2 /MT /W3 /EHsc /D_CRT_SECURE_NO_WARNINGS /Ibin /LD ff6fx.cpp /Fobin\ff6fx.obj /Febin\ff6fx.dll d3d11.lib || exit /b 1
cl /nologo /O2 /MT /W3 /EHsc /D_CRT_SECURE_NO_WARNINGS try.cpp /Fobin\try.obj /Febin\try.exe d3d11.lib d3dcompiler.lib || exit /b 1
cl /nologo /O2 /MT /W3 /EHsc /D_CRT_SECURE_NO_WARNINGS try_world.cpp /Fobin\try_world.obj /Febin\try_world.exe d3d11.lib d3dcompiler.lib || exit /b 1
echo built
