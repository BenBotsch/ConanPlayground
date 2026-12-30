@echo off
setlocal

python -m pip install --upgrade conan >nul
if errorlevel 1 exit /b 1

conan --version
conan profile detect --force --name default
if errorlevel 1 exit /b 1

echo == Default profile ==
conan profile show -pr default
exit /b %errorlevel%
