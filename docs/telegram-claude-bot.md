# Talk to Claude Code from Telegram (Windows)

This guide connects your own Telegram bot to Claude Code on a Windows PC, using the official
Telegram plugin. The last part shows how to share a change like this one with a commit, a push
and a pull request.

It is an optional helper for working on the project. The palace apps do not need it and still
work offline.

**You need:** Windows 10 or 11, a Claude account that includes Claude Code, Telegram,
and about 15 minutes.

**Good to know first**

- The bot answers only while the PC is awake, online, and the Claude window is open.
- The bot reaches Claude Code on your PC. Let only your own Telegram account use it.
- The bot token works like a password. Never put it in a chat, a screenshot or this repository.

## 1. Make the bot

1. In Telegram, open [@BotFather](https://t.me/BotFather) and send `/newbot`.
2. Choose a name, then a username that ends in `bot`.
3. BotFather sends you a token: numbers, a colon, then a long code. Keep that chat open.

For a bot you already have, send `/mybots`, pick the bot and choose **API Token**.

## 2. Install Bun and Claude Code

The plugin runs on [Bun](https://bun.sh). In PowerShell, see whether you have it:

```powershell
bun --version
```

If that gives an error, install it from [bun.sh](https://bun.sh), then open a new PowerShell window.

Install Claude Code with Anthropic's installer:

```powershell
irm https://claude.ai/install.ps1 | iex
```

Start it once, sign in when asked, then type `/exit`:

```powershell
& "$HOME\.local\bin\claude.exe"
```

## 3. Save the token before you add the plugin

Do this step first. If the plugin starts without a token it stops, and Claude Code can take up to
15 minutes to try again.

From the root of this repository, run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools\save_telegram_token.ps1
```

Paste the token and press **Enter**. It stays hidden. The script asks Telegram whether the token
is real, saves it only if it is, and prints **SAVED** with your bot's name.

The token is saved outside the repository, in `.claude\channels\telegram\.env` in your user folder.

## 4. Add the plugin and start

```powershell
& "$HOME\.local\bin\claude.exe" plugin install telegram@claude-plugins-official
```

```powershell
& "$HOME\.local\bin\claude.exe" --channels plugin:telegram@claude-plugins-official
```

Keep this window open: it is the bot. Near the top it should mention **Channels**.

## 5. Pair your account and lock the bot

1. Send your bot any message in Telegram. It replies with a pairing code.
2. In the Claude window, type this with your own code:

   ```text
   /telegram:access pair <code>
   ```

3. Lock the bot so that strangers cannot ask for a code:

   ```text
   /telegram:access policy allowlist
   ```

4. Send the bot another message. Claude should answer.

Only approve a code that you asked for yourself.

## If the bot does not answer

| What you see | What to do |
| --- | --- |
| No reply at all | Check that the Claude window is open and was started with `--channels` |
| The log says `TELEGRAM_BOT_TOKEN required` | Do step 3, then close Claude and start it again |
| It still fails just after you saved the token | Leave the Claude window open. It tries again by itself within about 15 minutes |
| The log says `409 Conflict` | Another program is using the same bot. Use one program per token |
| The token was shown to someone | In BotFather, choose **Revoke current token**, then do step 3 again |

The bot for [Hermes](https://github.com/NousResearch/hermes-agent) is a different program.
If you run both, give each one its own bot and token.

## Spoken answers with ElevenLabs

The plugin can receive voice messages and send audio files of up to 50 MB. Speech itself needs an
ElevenLabs account, and every spoken answer uses credits. This part is not set up or tested in this
guide yet.

## Share a change: commit, push, pull request

Three words to know:

- **Commit:** save a named step on your own PC.
- **Push:** send your commits to GitHub.
- **Pull request (PR):** ask for your change to be added to the project. Others can read it first.

You need [Git](https://git-scm.com) and the [GitHub CLI](https://cli.github.com). Sign in once:

```powershell
gh auth login
```

**1. Get the project.** If you cannot write to it, this makes your own copy (a fork) and downloads it:

```powershell
gh repo fork MasonMorr19/BashTat-Palace --clone -- --depth 1
```

If you can write to it, use `gh repo clone MasonMorr19/BashTat-Palace -- --depth 1`.
`--depth 1` leaves out the old history. It is still a big download, because the project holds many
sound files and pictures. Then go into the folder:

```powershell
cd BashTat-Palace
```

**2. Make a branch,** so that `main` stays untouched:

```powershell
git switch -c my-first-change
```

**3. Edit a file, then look at what changed.** Check that there are no tokens or private notes:

```powershell
git diff
```

**4. Commit.** Name the files you mean to share, instead of adding everything:

```powershell
git add docs/telegram-claude-bot.md
```

```powershell
git commit -m "Explain the Telegram setup more clearly"
```

**5. Push:**

```powershell
git push -u origin my-first-change
```

**6. Open the pull request.** This opens a page in your browser, where you add a title and say what you changed:

```powershell
gh pr create --web
```

The checks then run by themselves. The project's rules are in [AGENTS.md](../AGENTS.md).
