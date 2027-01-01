# G-G on a private intranet

Use one Git branch per contributor. Give each OS a local G-G checkout or a dated read-only snapshot. Use the same relative paths everywhere. Keep editor caches, locally edited working files and test receipts outside the exchange. Never run two Git clients against one shared working directory.

## Existing evidence

The [Windows pair receipt in merged PR 202](https://github.com/MasonMorr19/BashTat-Palace/blob/bb1ceecc094d05c85e88e495279f0720c6035fac/docs/blue-atlas-workshops/reports/bridge-2027-01-01.json) records 10 GiB and 22 GB with matching SHA-256 at both ends. Treat this as historical Windows evidence. Physical Windows/Fedora, Debian and a restored G-G scene are separate tests.

See the [Claude intranet brief](../08-HANDOFFS/CLAUDE-INTRANET.md) for the offline companion proposal and acceptance tests.

## First handoff

1. Confirm the two intended endpoints, OS and wired route privately. Follow the [Ethernet bridge lab](../../docs/blue-atlas-workshops/ETHERNET-BRIDGE.md). Preserve Wi-Fi, VPN and firewall settings. Use a dedicated writable folder on an existing authorized private share or mounted transfer drive. If no route or mount exists, stop before the copy. The helper opens no service.
2. Open a terminal in the repository root. Use Python 3.10 or newer. Windows can use `py -3` in place of `python3`. Pick fresh destination names under an existing parent. The following examples assume an existing private mount called `/mnt/gg`. Replace that path locally.
3. Start with a 16 MiB synthetic file. Do not select any personal files.

       python3 G-G/07-INTRANET/bridge.py sample ../gg-test-01
       python3 G-G/07-INTRANET/bridge.py copy ../gg-test-01 /mnt/gg/gg-test-01

4. From the receiving OS use its own local path to the received directory. Compare the printed receipt SHA-256 with the one on the sender through a trusted separate channel.

       python3 G-G/07-INTRANET/bridge.py verify /mnt/gg/gg-test-01

5. For the workshop, start with a clean, reviewed revision. Check the explicit public-files list and the contents of each listed file. Create the snapshot, then copy it. The helper refuses an existing destination. It never deletes a source, runs a file, logs in, or creates a share.

       python3 G-G/07-INTRANET/bridge.py snapshot ../GG-001
       python3 G-G/07-INTRANET/bridge.py copy ../GG-001 /mnt/gg/GG-001

6. Verify on the second machine with its trusted helper before opening anything. Restore to a new local folder with the copy command, open the restored project.godot and check the view and recall card. Keep originals and the last known good revision. For changes use a fresh Git branch and a review. Avoid bidirectional live sync.

**Scope.** Use the helper only with its own receipts and trusted snapshots. The hash confirms matching bytes and cannot establish authorship or network speed. Copy time excludes hashing and can include caching. Ctrl+C interrupts a copy. Quarantine a partial directory and retry under a new name. The minimum free-space check is a floor. Observe the larger reserve appropriate to each device.

**Bridge principle.** A large file can originate on any capable OS. Its existence never triggers automatic offloading or replication. Check capacity and purpose on both endpoints before moving it. Real recordings, credentials, local notes and private capture evidence never enter this public packet.

**Private receipt.** Record date, source and destination roles, OS pair, revision, file count, bytes, elapsed copy time, both receipt hashes, restore result and next action. Omit hostnames and network addresses from public summaries.
