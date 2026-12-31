# Talk to Claude Code from Telegram (Windows)

This guide connects your own Telegram bot to Claude Code on a Windows PC, using the official
Telegram plugin. The bot can answer in text or, with ElevenLabs, out loud. The last part shows how to share a change like this one with a commit, a push
and a pull request.

It is an optional helper for working on the project. The palace apps do not need it and still
work offline.

**You need:** Windows 10 or 11, a Claude account that includes Claude Code, Telegram,
and about 15 minutes.

**Good to know first**

- The bot answers only while the PC is awake, online, and the Claude window is open.
- The bot reaches Claude Code on your PC. Let only your own Telegram account use it.
- Everyone needs their own bot, their own Claude account and, for audio, their own ElevenLabs account.
  Do not share a sign-in or a token.
- The bot token works like a password. Never put it in a chat, a screenshot or this repository.

## 1. Make the bot

1. In Telegram, open [@BotFather](https://t.me/BotFather) and send `/newbot`.
2. Choose a name, then a username that ends in `bot`.
3. BotFather sends you a token: numbers, a colon, then a long code. Keep that chat open.

For a bot you already have, send `/mybots`, pick the bot and choose **API Token**.

## 2. Get the project, Bun and Claude Code

The helper scripts are in this repository. With the [GitHub CLI](https://cli.github.com) installed:

```powershell
gh repo clone MasonMorr19/BashTat-Palace -- --depth 1
```

```powershell
cd BashTat-Palace
```

It is a big download, because the project holds many sound files and pictures.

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
powershell -NoProfile -ExecutionPolicy Bypass -File tools\telegram_bot\save_token.ps1
```

Paste the token and press **Enter**. It stays hidden. The script asks Telegram whether the token
is real, saves it only if it is, and prints **SAVED** with your bot's name.

The token is saved outside the repository, in `.claude\channels\my-telegram-bot\.env` in your user
folder. The bot has a folder of its own on purpose. With the plugin's usual folder, the Claude desktop
app can start a second copy of the bot that takes your messages and never answers.

## 4. Add the plugin and start

```powershell
& "$HOME\.local\bin\claude.exe" plugin install telegram@claude-plugins-official
```

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools\telegram_bot\start_bot.ps1
```

Keep this window open: it is the bot. Near the top it should mention **Channels**.

## 5. Pair your account and lock the bot

1. Send your bot any message in Telegram. It replies with a pairing code.
2. In the Claude window, type this with your own code:

   ```text
   /telegram:access pair <code>
   ```

   `/start` and `/status` do not give a code. Any ordinary message does.

3. Lock the bot so that strangers cannot ask for a code:

   ```text
   /telegram:access policy allowlist
   ```

4. Send the bot another message. Claude should answer.

Only approve a code that you asked for yourself.

## If the bot does not answer

| What you see | What to do |
| --- | --- |
| No reply at all | Check that the Claude window is open and was started with `start_bot.ps1` |
| The log says `TELEGRAM_BOT_TOKEN required` | Do step 3, then close Claude and start it again |
| It still fails just after you saved the token | Leave the Claude window open. It tries again by itself within about 15 minutes |
| You were paired, but messages get no answer | A second copy of the bot may be taking them. Check that `.claude\channels\telegram` has no `.env` file, then restart the Claude app and the bot |
| The log says `409 Conflict` | Another program is using the same bot. Use one program per token |
| The token was shown to someone | In BotFather, choose **Revoke current token**, then do step 3 again |

The bot for [Hermes](https://github.com/NousResearch/hermes-agent) is a different program.
If you run both, give each one its own bot and token.

## Restart the bot

Restarting closes the Claude program that runs the bot and opens a new one. Do it after you change a
setting, a plugin or the bot's instructions, because Claude reads those only when it starts.

1. Wait until the bot has finished answering. A restart cuts off whatever it is doing.
2. Close the bot window, or type `/exit` in it. This also stops the small helper program (`bun`) that
   talks to Telegram.
3. Start the bot again:

   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File tools\telegram_bot\start_bot.ps1
   ```

4. Wait about 30 seconds, then send it a message.

| What | After a restart |
| --- | --- |
| Bot name, token and pairing | Kept. They are saved on your PC, so you do not pair again |
| Your files and the chat you see in Telegram | Kept |
| What Claude remembers of the conversation | Starts empty with `start_bot.ps1`. The old one stays saved on your PC |
| Settings, plugins and bot instructions | Read again, so changes take effect |

To continue an old conversation instead, start `claude` yourself with `--resume <session id>`, the
same `--channels` option and the same `TELEGRAM_STATE_DIR` that `start_bot.ps1` uses. The whole old
conversation is then sent with every message, which uses more of your plan.

Never start a second copy while the first is open. Two copies share the messages, and some get lost.

## Stop the bots and Docker

This shows what is running and asks what to stop. Press Enter to leave everything running:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools\telegram_bot\stop_apps.ps1
```

Add `-WhatIf` to see what it would stop without stopping anything.

| App | How to exit it by hand |
| --- | --- |
| Claude bot | Type `/exit` in its window. Closing the window works too |
| Hermes chat window | Type `/quit` |
| Hermes bot in Docker | `docker stop <name>`. `docker ps` shows the name |
| Hermes bot on your PC | `hermes gateway stop`, or Ctrl+C in the window that runs it |
| Docker Desktop | Right-click the whale by the clock and choose **Quit Docker Desktop**, or run `docker desktop stop` |

- Closing the Docker Desktop window does not stop Docker. It keeps running by the clock.
- Stop Hermes **before** you quit Docker. Otherwise it starts again by itself with Docker, if it was
  set up with `--restart unless-stopped`.
- To keep Docker from starting with Windows, open its **Settings**, then **General**, and turn off
  **Start Docker Desktop when you sign in**.
- Stopping cuts off anything a bot is doing. Tokens, settings and saved conversations are kept.
- Other tools that use Docker, such as Claude's Docker connection, stop working until you open it again.

## Leave the Claude bot on, or turn it off?

The Claude bot and a Hermes bot in Docker are separate. Closing Docker turns Hermes off, and the Claude
bot stays on. The Claude bot does not need Docker. Without it, Claude only loses the extra tools that
run in Docker, if you added any.

| Leave it on | Turn it off |
| --- | --- |
| You want to message Claude from your phone | You will not use it for a while |
| Waiting for messages uses none of your Claude plan. Messages, and the work they start, do | You want the memory back |
| The PC has to stay awake for it to answer | You do not want it able to work on your files right now |

To turn off only the Claude bot:

1. Check in Telegram that it has finished its last job.
2. Run `stop_apps.ps1` as shown above, type **1** and press Enter.
3. Wait a few seconds. It should say `Claude Telegram bot : stopped`.

It does not answer messages while it is off. To turn it back on, run `start_bot.ps1` and leave that
window open:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools\telegram_bot\start_bot.ps1
```

To turn Hermes back on, open Docker Desktop, wait until it is running, then use the name of your
container:

```powershell
docker start peace-bot
```

## Pass knowledge from Claude and ChatGPT to Hermes

The [BLUE ATLAS Workbench](blue-atlas-agent-workflow.md) is the shared review board. Claude's role\nis dialogue, pronunciation QA, audio reuse and credit estimates. The Claude Code Telegram\nchannel is a separate transport, not a Hermes provider or gateway. Use the approved Claude\npacket and return its result as a draft, after the owner reviews the public-source content.\nThe Workbench does not automatically send to Telegram or read Claude's history; the first\npilot was manual. Do not spend ElevenLabs credits or make production changes just because a\npacket was approved for drafting.

```text
(Claude + ChatGPT) --> you check it --> Hermes
```

Claude, ChatGPT and Hermes do not share a memory. Nothing moves between them by itself:

1. Ask Claude or ChatGPT for a short note of what was decided, with the source of each fact.
2. Read it. Take out private details, tokens and anything you are not sure of.
3. Send the note to your Hermes bot and ask it to save it as a draft.

Setting up the Hermes bot is covered in
[pull request 186](https://github.com/MasonMorr19/BashTat-Palace/pull/186).

## Spoken answers with ElevenLabs

1. In Claude's settings, open **Connectors**, add **ElevenLabs** and sign in with your own account.
2. Install Python and [ffmpeg](https://ffmpeg.org), then the speech-to-text package:

   ```powershell
   python -m pip install faster-whisper
   ```

3. Close the bot window and start the bot again.
4. Hold the microphone in Telegram and speak, or type "Reply with audio" and your question.

Your PC turns your voice into text by itself, for free. The first voice message is slow, because a
speech model of about 500 MB is downloaded. It is a small model and can mishear less common languages.

## Keep usage low

There are two separate allowances: your Claude plan and your ElevenLabs credits.

| Habit | Why it helps |
| --- | --- |
| Type when you do not need audio | Text answers use no ElevenLabs credits |
| Keep the 300-character limit on speech | One spoken answer of 298 characters used about 150 credits |
| Stay on the lighter model that `start_bot.ps1` picks | `-Model opus` uses more of your Claude plan |
| Type `/clear` in the bot window when you change subject | Every message sends the whole conversation again |
| Turn off connectors and plugins you do not use | They add to every message. With many turned on, a plain "Hi" carried about 98,000 tokens |
| Ask small questions | A big job, such as "compare all my projects", uses far more than a chat |

Type `/usage` in the bot window to see how much of your Claude plan is left.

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
