# Build Script for Windows Smart Wi-Fi Auto Switcher

$ErrorActionPreference = "Stop"

$WorkDir = "$PSScriptRoot"
$SrcDir = "$WorkDir\src"
$DistDir = "$WorkDir\dist"
$BuildDir = "$WorkDir\build"
$AppName = "WiFiSwitcher"
$MainScript = "$SrcDir\tray_icon.py"

Write-Host "Building $AppName from $MainScript..." -ForegroundColor Cyan

# Ensure PyInstaller is installed
if (-not (Get-Command pyinstaller -ErrorAction SilentlyContinue)) {
    Write-Host "Installing PyInstaller..."
    pip install pyinstaller
}

# Clean previous builds
if (Test-Path $DistDir) { Remove-Item -Recurse -Force $DistDir }
if (Test-Path $BuildDir) { Remove-Item -Recurse -Force $BuildDir }
if (Test-Path "$WorkDir\$AppName.spec") { Remove-Item -Force "$WorkDir\$AppName.spec" }

# Build Command
# --noconsole: Hide the console window (GUI mode)
# --onefile: Bundle everything into one EXE
# --name: Name of the EXE
# --hidden-import: Ensure dependencies are included
# --uac-admin: Request Admin privileges (Required for netsh/pywifi)

Write-Host "Running PyInstaller..."
pyinstaller --noconsole --onefile --name "$AppName" --clean `
    --hidden-import "pywifi" `
    --hidden-import "comtypes" `
    --hidden-import "pystray" `
    --hidden-import "PIL" `
    --hidden-import "requests" `
    --uac-admin `
    "$MainScript"

if (Test-Path "$DistDir\$AppName.exe") {
    Write-Host "Build Successful!" -ForegroundColor Green
    Write-Host "Executable is located at: $DistDir\$AppName.exe"
}
else {
    Write-Error "Build Failed!"
}
