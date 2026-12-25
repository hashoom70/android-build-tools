#!/usr/bin/env python3
"""Extract zip/tar archives, refusing paths that escape the target or touch .git/.github."""
import sys, tarfile, zipfile
from pathlib import Path, PurePosixPath

def check(name):
    parts = PurePosixPath(name.replace("\\", "/")).parts
    if not parts:
        return
    if parts[0] == "/" or ".." in parts or any(p.lower() in (".git", ".github") for p in parts):
        sys.exit(f"Refusing unsafe archive entry: {name}")

def extract(archive, dest):
    if zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as z:
            for n in z.namelist():
                check(n)
            z.extractall(dest)
    elif tarfile.is_tarfile(archive):
        with tarfile.open(archive) as t:
            for m in t.getmembers():
                check(m.name)
                if not (m.isfile() or m.isdir()):
                    sys.exit(f"Refusing link or special file: {m.name}")
            t.extractall(dest, filter="data")
    else:
        sys.exit(f"Unsupported archive (zip, tar, tar.gz, tar.bz2, tar.xz only): {archive}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: safe_extract.py ARCHIVE DEST")
    Path(sys.argv[2]).mkdir(parents=True, exist_ok=True)
    extract(sys.argv[1], sys.argv[2])
