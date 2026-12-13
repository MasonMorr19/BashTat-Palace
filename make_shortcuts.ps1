# Puts BashTat shortcuts on the Desktop: the app, the one-file browser app, and live captions.
# Run once: right-click > Run with PowerShell. Safe to run again (it replaces the same three shortcuts).
$here = $PSScriptRoot
$desk = [Environment]::GetFolderPath('Desktop')
$shell = New-Object -ComObject WScript.Shell
$items = @(
    @{ Name = 'BashTat app';      Target = Join-Path $here 'run_app.bat' },
    @{ Name = 'BashTat browser';  Target = Join-Path $here 'open_browser_app.bat' },
    @{ Name = 'BashTat captions'; Target = Join-Path $here 'run_captions.bat' }
)
foreach ($i in $items) {
    $lnk = $shell.CreateShortcut((Join-Path $desk ($i.Name + '.lnk')))
    $lnk.TargetPath = $i.Target
    $lnk.WorkingDirectory = $here
    $lnk.Save()
    Write-Host "Made $($i.Name) on the Desktop"
}
