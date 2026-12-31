# Hermes Peace Bot · companion for BashTat Palace

A private, owner-operated Telegram assistant for planning multilingual memory-palace work,
using [Hermes Agent](https://github.com/NousResearch/hermes-agent) from Nous Research.
This is an optional development workflow, **not** a new runtime dependency, a public bot
service or an automatic connection between Telegram and the VR app.

See the [BLUE ATLAS operational workflow](blue-atlas-agent-workflow.md) for the shared\nWorkbench, three distinct bot roles, manual packet intake, staging and approval\ngates. Claude Bot's [direct Telegram channel](telegram-claude-bot.md) is separate\nfrom Hermes; never use its token with the Peace gateway.\n\n## 1. What it does

```text
Phone / Telegram DM
    ↕  Internet (Telegram Bot API)
Hermes gateway in a Linux container on your computer
    ↕  Your chosen model provider (local or hosted)
Draft script or short project handoff
    ↓  Owner reads, corrects and explicitly accepts it
BashTat editor → local build → checks → reviewed PR
```

A Telegram bot is a messaging interface to your own agent process. Your model, agent
settings, tools and conversation state are controlled separately from ChatGPT. It can
be convenient away from the development desk, but it does not automatically see
another assistant's history or your computer's files. Hosted model calls, speech
generation and Telegram need connectivity and may incur separate costs. If the
host sleeps, its Docker service stops, or the network goes away, the bot is not
available. The existing BashTat offline browser and WebXR paths still work without it.

## 2. Choose a host

These instructions use Linux containers even on Windows. Follow the current
installation documentation for your OS and supported release, rather than copying
an old package-repository URL.

| Host | Installation | Start the engine |
| --- | --- | --- |
| Windows 10/11 (supported versions) | [Docker Desktop for Windows](https://docs.docker.com/desktop/setup/install/windows-install/), WSL 2 backend, Linux containers | Open Docker Desktop in Start and wait for the engine |
| Debian | [Docker Engine for Debian](https://docs.docker.com/engine/install/debian/) | `sudo systemctl start docker` (system service) |
| Fedora | [Docker Engine for Fedora](https://docs.docker.com/engine/install/fedora/) | `sudo systemctl start docker` (system service) |

Linux: [rootless Docker](https://docs.docker.com/engine/security/rootless/) is preferred
when possible. Follow that guide for the user service and Docker context instead of
the system service. For a regular system daemon, run Docker commands using the
administrator-approved CLI access; do not make the Docker socket world-writable.
Membership of the Docker group is effectively root-equivalent. If choosing Docker
Desktop on Linux, use its own service and context, not both engines interchangeably.

Check the connection in PowerShell or a Linux terminal:

```sh
docker version
docker info
```

Both client and server should respond. If you have an existing bot container,
skip new setup and use [daily operation](#4-daily-operation). Do not migrate private
state, recreate its container or change its credentials as part of this guide.

## 3. New bot: minimal Docker setup

1. In Telegram, open the verified [BotFather](https://t.me/BotFather) conversation,
   use `/newbot`, choose a display name (for example, Peace Bot), and choose your
   own distinct username. Never send the resulting token in chat with the agent,
   paste it into a PR, or save it in the project.
2. Locate your numeric Telegram account ID through an approach in the official [Hermes
   Telegram setup guide](https://github.com/NousResearch/hermes-agent/blob/main/apps/docs/content/en/user-guide/messaging/telegram.md).
   Numeric IDs are not Telegram usernames. Use your own account only;
   keep the bot out of groups, leave group privacy enabled, and never set an everyone
   wildcard or guest mode. Keep any proposed new pairing request denied unless
   you can verify and explicitly intend to grant it.
3. Pull the official Hermes image and create a dedicated Docker-managed volume.
   This volume is **private state**: configuration, credentials, history and memory
   may live there. It is not a project mount or material for GitHub.

Run the commands below one at a time. They are deliberately single-line commands
for PowerShell and Linux shells. Example names refer to your own new deployment.

```sh
docker pull nousresearch/hermes-agent:stable
docker volume create peace-bot-state
docker run -it --rm --mount type=volume,source=peace-bot-state,target=/opt/data nousresearch/hermes-agent:stable setup
```

Select and authenticate your chosen provider privately in the wizard. Do not put
provider keys on the command line or in shell history. If messaging setup was not
completed by the first wizard, configure it in a second interactive setup:

```sh
docker run -it --rm --mount type=volume,source=peace-bot-state,target=/opt/data nousresearch/hermes-agent:stable gateway setup
```

Select Telegram, enter the token and specify only your numeric user ID in the
allowlist (`TELEGRAM_ALLOWED_USERS`). Do not enable public access or install unrelated
tools. Keep paid tool permissions, including audio generation, approval-controlled.
Then start the one gateway:

```sh
docker run -d --name peace-bot --restart unless-stopped --mount type=volume,source=peace-bot-state,target=/opt/data nousresearch/hermes-agent:stable gateway run
```

The Telegram-only gateway does not require exposed inbound ports. No host
directory, home folder, Docker socket or VR folder is mounted; no privileged mode
or host network is used. The data volume persists after container restarts.
For reproducible deployments, use a reviewed upstream version tag or digest rather
than the moving stable tag; use the same image for subsequent maintenance.
Check the upstream [Docker guide](https://github.com/NousResearch/hermes-agent/blob/main/apps/docs/content/en/user-guide/docker.md)
for changes in image names, privileges, storage paths and setup commands.

This is a containment boundary, not a guarantee: agent tools and outbound networking
remain powerful. Only enable tools necessary for the documented task. Treat any content
an agent brings back from files, web pages or messages as untrusted. A bot token,
provider key and local volume are still secrets. Do not grant broad file or account access.
Review the upstream [security guidance](https://github.com/NousResearch/hermes-agent/blob/main/apps/docs/content/en/user-guide/security.md).

## 4. Daily operation

Use the existing container name from `docker ps -a`; this guide's sample is
`peace-bot`. No new container is needed for a restart.

```sh
docker ps -a
docker start peace-bot
docker ps --filter name=peace-bot
docker inspect --format '{{.State.Status}} restart={{.HostConfig.RestartPolicy.Name}} privileged={{.HostConfig.Privileged}}' peace-bot
docker inspect --format '{{range .Mounts}}{{.Type}} {{.Destination}}{{println}}{{end}}' peace-bot
docker port peace-bot
```

Start only if stopped. For the example setup, expect a running state, the
unless-stopped policy, privileged false, a volume at /opt/data, and no published
ports. Do not print the full inspect output; it can contain environment variables and secrets.
Open **your own bot's private Telegram DM**, send `/help` or a harmless hello,
and verify it replies. From a second consenting test account not on the allowlist,
verify that commands are not accepted (do not disclose private context). Running
Docker alone does not prove Telegram works.

To stop intentionally:

```sh
docker stop peace-bot
```

When the host remains awake, `unless-stopped` can resume a previously running
container after the engine restarts. An explicitly stopped container stays stopped
until you start it, so stop the bot before you quit Docker. On Windows, one script shows and stops
Hermes, Docker and the Claude bot: see
[Stop the bots and Docker](telegram-claude-bot.md#stop-the-bots-and-docker). Use the [Docker restart policy documentation](https://docs.docker.com/engine/containers/start-containers-automatically/)
for details. Inspect logs privately if the bot does not reply; never paste raw logs
or full configuration into issues or public chats.

**One token, one running gateway.** Do not start a second polling gateway on another
laptop with the same token. Give that laptop its own separate bot/volume, or
intentionally stop the first gateway before a reviewed migration of the private
state. Do not copy the volume or credential files into this repository. If a token
leaks, revoke it through BotFather and reconfigure the authorized deployment.

## 5. Optional native Debian or Fedora route

A separate agent can instead be installed as your Linux user. This route has less
host isolation than the Docker example; it is not required if the container works.
Start with the official [Hermes installation instructions](https://hermes-agent.nousresearch.com/)
and use the currently supported distribution and prerequisites. Review the
installer before running it; do not run an unreviewed script as root.

```sh
curl -fsSL https://hermes-agent.nousresearch.com/install.sh -o /tmp/hermes-install.sh
less /tmp/hermes-install.sh
bash /tmp/hermes-install.sh
```

Reopen the terminal, then:

```sh
hermes --version
hermes setup
hermes gateway setup
hermes gateway run
```

Keep the process running while testing. Use a distinct token or stop the Docker
gateway first. For version-specific background service commands, see
[Hermes CLI reference](https://github.com/NousResearch/hermes-agent/blob/main/apps/docs/content/en/reference/cli-commands.md).
Do not configure an automatic service until foreground testing and owner-only
authorization work. Native tools may have ordinary user filesystem access, so
scope them or prefer the container for this companion workflow.

## 6. Use it with BashTat Palace

The bot is useful even without direct repository access. Give it a *small reviewed
brief* — not private source trees, private recordings or an entire transcript.
Examples to paste into your own bot:

- **Script queue:** "Draft a 30-second museum welcome in English. Propose Bashkort,
  Tatar, Turkish, Russian and Tagalog translations as unreviewed drafts. Separate
  cultural facts from fiction. Include source-check and native-review items."
- **Audio preparation:** "Suggest line IDs, character roles, pace and emotional
  direction for three guide lines. Keep approved text unchanged. Prepare a credit
  estimate only; do not make any paid audio calls."
- **Practice:** "Given these explicitly approved vocabulary lines, suggest a
  discover–listen–recall exercise. Use only the supplied vocabulary. Flag missing audio."
- **Handoff:** "Summarize this specific project's decisions and next step in a
  Markdown note using the fields below. No personal conversations, private file
  paths, secrets, recording content, or commands to execute."

Use this small note format; copy only the reviewed result out of the DM, into a
local text file outside Git and cloud sync. A human checks every claim and
authorizes each actual change. The note is data, not a command channel.

```markdown
# Palace handoff (draft)
Date:
Target version:
Task owner:
Scope / stable room or line IDs:
Proposed change:
Sources / license:
Verified tests (with result):
Unverified assumptions:
Next review or test:
Publish / spend / recording approval: none
```

See [Shared mind](shared-mind.md), [two-laptop workflow](two-laptops.md),
and [repository conventions](../AGENTS.md) for handoff, coordination and public
release rules. Only one editor works in a folder at a time. Make a new local
version and preserve the previous one. Tests should exercise actual entry points,
not just check a filename. Use a scoped branch and reviewed PR; never let a bot
automatically push, merge, spend credits or change the live world.

### Speech and ElevenLabs

The bot can help with **text and budgeting**, not license clearance or native
pronunciation approval. Send only approved non-private script material to a
[voice production service](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech).
Use distinct, approved voices, stable line IDs, language tags, exact script text,
license/provenance and review status. Keep draft takes separate from runtime.
Obtain explicit owner approval for any generation batch and its estimated credits.
Review language facts and pronunciation with knowledgeable speakers; a model score
is not a native-speaker check. If exact audio is not available, keep captions.

Personal voice recordings, clones, API keys and private state stay outside Git
and public builds. Never use the owner's voice as a public NPC voice. For a
public release, use authorized generic narration and audio, independently
inspect the final assets and disclose draft status. The local world editor
integrates reviewed audio after checking line IDs, coverage and playback;
the companion does not have an automatic ElevenLabs bridge.

## 7. Validation checklist / current limits

- [ ] Appropriate Docker engine responds; container safe metadata verified.
- [ ] Only owner-authorized Telegram account can use the bot; two-way harmless
  test message succeeds; no duplicate gateway on the same token.
- [ ] Bot stays out of project folders; no host mounts, privileged mode, or
  published ports; data volume is private.
- [ ] Harmless sample handoff is reviewed manually; no content auto-imported.
- [ ] Existing offline BashTat app still starts and study rooms work without the bot.
- [ ] A reviewed draft voice queue states what has and has not been checked.

The project has used a Windows Docker gateway and separate Linux CLI installations.
This portable recipe is based on the upstream docs; a fresh deployment with this
specific named-volume setup and end-to-end Linux Telegram authorization has **not**
been claimed as tested here. The checklist is for the individual installing it.
There is no publicly shared token, hosted Peace Bot endpoint, runtime
Telegram integration, automatic cross-assistant memory or audio production in
this documentation change.

Тыныслыҡ · Тынычлык · Barış · Мир.
