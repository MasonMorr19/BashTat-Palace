# Set up a new computer or phone in under an hour

This installs Claude, ChatGPT, Obsidian, ElevenLabs, Hermes and, if you want it, Docker or VirtualBox.
It is optional: the palace apps do not need any of these.

The times are estimates for fast internet and accounts you already have. A slow connection, a Windows
update or a restart can take longer. Install names and links were checked on 31 December 2026.

## What runs where

| App | Windows | Mac | Linux | iPhone, iPad | Android |
| --- | --- | --- | --- | --- | --- |
| Claude | Yes | Yes | Yes, beta | Yes | Yes |
| Claude Code | Yes | Yes | Yes | No, it runs on a computer | No, it runs on a computer |
| ChatGPT | Yes | Yes | In the browser | Yes | Yes |
| Obsidian | Yes | Yes | Yes | Yes | Yes |
| ElevenLabs | In the browser | In the browser | In the browser | Yes | Yes |
| Hermes | Yes | Yes | Yes | Through Telegram | Through Telegram |
| Docker | Yes | Yes | Yes | No | No |
| VirtualBox | Yes | Yes | Yes | No | No |

A phone cannot replace the computer here. Hermes and Docker run on a computer that stays awake, and you
talk to Hermes from the phone. Hermes has an Android package too, but its own guide says it is broken
right now.

**You do not need Docker for Hermes.** Hermes installs by itself. Docker keeps it more separate from your
own files. If you are short of time, skip Docker and VirtualBox.

## Before you start (5 minutes)

- Have your sign-ins ready for Claude, OpenAI, ElevenLabs and Telegram. A password manager helps.
- Claude Code needs a paid Claude plan or a Console account. The free plan does not include it.
- On a computer that is not yours, ask first. Use the websites instead of installing, in a private
  window, and sign out when you finish.
- Never put passwords, bot tokens or API keys in a chat, a screenshot or this repository.

## Phone (10 minutes)

1. Install **Claude by Anthropic**, **ChatGPT** by OpenAI, **Obsidian**, **ElevenLabs** and **Telegram**
   from the App Store or Google Play. Check the maker's name, because there are copies.
