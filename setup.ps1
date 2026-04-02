# Windows Smart Wi-Fi Auto Switcher Setup Script

$ErrorActionPreference = "Stop"

Write-Host "Setting up Windows Smart Wi-Fi Auto Switcher..." -ForegroundColor Cyan

# 1. Install Dependencies
Write-Host "Installing Python dependencies (pywifi, comtypes, requests, pystray, Pillow, pyinstaller)..."
try {
    pip install pywifi comtypes requests pystray Pillow pyinstaller
}
catch {
    Write-Warning "Failed to install dependencies with pip. Ensure python/pip is in the PATH."
    exit 1
}

# 2. Paths
$WorkDir = "$PSScriptRoot\src"
$PythonPath = (Get-Command python.exe).Source
$ScriptPath = "$WorkDir\main.py"
$TaskName = "WindowsWifiAutoSwitcher"

if (-not (Test-Path $ScriptPath)) {
    Write-Error "Could not find main.py at $ScriptPath"
    exit 1
}

# 3. Create Scheduled Task
Write-Host "Creating Scheduled Task: $TaskName"

# Action: Run python main.py
$Action = New-ScheduledTaskAction -Execute $PythonPath -Argument """$ScriptPath""" -WorkingDirectory $WorkDir

# Trigger: At Logon
$Trigger = New-ScheduledTaskTrigger -AtLogon

# Principal: Run with highest privileges (Need Admin)
$Principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest
# OR run as user but with highest privileges?
# Using SYSTEM is robust for background services but might have issues interacting with user session specific wifi sometimes? 
# Usually Wi-Fi is system-wide. SYSTEM is fine. 
# However, if we want it to run 'upon user login' specifically for the user, we should use the current user.
$CurrentUser = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$Principal = New-ScheduledTaskPrincipal -UserId $CurrentUser -LogonType Interactive -RunLevel Highest

# Settings
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit 0 -MultipleInstances IgnoreNew

# Register Task
# Note: Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
try {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Register-ScheduledTask -Action $Action -Trigger $Trigger -Principal $Principal -Settings $Settings -TaskName $TaskName -Description "Runs the Wi-Fi Auto Switcher background service."
    Write-Host "Task '$TaskName' created successfully!" -ForegroundColor Green
    Write-Host "You can verify it in Task Scheduler."
}
catch {
    Write-Error "Failed to register task. Please run this script as Administrator."
}

Write-Host "Setup Complete."
Write-Host "To start it immediately, run: Start-ScheduledTask -TaskName '$TaskName'"
