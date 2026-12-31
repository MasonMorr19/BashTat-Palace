# Starts Claude Code as your Telegram bot. Keep the window open: it is the bot.
#   -Model opus   uses a stronger model, and more of your Claude usage
param(
    [string]$Model = 'sonnet',
    [string]$Claude = (Join-Path $HOME '.local\bin\claude.exe')
)
$env:TELEGRAM_STATE_DIR = Join-Path $HOME '.claude\channels\my-telegram-bot'
if (-not (Test-Path (Join-Path $env:TELEGRAM_STATE_DIR '.env'))) {
    Write-Host 'No bot token saved yet. Run tools\telegram_bot\save_token.ps1 first.' -ForegroundColor Yellow
    exit 1
}
if (-not (Test-Path $Claude)) {
    Write-Host "Claude Code was not found at $Claude. Install it first." -ForegroundColor Yellow
    exit 1
}
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..\..'))
& $Claude --model $Model --channels plugin:telegram@claude-plugins-official `
    --append-system-prompt-file (Join-Path $PSScriptRoot 'bot_instructions.md')
