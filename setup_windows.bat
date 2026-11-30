@echo off
cd /d "%~dp0"
py -3.11 -m venv .venv
if errorlevel 1 goto fail
.venv\Scripts\python -m pip install --upgrade pip
if errorlevel 1 goto fail
.venv\Scripts\python -m pip install -r requirements-voice.txt
if errorlevel 1 goto fail
rem webrtcvad-wheels supplies the webrtcvad import without a C++ build.
.venv\Scripts\python -m pip install --no-deps resemblyzer==0.1.4
if errorlevel 1 goto fail
if not exist .env copy .env.example .env
.venv\Scripts\python -m jarvis setup
if errorlevel 1 goto fail
echo Tayyor. README.md ichidagi keyingi qadamlarni bajaring.
pause
exit /b 0
:fail
echo Ornatish tugamadi. Python 3.11 x64 va internetni tekshiring.
pause
exit /b 1