2. Open each one and sign in.
3. In Obsidian, create a vault or connect the one you sync. See [Obsidian](#obsidian-5-minutes).

Claude needs [iOS 18 or newer](https://support.claude.com/en/articles/9266462-install-claude-for-ios) or
[Android 8 or newer](https://support.claude.com/en/articles/9612887-install-claude-for-android).

## Computer: install the apps (15 minutes)

### Windows 10 or 11

Open **PowerShell** from the Start menu and paste this. Say yes if Windows asks for permission:

```powershell
winget install -e --id Anthropic.Claude; winget install -e --id OpenAI.ChatGPT; winget install -e --id Obsidian.Obsidian; winget install -e --id Git.Git
```

Then Claude Code:

```powershell
irm https://claude.ai/install.ps1 | iex
```

If `winget` is not found, update **App Installer** in the Microsoft Store, or use the download pages below.

### Mac

With [Homebrew](https://brew.sh) installed:

```sh
brew install --cask claude claude-code chatgpt obsidian
```

### Linux

- Claude Code: `curl -fsSL https://claude.ai/install.sh | bash`
- Obsidian and the Claude app: use the download pages below.
- ChatGPT: use [chatgpt.com](https://chatgpt.com) in the browser.

### Download pages for any computer

[Claude](https://claude.com/download) ·
[Claude Code](https://code.claude.com/docs/en/setup) ·
[ChatGPT](https://chatgpt.com/download) ·
[Obsidian](https://obsidian.md/download) ·
[ElevenLabs](https://elevenlabs.io/app)

## Connect them (10 minutes)

### Claude and ChatGPT

Open both apps and sign in. For Claude Code, open a new terminal, type `claude` and follow the sign-in.

### Obsidian (5 minutes)

Choose **Create new vault**, or **Open folder as vault** if you already have one. To have the same notes on
your phone, pick **one** way to sync:

| Your devices | Simple choice |
| --- | --- |
| iPhone and Mac | iCloud, free within your storage |
| Any mix of phone and computer | [Obsidian Sync](https://obsidian.md/sync), paid |
| Android and a computer | Obsidian Sync, or Syncthing-Fork if you do not mind more setup |

Do not run two kinds of sync on one vault, because that can damage notes. Obsidian also warns that iCloud
on Windows can duplicate or damage files. See
[Obsidian's sync guide](https://obsidian.md/help/sync-notes).

### ElevenLabs

It works in the browser, so there is nothing to install on a computer. To let Claude use it, open Claude's
settings, then **Connectors**, add **ElevenLabs** and sign in. Speech made this way uses your ElevenLabs credits.

## Hermes (15 minutes)

Windows, in PowerShell:

```powershell
iex (irm https://hermes-agent.nousresearch.com/install.ps1)
```

Mac or Linux:

```sh
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
```

Open a new terminal, then set it up and say hello:

```sh
hermes setup
```

```sh
hermes
```

Setup asks which AI should power it. You can sign in with a ChatGPT subscription, or use an API key from
another company. Claude needs a Max plan with extra usage credits, or an API key. API keys are paid for by use.

To reach it from your phone, make a **new** bot with [@BotFather](https://t.me/BotFather), then:

```sh
hermes gateway setup
```

```sh
hermes gateway run
```

Leave that window open. Allow only your own Telegram account. Never use one bot token on two computers or in
two programs, because messages get lost. Moving to a new computer? Stop the bot on the old one first.

## Optional: Docker or VirtualBox

You rarely need both.

| | Docker | VirtualBox |
| --- | --- | --- |
| What it is | Runs one program in its own box | Runs a whole second computer in a window |
| Good for | Hermes kept apart from your files | Trying Linux |
| Needs | 8 GB of memory on Windows, 4 GB on Mac and Linux | Room for a second system: plan for 8 GB of memory and 30 GB of disk |
| Extra time | About 15 minutes, plus a restart | 30 minutes or more, because you also install the second system |

With VirtualBox, the whole list can go past an hour.

### Docker

On Windows, open PowerShell with **Run as administrator**, then restart the PC after the first command:

```powershell
wsl --install --no-distribution
```

```powershell
winget install -e --id Docker.DockerDesktop
```

On a Mac: `brew install --cask docker-desktop`. On Linux, follow
[Docker's Linux page](https://docs.docker.com/desktop/setup/install/linux/).

Open Docker Desktop and wait until it says it is running. If it complains about **virtualization**, that has
to be turned on in the PC's BIOS or UEFI settings. Docker Desktop is free for personal use.

To keep it from opening by itself, turn off **Settings**, **General**, **Start Docker Desktop when you sign
in**. If it still opens on Windows, turn it off in **Task Manager**, **Startup apps**.

To run Hermes in Docker instead of installing it, follow
[the Hermes Peace Bot guide](hermes-peace-bot.md#3-new-bot-minimal-docker-setup).

### VirtualBox

- Windows: `winget install -e --id Oracle.VirtualBox`
- Mac: `brew install --cask virtualbox`
- Linux and others: [VirtualBox downloads](https://www.virtualbox.org/wiki/Downloads)

Then download [Ubuntu](https://ubuntu.com/download/desktop), choose **New** in VirtualBox and pick the file. A
Mac with an Apple chip needs the ARM version of the second system.

## The hour at a glance

| Minutes | Do this |
| --- | --- |
| 0 to 5 | Get your sign-ins ready and start the computer installs |
| 5 to 15 | While they download, set up the phone |
| 15 to 25 | Sign in to Claude, ChatGPT and Claude Code |
| 25 to 35 | Obsidian vault and sync, ElevenLabs connector |
| 35 to 50 | Hermes and its Telegram bot |
| 50 to 60 | Run the checks below |

Docker adds about 15 minutes. Start it first if you want it, because of the restart.

## Check that it works

- [ ] Claude and ChatGPT each answer "hello" on the computer and the phone.
- [ ] `claude --version` and `hermes --version` each print a number.
- [ ] A note written on the computer shows up in Obsidian on the phone.
- [ ] ElevenLabs plays one short sentence.
- [ ] Hermes answers in Telegram.
- [ ] If you installed Docker, `docker run --rm hello-world` prints a welcome.

Next: [talk to Claude Code from Telegram](telegram-claude-bot.md), or
[turn the bots and Docker off](telegram-claude-bot.md#stop-the-bots-and-docker).
