# Ethernet bridge laboratory (Windows / Linux)
## Goal
Prove a private direct link between two identified computers, then repeat when one is booted into Linux. This is a LAN between paired hosts, not a Windows Network Bridge connection that forwards Wi-Fi, not a public service, not an Internet-sharing configuration. The physical link may be 1 Gbps; 1 Gbps is a negotiated upper bound, not a measured file-transfer speed.

## Stage 1: identify and preflight
Record the intended host role and exact wired interface locally. Windows can use `Get-NetAdapter -Physical`, `Get-NetIPAddress -AddressFamily IPv4`, and `Get-NetRoute -DestinationPrefix '0.0.0.0/0'`. Fedora/Debian can use `ip -br link`, `ip -br addr`, `ip route` and `nmcli device status`. A full Windows hostname and legacy NetBIOS name can differ or truncate; confirm the real hostname and exact wired adapter locally rather than relying on one environment variable. Verify physical link, no conflict, and a separate management connection first.

## Stage 2: local configuration (owner-controlled)
Choose an unused small, private IPv4 subnet with two usable peer addresses. Record the actual values in a private setup note; no real addresses are published here. Add only the intended wired interface's address and prefix length, with no Ethernet default gateway or DNS. Use the OS's normal administrator authorization, preserve Wi-Fi/VPN routing, and prepare a rollback to the previous wired configuration. Do not disable security software, expose public ports or force a route change. On NetworkManager, use a separate connection profile, not an alteration to the existing Wi-Fi profile.

## Stage 3: proof in each boot mode
1. Verify both intended addresses are preferred/usable and the default routes are unchanged. On each host, ping only the exact authorized wired peer, four packets.
2. Verify reply source, loss, latency, and local neighbor mapping. A timeout or destination-unreachable response is not a peer reply. Link up does not prove IP reachability.
3. If neighbor discovery succeeds but ICMP is blocked, diagnose the exact profile. If a rule is needed, have the owner explicitly approve the narrow wired-peer-only scope; never disable firewall/VPN broadly.
4. Only after the network proof should a separately approved local transfer mechanism move a synthetic test file. Compare SHA-256 before/after, record measured bytes/time if doing a throughput test, then shut down temporary listeners. Do not open shares, scan other devices or copy private data by default.
5. User switches the alternate boot OS when safe. Repeat stages 1–4 for Windows ↔ Linux; do not assume settings carry across operating systems.

## Public example receipt (fill privately)
Pair labels, boot modes, NIC up/down, negotiated link speed, paired IP configured yes/no, no conflicting default route yes/no, peer reply count A→B and B→A, loss/latency, checksum equality, actual transfer time if tested, rollback availability, date, PASS / PARTIAL / BLOCKED. Do not publish local identifiers, MACs, IPs, adapters' secrets or actual archive file paths.

Status at draft creation: Windows ↔ Windows PASS. Both endpoint addresses verified, negotiated 1 Gbps, correct peer neighbors. After the owner authorized a single peer-scoped ICMPv4 inbound rule on the wired interface, both source-bound directions passed 4/4 requests each, 0% loss, 1–3 ms. All Windows firewall profiles remained enabled. No shares or application ports exposed. Cross-OS testing remains pending; on 1 January 2027 two synthetic Windows-to-Windows file trials passed: 10 GiB at 934.209 Mbps and 22 GB at 777.249 Mbps, both SHA-256 verified. See [Mind Bridge Workshop](MIND-BRIDGE-WORKSHOP.md) for the milestone and limits. This page is a checklist and a summary; the original receipts stay private.


## First transfer principle: package → hash → transfer → verify → unpack
Package one coherent project or reviewed research packet at a time, not the entire disk or vault. A ZIP can reduce per-file overhead when a directory contains many small Markdown, CSV, JSON, and code files. Compression itself helps when the data compresses well; large audio/video/image archives and model weights may be already compressed, so prefer a store-only archive or ordinary verified copy when that is faster. Do not consume the source machine's last free disk space creating a huge temporary ZIP. For very large transfers, split at meaningful project/checkpoint boundaries to make retry and recovery easier.

Before copy: create a relative-path, byte-count and per-file SHA-256 manifest for the approved payload, record the archive's own SHA-256 and size, and preserve the source. Reject absolute paths, parent traversal, unexpected links, private data and untrusted archive contents. Use an approved transfer mechanism bound to the dedicated pair; do not expose a broad file share or upload to a third party. At the receiver, compare the archive size and SHA-256, inspect entries, unpack into a fresh intended destination, verify the per-file manifest and test one suitable entry point. Only after successful transfer and restoration verification may the owner authorize removal of originals. Distinguish compression ratio from transfer speed: measure actual bytes over the link divided by elapsed transfer time, not the original uncompressed size. Negotiated 1 Gbps corresponds to a theoretical 125 MB/s, not a measured payload rate.

A small synthetic lab ZIP with a checksum receipt is a portability test (not a throughput benchmark). The two larger synthetic file transfers are now proven; physical BagIt packet restore and usability are separate, pending checks. No real archive or private file is necessary for these tests.
