# BashTat: start the Streamlit app (both palaces) and open it in the browser.
# Right-click > Run with PowerShell, or: powershell -ExecutionPolicy Bypass -File run_app.ps1
# Press Ctrl+C in the window to stop.
Set-Location -LiteralPath $PSScriptRoot
$py = if (Get-Command python -ErrorAction SilentlyContinue) { 'python' } else { 'py' }
& $py -c "import streamlit" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installing what the app needs, once..."
    & $py -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { Read-Host "Could not install. Is Python installed from python.org? Press Enter"; exit 1 }
}
Write-Host "Starting BashTat at http://localhost:8501 ..."
& $py -m streamlit run streamlit_app.py --server.port 8501 --browser.gatherUsageStats false
