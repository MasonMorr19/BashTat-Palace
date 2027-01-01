# USB benchmark lane — ready to set up, not measured

## Controlled test
- Use the same healthy, designated external drive, same synthetic data, same host and same copy method. Do not use private files or existing archives.
- Start with a 1 GB pilot; when ready use a 10 GiB sample for a fair comparison with the first Ethernet run. Save a source SHA-256 receipt.
- Confirm the drive letter, volume label, free capacity, file system, port and negotiated USB mode. Never infer mode from connector color or shape. USB 2.0 Hi-Speed = 480 Mbps; USB 3.0 = 5 Gbps (raw signaling). Confirm the port mode via Windows hardware reporting or the physical port specification; mark unverified if unavailable.
- Write the source file into a new dedicated benchmark folder on the external drive. Measure bytes and elapsed seconds through completion/flush; separately verify the external file hash.
- Read/copy the external sample into a fresh dedicated local folder, measure elapsed time and verify the local copy hash. Flush and distinguish cached reads from first reads; don't call a cached read an uncached device measurement.
- Keep only the tiny receipts and remove only generated test files after verified completion. Safely eject before moving to another USB port. For fair comparison keep host, drive, cable, file and method fixed; repeat if there is variance.
- No formatting, drive-wide scans, deletion of existing files, or raw disk writes. Keep at least 15 GB free on system drives. No 30 or 45 GB test until both endpoints have the required free space.

Record: timestamp, test ID, host role, port/mode, exact bytes, timer seconds, MB/s, Mbps, source/dest SHA-256 match, cache/flush conditions, errors, free space before/after. USB tests remain planned; archive receipts are not controlled USB standards benchmarks.

References: https://www.usb.org/node/214 and https://www.usb.org/document-library/inter-chip-supplement-usb-revision-30-specification-revision-102
