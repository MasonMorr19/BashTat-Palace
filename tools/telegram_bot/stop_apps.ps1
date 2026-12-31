# Shows which bots and Docker apps are running, and stops the ones you choose.
#   (nothing)          shows what is running, then asks
#   -Stop claude       the Claude Telegram bot
#   -Stop hermes       Hermes, both in Docker and installed on this PC
#   -Stop docker       Docker Desktop, with everything inside it (Hermes is stopped first)
#   -Stop all          all of the above
#   -WhatIf            says what it would stop, and stops nothing
[CmdletBinding(SupportsShouldProcess)]
param([ValidateSet('ask', 'claude', 'hermes', 'docker', 'all')][string]$Stop = 'ask')

# Loaded here so that -WhatIf does not list the module's own aliases.
$dryRun = $WhatIfPreference; $WhatIfPreference = $false
Import-Module CimCmdlets
$WhatIfPreference = $dryRun

function Get-ClaudeBot {
    Get-CimInstance Win32_Process -Filter "Name='claude.exe'" |
        Where-Object { $_.CommandLine -match '--channels\s+\S*telegram' }
}
function Test-Docker { [bool](Get-Process 'com.docker.backend' -ErrorAction SilentlyContinue) }
function Get-Containers {
    if (Test-Docker) { docker ps --format '{{.Names}}|{{.Image}}' | Where-Object { $_ } }
}
function Get-HermesContainer {
    $ids = if (Test-Docker) { docker ps -q }
    if ($ids) {
        docker inspect --format '{{.Name}}|{{.Config.Image}}' $ids |
            Where-Object { $_ -match '\|.*hermes-agent' } | ForEach-Object { $_.Split('|')[0].TrimStart('/') }
    }
}
function Get-HermesLocal {
    Get-CimInstance Win32_Process |
        Where-Object { $_.Name -match '^(hermes|python|pythonw)\.exe$' -and $_.CommandLine -match 'hermes' -and $_.CommandLine -match 'gateway' }
}

function Stop-Tree([int]$Id) { taskkill /PID $Id /T /F | Out-Null }

function Show-Status {
    $bot = @(Get-ClaudeBot); $box = @(Get-HermesContainer); $local = @(Get-HermesLocal)
    $docker = if (Test-Docker) { "running, $(@(Get-Containers).Count) containers" } else { 'stopped' }
    Write-Host ''
    Write-Host "Claude Telegram bot : $(if ($bot) { "running ($($bot.Count))" } else { 'stopped' })"
    Write-Host "Hermes in Docker    : $(if ($box) { "running ($($box -join ', '))" } else { 'stopped' })"
    Write-Host "Hermes on this PC   : $(if ($local) { 'running' } else { 'stopped' })"
    Write-Host "Docker Desktop      : $docker"
    Write-Host ''
}

function Stop-Claude {
    foreach ($p in @(Get-ClaudeBot)) {
        if ($PSCmdlet.ShouldProcess("Claude Telegram bot (process $($p.ProcessId))", 'Stop')) { Stop-Tree $p.ProcessId }
    }
}
function Stop-Hermes {
    foreach ($name in @(Get-HermesContainer)) {
        if ($PSCmdlet.ShouldProcess("Hermes container $name", 'Stop')) { docker stop $name | Out-Null }
    }
    if (@(Get-HermesLocal) -and $PSCmdlet.ShouldProcess('Hermes on this PC', 'Stop')) { hermes gateway stop }
}
function Stop-DockerApp {
    if ((Test-Docker) -and $PSCmdlet.ShouldProcess('Docker Desktop and everything running in it', 'Stop')) {
        docker desktop stop --timeout 90
    }
}

Show-Status
if ($Stop -eq 'ask') {
    Write-Host '1  Claude Telegram bot'
    Write-Host '2  Hermes'
    Write-Host '3  Docker Desktop (also stops Hermes)'
    Write-Host '4  All of them'
    Write-Host 'Anything a bot is doing right now is cut off.'
    $choice = switch (Read-Host 'Type a number to stop it, or press Enter to leave everything running') {
        '1' { 'claude' } '2' { 'hermes' } '3' { 'docker' } '4' { 'all' } default { '' }
    }
    if (-not $choice) { return }
    $Stop = $choice
}
if ($Stop -in 'claude', 'all') { Stop-Claude }
# Hermes goes before Docker: a container that was not stopped by itself starts again with Docker.
if ($Stop -in 'hermes', 'docker', 'all') { Stop-Hermes }
if ($Stop -in 'docker', 'all') { Stop-DockerApp }
if (-not $WhatIfPreference) { Start-Sleep 2; Show-Status }
