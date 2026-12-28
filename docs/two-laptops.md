# Two laptops, one BashTat

BashTat is built on two laptops. This page says which one does what, and how work passes between
them through GitHub. Read it before starting a job on either one.

## Which laptop is which

| | 1st: ThinkPad E595 | 2nd: ThinkBook 14 G2 ARE |
|---|---|---|
| Processor | Ryzen 5 3500U, 4 cores | Ryzen 7 4700U, 8 cores |
| RAM | 24 GB (about 22 usable) | 16 GB (about 14 usable) |
| Graphics | built in, no NVIDIA card | built in, no NVIDIA card |
| Free disk space (27 December 2026) | about 32 GB | about 291 GB |
| Best at | editing, tests, merging | long, heavy jobs |

**Check the laptop first.** A Claude thread opened on one laptop's screen can still be running on the
other. In PowerShell:

```powershell
(Get-CimInstance Win32_ComputerSystem).SystemFamily
```

The ThinkPad answers `ThinkPad E595`. On the ThinkBook, expect an answer that names the ThinkBook. If
it is the wrong laptop, stop and open a thread on the right one.

## Who does what

- **ThinkBook:** recording batches, painting, audio checks, and jobs that download new models.
  One heavy job at a time, because of its 16 GB of RAM.
- **ThinkPad:** editing, tests, merging, rebuilding the app and the web copy, and jobs that need more
  RAM, such as the larger translation model.

Small recordings can be made on either laptop.

## How a job goes

1. **Look first.** Run `git fetch origin`, then read the job list below, the open pull requests and the
   newest `claude/` branches. If someone is already doing the job, choose another.
2. **Claim it.** Start a branch from `origin/main` and push it early, so the other laptop can see it.
   ThinkBook branches start with `claude/laptop2-`.
3. **Do it** in a visible window that can be stopped and carried on.
4. **Hand it over.** Push the branch, open a pull request, and say what was checked and what was not
   (for example, "nobody has listened to these yet").
5. **Merge on the ThinkPad**, once the checks are green and the owner says yes.

Two laptops never push to the same branch. The general rules are in [AGENTS.md](../AGENTS.md).

## Job list

As of 27 December 2026. Open pull requests and branches are newer than this list, so trust them if they
disagree. Update the list in the same pull request as the job.

| Job | Laptop | State |
|---|---|---|
| Dialogue takes and scenes for the VR palace (`recordings/`, all five languages) | ThinkPad | done |
| Give the women of the VR world the voices in `recordings/voices.json` | ThinkPad | next, after the VR pull requests |
| Next heavy job | ThinkBook | to be chosen by the owner |
| Russian sentences, dictionary words and phrases | ThinkBook | done |

## What to say to Claude

- On the ThinkBook: "Read `docs/two-laptops.md` and do the next heavy job."
- On the ThinkPad: "Read `docs/two-laptops.md` and merge the ThinkBook's branch", with its name.
