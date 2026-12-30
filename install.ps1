# Windows: installs the graphical apps and Ubuntu in WSL, then runs the Linux install inside it.
#   irm https://raw.githubusercontent.com/Lucas-Marcheguet/dotfiles/main/install.ps1 | iex
# Work machine: run  $env:DOTFILES_WORK = 1  first.
$ErrorActionPreference = 'Stop'
$raw = 'https://raw.githubusercontent.com/Lucas-Marcheguet/dotfiles/main'
$distro = 'Ubuntu-26.04'
$self = "irm $raw/install.ps1 | iex"
if ($env:DOTFILES_WORK) { $self = "`$env:DOTFILES_WORK = 1; $self" }

function Assert-Success($what) {
    if ($LASTEXITCODE -ne 0) { throw "$what failed (code $LASTEXITCODE)" }
}

$identity = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
if (-not $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Start-Process powershell -Verb RunAs -ArgumentList '-NoExit', '-ExecutionPolicy', 'Bypass', '-Command', $self
    return
}

# 1. Graphical apps
$apps = Join-Path $env:TEMP 'dotfiles-apps.json'
Invoke-WebRequest "$raw/windows/apps.json" -OutFile $apps -UseBasicParsing
winget import -i $apps --accept-package-agreements --accept-source-agreements --no-upgrade
if ($LASTEXITCODE -ne 0) { Write-Warning 'winget reported a problem: see the lines above.' }

# 2. Windows Terminal: Ubuntu by default, and Ctrl+Alt+T
$state = Join-Path $env:LOCALAPPDATA 'Packages\Microsoft.WindowsTerminal_8wekyb3d8bbwe\LocalState'
New-Item -ItemType Directory -Force $state | Out-Null
$settings = Join-Path $state 'settings.json'
$download = Join-Path $env:TEMP 'dotfiles-terminal.json'
Invoke-WebRequest "$raw/windows/terminal.json" -OutFile $download -UseBasicParsing
# Each time the file differs, keep a copy of the one that is replaced.
if (-not (Test-Path $settings)) {
    Copy-Item $download $settings
} elseif ((Get-FileHash $settings).Hash -ne (Get-FileHash $download).Hash) {
    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    Copy-Item $settings (Join-Path $state "settings.before-dotfiles-$stamp.json")
    Copy-Item $download $settings -Force
}

$link = Join-Path ([Environment]::GetFolderPath('Programs')) 'Terminal (dotfiles).lnk'
$shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut($link)
$shortcut.TargetPath = Join-Path $env:LOCALAPPDATA 'Microsoft\WindowsApps\wt.exe'
$shortcut.Hotkey = 'CTRL+ALT+T'
$shortcut.Save()

# 3. VS Code: settings and extensions
$code = Join-Path $env:LOCALAPPDATA 'Programs\Microsoft VS Code\bin\code.cmd'
if (Test-Path $code) {
    $user = Join-Path $env:APPDATA 'Code\User'
    New-Item -ItemType Directory -Force $user | Out-Null
    $file = Join-Path $user 'settings.json'
    if (-not (Test-Path $file)) {
        Invoke-WebRequest "$raw/home/vscode/settings.json" -OutFile $file -UseBasicParsing
    }
    $list = (Invoke-WebRequest "$raw/home/vscode/extensions.txt" -UseBasicParsing).Content -split "`r?`n" | Where-Object { $_ }
    foreach ($extension in @('ms-vscode-remote.remote-wsl') + $list) { & $code --install-extension $extension }
}

# 4. Ubuntu in WSL. The first time, Windows must restart: the install resumes at the next login.
$env:WSL_UTF8 = 1
cmd /c 'wsl --status >nul 2>&1'
if ($LASTEXITCODE -ne 0) {
    wsl --install --no-distribution
    Assert-Success 'WSL install'
    $resume = "powershell -NoExit -ExecutionPolicy Bypass -Command `"$self`""
    Set-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\RunOnce' 'dotfiles' $resume
    Read-Host 'Windows must restart, then the install resumes by itself. Press Enter to restart'
    Restart-Computer
    return
}
if ((wsl --list --quiet) -notcontains $distro) {
    wsl --install -d $distro --no-launch
    Assert-Success "$distro install"
}

# A new Ubuntu still logs in as root. One that has a user is left as it is.
$user = "$(wsl -d $distro -e id -un)".Trim()
Assert-Success "$distro user"
if ($user -eq 'root') {
    # The Linux user has the Windows name and no password: Windows already gives root access to WSL.
    $user = ($env:USERNAME.ToLower() -replace '[^a-z0-9]', '')
    if ($user -notmatch '^[a-z]') { $user = "u$user" }
    $setup = @"
set -e
id $user >/dev/null 2>&1 || useradd -m -s /bin/bash -G sudo $user
echo '$user ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dotfiles
chmod 440 /etc/sudoers.d/dotfiles
[ ! -f /etc/wsl.conf ] || [ -e /etc/wsl.conf.before-dotfiles ] || cp -p /etc/wsl.conf /etc/wsl.conf.before-dotfiles
printf '[boot]\nsystemd=true\n[user]\ndefault=$user\n' > /etc/wsl.conf
"@ -replace "`r", ''
    $setup | wsl -d $distro -u root -e bash -c "tr -d '\r' | bash"
    Assert-Success 'Ubuntu user'
    wsl --terminate $distro
}

# The same command as the Linux one in the README, without the desktop apps.
# -E goes before `bootstrap`, --save-env after it.
$profiles = if ($env:DOTFILES_WORK) { '-E work' } else { '' }
$save = if ($env:DOTFILES_WORK) { '--save-env' } else { '' }
$repo = 'https://github.com/Lucas-Marcheguet/dotfiles.git'
$linux = 'command -v curl git >/dev/null || (sudo apt-get update -qq && sudo apt-get install -y -qq curl git ca-certificates); ' +
    "curl -fsSL https://mise.run | sh && ~/.local/bin/mise $profiles bootstrap $save --from $repo " +
    '--from-dir ~/.dotfiles --config-dir .config/mise --force-dotfiles --update'
wsl -d $distro -u $user --cd '~' -e bash -c $linux
Assert-Success 'install'
Write-Host 'Done. Press Ctrl+Alt+T.'
