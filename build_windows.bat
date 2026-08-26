@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title PDF Page Remover Builder

echo [1/3] Checking Python...
where py.exe >nul 2>nul
if errorlevel 1 goto python_not_found
set "PYTHON_CMD=py.exe"
goto python_ready

:python_not_found
set "PYTHON_VERSION=3.12.10"
set "PYTHON_DIR=%LOCALAPPDATA%\Programs\Python\Python312"
set "PYTHON_CMD=%PYTHON_DIR%\python.exe"
set "INSTALLER=%TEMP%\python-3.12.10-installer.exe"
set "PYTHON_ARCH=amd64"
if /I "%PROCESSOR_ARCHITECTURE%"=="ARM64" set "PYTHON_ARCH=arm64"
set "PYTHON_URL=https://www.python.org/ftp/python/3.12.10/python-3.12.10-%PYTHON_ARCH%.exe"

if exist "%PYTHON_CMD%" goto python_ready

echo Python was not found. Downloading from python.org...
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -Command "$ProgressPreference='SilentlyContinue'; Invoke-WebRequest -UseBasicParsing -Uri $env:PYTHON_URL -OutFile $env:INSTALLER"
if errorlevel 1 goto download_error

echo Verifying the official digital signature...
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -Command "$s=Get-AuthenticodeSignature -FilePath $env:INSTALLER; if($s.Status -ne 'Valid' -or $s.SignerCertificate.Subject -notlike '*Python Software Foundation*'){exit 1}"
if errorlevel 1 goto signature_error

echo Installing Python %PYTHON_VERSION% for the current user...
"%INSTALLER%" /quiet InstallAllUsers=0 Include_launcher=0 Include_pip=1 Include_test=0 PrependPath=0 TargetDir="%PYTHON_DIR%"
if errorlevel 1 goto install_error
if not exist "%PYTHON_CMD%" goto install_error
del "%INSTALLER%" >nul 2>nul

:python_ready
"%PYTHON_CMD%" --version
if errorlevel 1 goto build_error

echo [2/3] Installing build tools...
"%PYTHON_CMD%" -m pip install --disable-pip-version-check --quiet -r requirements-build.txt
if errorlevel 1 goto build_error

echo [3/3] Creating the Windows application...
"%PYTHON_CMD%" -m PyInstaller --noconfirm --clean --onefile --windowed --name "PDF_Page_Remover" app.py
if errorlevel 1 goto build_error

echo.
echo Build completed successfully.
echo Open dist and run PDF_Page_Remover.exe.
start "" "%~dp0dist"
pause
exit /b 0

:download_error
echo.
echo ERROR: Could not download Python. Check the Internet connection.
pause
exit /b 1

:signature_error
echo.
echo ERROR: The official Python signature could not be verified.
del "%INSTALLER%" >nul 2>nul
pause
exit /b 1

:install_error
echo.
echo ERROR: Python installation failed. Check Windows security settings.
pause
exit /b 1

:build_error
echo.
echo ERROR: The application could not be built.
pause
exit /b 1
