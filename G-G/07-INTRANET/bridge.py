"""Create a local synthetic test or copy a reviewed G-G snapshot into a new folder."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
MIB = 1024 * 1024
TEST = 'synthetic.bin'
RECEIPT = 'SHA256.json'


def clean(path):
    if path.is_symlink() or getattr(path, 'is_junction', lambda: False)():
        raise ValueError('Refusing a link: ' + str(path))
    return path


def digest(path):
    h = hashlib.sha256()
    with clean(path).open('rb') as f:
        for block in iter(lambda: f.read(MIB), b''):
            h.update(block)
    return h.hexdigest()


def inventory(root):
    clean(root)
    if not root.is_dir():
        raise ValueError('Source must be a directory')
    files = {}
    for folder, dirs, names in os.walk(root, onerror=raise_io):
        for sub in dirs:
            clean(Path(folder) / sub)
        for name in names:
            p = clean(Path(folder) / name)
            key = p.relative_to(root).as_posix()
            if key != RECEIPT:
                if not p.is_file():
                    raise ValueError('Regular files only')
                files[key] = [p.stat().st_size, digest(p)]
    return files


def raise_io(error):
    raise error


def verify(src):
    manifest = clean(src / RECEIPT)
    actual = inventory(src)
    if not actual or actual != json.loads(manifest.read_text('utf-8')):
        raise ValueError('Missing, extra or altered file. Preserve the original and inspect both copies.')
    print('PASS', len(actual), 'files.', sum(f[0] for f in actual.values()), 'bytes.')
    print('Compare this receipt SHA-256 independently at both ends:', digest(manifest))
    return actual


def new_directory(dst, size, source=ROOT):
    if dst.resolve().is_relative_to(ROOT) or dst.resolve().is_relative_to(source.resolve()):
        raise ValueError('Use a fresh destination outside the source and G-G.')
    if shutil.disk_usage(dst.parent).free < size + 128 * MIB:
        raise ValueError('Insufficient space for copy and minimum reserve.')
    dst.mkdir()


def sample(dst):
    new_directory(dst, 16 * MIB)
    with (dst / TEST).open('xb') as f:
        for _ in range(16):
            f.write(os.urandom(MIB))
    write_receipt(dst, inventory(dst))
    verify(dst)


def write_receipt(dst, files):
    with (dst / RECEIPT).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(files, f, sort_keys=True, indent=2)


def transfer(src, dst, release=False):
    clean(src)
    if release:
        # Only explicit public deliverables. No globs, hidden files or user-provided paths.
        allowed = (ROOT / '07-INTRANET' / 'public-files.txt').read_text('utf-8').splitlines()
        files = {}
        for key in allowed:
            parts = key.split('/')
            if not all(p and p[0] != '.' and p.isascii() and
                       all(c.isalnum() or c in '._-' for c in p) for p in parts):
                raise ValueError('Unsafe path in public list')
            p = ROOT
            for part in parts:
                p = clean(p / part)
            files[key] = [p.stat().st_size, digest(p)]
    else:
        files = verify(src)
    size = sum(f[0] for f in files.values())
    new_directory(dst, size, src)
    start = time.monotonic()
    count = 0
    for key in sorted(files):
        target = dst / key
        target.parent.mkdir(exist_ok=True, parents=True)
        with clean(src / key).open('rb') as a, target.open('xb') as b:
            for data in iter(lambda: a.read(MIB), b''):
                b.write(data)
                count += len(data)
                elapsed = time.monotonic() - start
                print(f'\r{count:,}/{size:,} bytes · {elapsed:.1f}s · ETA {elapsed*(size-count)/count:.1f}s', end='', flush=True)
    elapsed = time.monotonic() - start
    print(f'\nCopy only: {elapsed:.3f}s, {size / 1e6 / max(elapsed,0.000001):.2f} MB/s. Checking readback.')
    write_receipt(dst, files)
    verify(dst)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    for action in ('sample', 'snapshot', 'copy', 'verify'):
        p = commands.add_parser(action)
        if action in ('copy', 'verify'):
            p.add_argument('source', type=Path)
        if action != 'verify':
            p.add_argument('destination', type=Path)
    args = parser.parse_args()
    if args.action == 'sample':
        sample(args.destination)
    elif args.action == 'snapshot':
        transfer(ROOT, args.destination, True)
    elif args.action == 'copy':
        transfer(args.source, args.destination)
    else:
        verify(args.source)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit('STOP: ' + str(error))
