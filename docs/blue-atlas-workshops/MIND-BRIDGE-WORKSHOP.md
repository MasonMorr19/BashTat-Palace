# Mind Bridge Workshop — first physical transfer milestone

**1 January 2027 | Windows ↔ Windows direct Ethernet | documentation milestone, not a software release**

## Iterations: previous, current and planned

| Iteration | Scope | Result |
| --- | --- | --- |
| 1 | Wired peer discovery and source-bound ping, both directions | PASS: 8/8 replies, 0% loss, 1–3 ms; negotiated 1 Gbps |
| 2 | 10 GiB (10,737,418,240 bytes), sender to receiver | PASS: 91.949 s, 116.776 MB/s, 934.209 Mbps, SHA-256 exact match |
| 3 | 22 GB (22,000,000,000 bytes), same direction | PASS: 226.440 s, 97.156 MB/s, 777.249 Mbps, SHA-256 exact match |
| 4 | 30 GB and 45 GB endurance | PLANNED: wait for at least 45 GB and 60 GB free respectively on both endpoints, preserving a 15 GB reserve; one test at a time |
| 5 | [USB 2.0 / USB 3.0](USB-BENCHMARK-LAB.md) | PLANNED: controlled same-drive write/read and checksum comparison |
| 6 | Windows ↔ Fedora | PENDING: repeat local configuration and reachability proof with the alternate OS; no cross-OS throughput claim |
| 7 | BagIt knowledge packet restore | PENDING physical transfer and usability; separate local synthetic BagIt prototype reports 27 tests on Ubuntu, 26 pass and one platform-specific skip on Windows |
| 8 | Lubuntu lightweight seed node | PROPOSED: offline, rights-cleared synthetic experiment before any sharing or deployment |

## Measured evidence

| Trial | Sender time (s) | Sender MB/s | Receiver time (s) | Receiver MB/s | Receiver Mbps | Fraction of 1 Gbps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 GiB | 92.009 | 116.700 | 91.949 | 116.776 | 934.209 | 93.42% |
| 22 GB | 226.498 | 97.131 | 226.440 | 97.156 | 777.249 | 77.72% |

The longer run attained about 83.2% of the earlier payload rate. A difference is observed, but its cause was not isolated; disk read/write, CPU, background load and buffering may affect results. A single run is not a performance guarantee. Timings measure file transfer, not source generation, final disk flush or checksum readback. Decimal MB/s here is bytes / 1,000,000 / elapsed seconds; Mbps is eight times MB/s. 10 GiB uses binary units; 22 GB uses decimal units.

Two newly generated, incompressible random test files were written to the sender and read over a one-shot TCP connection bound to the authorized wired addresses, with exact peer checking, fixed payload length, and an accept/read timeout. The receiver wrote a fresh temporary file and independently hashed it; the source hash was also independently checked. No real project files or private recordings were moved. No new firewall rule was needed; all profiles were still enabled after both trials, and temporary listeners stopped. The two temporary test copies for each trial were removed after verification; small receipts retained locally.

A matching SHA-256 is an integrity check, not proof of correctness, authorship, rights, or restored usability. This milestone is direct Ethernet throughput and byte-integrity proof, not an IPFS, USB, Windows/Linux, or production archive deployment. [Public synthetic receipt summary](reports/bridge-2027-01-01.json) records results without hostnames, addresses, adapter identifiers, personal file paths, or private data.

## Comparison against USB standards

| Connection | Raw signaling speed / actual measured throughput | 22 GB time |
| --- | --- | --- |
| USB 2.0 Hi-Speed (standard) | 480 Mbps = 60 MB/s raw | At least 366.67 s (ideal ceiling) |
| Gigabit Ethernet (negotiated) | 1,000 Mbps = 125 MB/s raw | At least 176 s (ideal ceiling) |
| 10 GiB Ethernet trial | 934.209 Mbps = 116.776 MB/s measured | ~188.4 s extrapolated |
| 22 GB Ethernet trial | 777.249 Mbps = 97.156 MB/s measured | 226.44 s measured |
| USB 3.0 / USB 5Gbps (standard) | 5,000 Mbps = 625 MB/s raw | At least 35.2 s (ideal ceiling) |

USB standards are nominal signaling ceilings, not observed disk speeds. Protocol overhead, encoding, host, cable, drive, and caching affect real copying. USB-C is a connector shape, not a throughput rating. See [USB-IF Hi-Speed](https://www.usb.org/node/214) and [USB-IF USB 3.0 specification supplement](https://www.usb.org/document-library/inter-chip-supplement-usb-revision-30-specification-revision-102). The USB lab will measure the same physical drive and synthetic file through both modes; no USB measurement is claimed here.

## Top five learning objectives

1. **Network fundamentals.** Distinguish physical link negotiation, addressing, local routing, round-trip latency, and end-to-end data throughput; verify the intended peer without relaxing security.
2. **Measurement and experimental design.** Calculate byte sizes, throughput, and time; compare standards against measured results; control file, drive, connection, and method, and record repeatable observations.
3. **Data integrity and sustainable preservation.** Verify SHA-256 receipts, use versioned BagIt snapshots, preserve Obsidian/Markdown sources, distinguish matching bytes from verified meaning and restoration usability.
4. **Computational reasoning and research.** Use Python and R for repeatable experiments, explicit state rules and independent tests. Two implementations agreeing can still miss a behavioral rule; test the intended rule separately.
5. **Collaborative applied learning.** Move reviewed multilingual notes, audio cues and stable scene IDs between research, creative agents, and the Palace. Keep private material local; curate an audit and review milestone before sharing.

## Claude handoff

Read the synthetic receipt and this workshop, then select one small pending experiment. Do not rerun a large test while disk reserves are insufficient. Use the same payload and timer boundaries, retain a new receipt and verify independently. Keep actual machine setup and private evidence local. No public seeding, real archive movement, or changes to any vault or runtime without explicit approval.
