# Claude handoff · A local companion for Memory Palace

**GG-002-LAN · 1 January 2027 · Proposal and test brief**

Can two laptops open the same Ufa sunset study, inspect the same project revision and recover the same files while the internet is unavailable? Start with a portable, read-only workshop page. Preserve the hosted Site and the independent working copies.

## What exists

| Component | Verified behavior | Boundary |
|---|---|---|
| [Memory Palace VR, Site v3](https://palace-world-desk-mg19.aceticturaco16384.chatgpt.site) | Public project overview. Sign in with ChatGPT to save a personal copy. The same account can reopen that copy on another online device. Reload to see changes. | Other accounts have their own copy. The public overview stays at its published revision. Personal edits do not auto-publish. |
| Cities & places | 35 unique destinations, 126 stations, 60 places of interest and 8 mapped districts. Kazan links the Tatar and Turkish routes. Ufa and Kazan retain seven fixed loci each. | Catalog inclusion alone provides no evidence of a working 3D scene. |
| [G-G](../README.md) | The four concept paintings, [Godot study](../06-EXPERIMENTS/ufa-sunset/README.md), Blender preview, source and [snapshot helper](../07-INTRANET/README.md) landed in [PR 203](https://github.com/MasonMorr19/BashTat-Palace/pull/203). | G-G is a Git folder. It does not create a network share. |
| [Ethernet evidence](https://github.com/MasonMorr19/BashTat-Palace/blob/31dd78d248680f5fb25c2c1c70d9f75b3bf74e32/docs/blue-atlas-workshops/MIND-BRIDGE-WORKSHOP.md) | [PR 202](https://github.com/MasonMorr19/BashTat-Palace/pull/202) records Windows-to-Windows synthetic transfers of 10 GiB at 116.776 MB/s and 22 GB at 97.156 MB/s, with matching hashes. | No cross-OS transfer, live intranet page or physical headset result follows from this. |

The hosted app has separate source and deployment. Its browser reads the published project or personal state from a same-site API. Server-side identity determines which personal record is accessible in D1. A stale save is rejected. GitHub links open reviewed content. There is no continuous GitHub import, LAN sync, live headset feed or local database replica. No hosted credentials, login headers, account records or private notes belong in the offline copy.

## First assignment for Claude

1. In the full repository read AGENTS.md, docs/shared-mind.md, docs/two-laptops.md and the existing [creative brief](CLAUDE.md). Verify the checkout and run the overlap check for G-G. Use a separate branch. Leave the production VR app and original study intact.
2. Report the current OS, available tools and whether a trusted exchange folder already exists. Keep actual machine names, IPs, mounts and login details local. If the hardware is unavailable, proceed with local staging and label physical tests pending.
3. Build a small offline **G-G/index.html** with relative local assets. Show the source revision, Ufa render, four paintings, learning prompt, package contents and launch instructions. Make it work by opening the file directly. Use no CDN, external fonts, analytics, cloud sign-in or calls to the hosted API. Package public data at build time so the page needs no local server. Offer text instructions to open the project in Godot. Never auto-run a file.
4. If listing more places, derive them from the reviewed public language data in app/data and the VR district atlas. Preserve original station IDs and spellings, deduplicate Kazan, keep the five study languages distinct and flag unverified entries. Do not infer that the dashboard source is present in the VR checkout.
5. Add only reviewed, portable files to G-G/07-INTRANET/public-files.txt. Include the new page in the next snapshot. Keep absolute paths, private voice assets, personal clips, API keys, local work logs, OBS recordings and session state out. Never serve the repository root.
6. Return the smallest reviewable draft with an offline screenshot, revision, test results and remaining blockers. No merge or network reconfiguration as part of this assignment.

## Local rehearsal

From the repository root, use Python 3.10 or newer. On Windows replace `python3` with `py -3`. Use a fresh external staging folder for each run. The parent must exist. The helper refuses to overwrite a prior copy.

```sh
python3 G-G/07-INTRANET/test_bridge.py
python3 G-G/07-INTRANET/bridge.py sample ../gg-demo-01
python3 G-G/07-INTRANET/bridge.py copy ../gg-demo-01 ../gg-demo-readback-01
python3 G-G/07-INTRANET/bridge.py snapshot ../gg-workshop-01
python3 G-G/07-INTRANET/bridge.py copy ../gg-workshop-01 ../gg-restore-01
python3 G-G/07-INTRANET/bridge.py verify ../gg-restore-01
godot --headless --path ../gg-restore-01/06-EXPERIMENTS/ufa-sunset --quit-after 3 -- --test
```

Compare the snapshot and restored receipt hashes. Open the restored JPEG and, once implemented, index.html in a clean browser session with network access disabled. Check for missing images and external requests. Inspect the local Godot scene, movement, word-card toggle and reset separately. Report the headless check independently from graphics and Quest testing.

## Physical intranet trial

Use two separate computers. A suitable first pair is Windows and Fedora, followed by Debian and Fedora. A direct Ethernet pair is enough for a two-machine trial. For three or more simultaneous devices, consider a private LAN through a switch or existing router.

- Confirm the intended wired route using the [bridge procedure](https://github.com/MasonMorr19/BashTat-Palace/blob/31dd78d248680f5fb25c2c1c70d9f75b3bf74e32/docs/blue-atlas-workshops/ETHERNET-BRIDGE.md). Keep existing Wi-Fi, VPN, firewall and default routes intact.
- With an existing authorized private mount, use the [transfer instructions](../07-INTRANET/README.md). Verify the 16 MiB sample on the receiving machine first. Compare the receipt through a separate trusted channel. Then transfer the reviewed workshop and verify again. Restore to a new local directory before opening it. A local copy on one disk is a rehearsal only.
- If no private mount exists, report that dependency and propose a dedicated, access-controlled exchange folder. Do not open ports, enable a share or expose services without owner authorization.
- Record the result privately. Keep one local Git checkout per contributor. Never sync a live database, Git working tree, editor cache or raw recordings. A large file can originate on any capable device. Transfer only the selected project payload.
- Later, if requested, host only the reviewed static folder on a designated LAN machine for browser access. Keep it read-only and limited to the approved private network. A shared editable board would require a separate design for local identity, ownership, conflicts, backups and recovery. Keep that decision separate from the first trial.

## Reply to the owner

Report **Passed**, **Pending** or **Blocked** for each of local restore, offline browser, physical transfer, desktop Godot and Quest 2. Include the revision, OS pair, byte count, receipt match, what was seen and the smallest next step. Keep private evidence local. If a copy fails, preserve the source, set the failed copy aside and retry with a fresh destination.
