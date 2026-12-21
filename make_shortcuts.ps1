# Puts BashTat shortcuts on the Desktop: the app, the one-file browser app, and live captions, and recording the missing audio.
# Run once: right-click > Run with PowerShell. Safe to run again (it replaces the same shortcuts).
$here = $PSScriptRoot
$desk = [Environment]::GetFolderPath('Desktop')
$shell = New-Object -ComObject WScript.Shell
$items = @(
    @{ Name = 'BashTat';          Target = Join-Path $here 'BashTat.bat' },
    @{ Name = 'BashTat Streamlit (old app)'; Target = Join-Path $here 'run_app.bat' },
    @{ Name = 'BashTat browser';  Target = Join-Path $here 'open_browser_app.bat' },
    @{ Name = 'BashTat captions'; Target = Join-Path $here 'run_captions.bat' },
    @{ Name = 'BashTat Turkish captions'; Target = Join-Path $here 'turkish_captions.bat' },
    @{ Name = 'BashTat record audio'; Target = Join-Path $here 'record_audio.bat' },
    @{ Name = 'BashTat stop recording'; Target = Join-Path $here 'stop_recording.bat' },
    @{ Name = 'BashTat push recordings'; Target = Join-Path $here 'push_recordings.bat' },
    @{ Name = 'BashTat fix letters'; Target = Join-Path $here 'fix_letters.bat' },
    @{ Name = 'BashTat find media'; Target = Join-Path $here 'find_media.bat' },
    @{ Name = 'BashTat paint'; Target = Join-Path $here 'paint.bat' },
    @{ Name = 'BashTat paint all pictures'; Target = Join-Path $here 'paint_all.bat' },
    @{ Name = 'BashTat stop painting'; Target = Join-Path $here 'stop_painting.bat' },
    @{ Name = 'Gul build (Turkish)'; Target = Join-Path $here 'build_turkish.bat' }
)
foreach ($i in $items) {
    $lnk = $shell.CreateShortcut((Join-Path $desk ($i.Name + '.lnk')))
    $lnk.TargetPath = $i.Target
    $lnk.WorkingDirectory = $here
    $lnk.Save()
    Write-Host "Made $($i.Name) on the Desktop"
}
