@echo off
setlocal
where py >nul 2>nul
if errorlevel 1 goto use_python
py -3 "%~dp0build_nodeos_with_sbom.py" %*
exit /b %errorlevel%
:use_python
python "%~dp0build_nodeos_with_sbom.py" %*
exit /b %errorlevel%
