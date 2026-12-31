# Asks for the Telegram bot token (hidden), checks it with Telegram, then saves it.
# The bot has its own folder, so other Claude windows do not pick up the token and take its messages.
$dir = Join-Path $HOME '.claude\channels\my-telegram-bot'
while ($true) {
    $secure = Read-Host 'Paste the bot token here, then press Enter (it stays hidden)' -AsSecureString
    $token = [Net.NetworkCredential]::new('', $secure).Password.Trim()
    if ($token -notmatch '^\d+:[A-Za-z0-9_-]{30,}$') {
        Write-Host 'That does not look like a bot token. It should be numbers, a colon, then a long code. Try again.' -ForegroundColor Yellow
        continue
    }
    try {
        $me = Invoke-RestMethod -TimeoutSec 20 "https://api.telegram.org/bot$token/getMe"
    } catch {
        Write-Host 'Telegram did not accept that token, or could not be reached. Try again.' -ForegroundColor Yellow
        continue
    }
    New-Item -ItemType Directory -Force $dir | Out-Null
    [IO.File]::WriteAllText((Join-Path $dir '.env'), "TELEGRAM_BOT_TOKEN=$token`n")
    Write-Host "SAVED. Connected to @$($me.result.username). You can close this window." -ForegroundColor Green
    break
}
