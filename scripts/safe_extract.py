#!/usr/bin/env python3
"""Extract zip/tar archives, refusing paths that escape the target or touch .git/.github."""
import shutil, subprocess, sys, tarfile, tempfile, zipfile
from pathlib import Path, PurePosixPath

def check(name):
    """Return False for entries to skip; exit on unsafe ones."""
    parts = PurePosixPath(name.replace("\\", "/")).parts
    if not parts:
        return True
    if parts[0] == "/" or ".." in parts or any(p.lower() == ".git" for p in parts):
        sys.exit(f"Refusing unsafe archive entry: {name}")
    if any(p.lower() == ".github" for p in parts):
        print(f"Skipping (not extracted): {name}")
        return False
    return True

def extract_7z(archive, dest):
    listing = subprocess.run(["7z", "l", "-slt", "-ba", "--", archive], check=True,
                             capture_output=True, text=True).stdout
    skip = False
    for line in listing.splitlines():
        if line.startswith("Path = "):
            if not check(line[7:]):
                skip = True
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["7z", "x", "-y", f"-o{tmp}", "--", archive], check=True)
        if any(p.is_symlink() for p in Path(tmp).rglob("*")):
            sys.exit("Refusing archive with links")
        ignore = shutil.ignore_patterns(".github") if skip else None
        shutil.copytree(tmp, dest, dirs_exist_ok=True, ignore=ignore)

def extract(archive, dest):
    if archive.lower().endswith(".7z"):
        extract_7z(archive, dest)
    elif zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as z:
            z.extractall(dest, members=[n for n in z.namelist() if check(n)])
    elif tarfile.is_tarfile(archive):
        with tarfile.open(archive) as t:
            members = [m for m in t.getmembers() if check(m.name)]
            for m in members:
                if not (m.isfile() or m.isdir()):
                    sys.exit(f"Refusing link or special file: {m.name}")
            t.extractall(dest, members=members, filter="data")
    else:
        sys.exit(f"Unsupported archive (zip, tar, tar.gz, tar.bz2, tar.xz, 7z only): {archive}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: safe_extract.py ARCHIVE DEST")
    Path(sys.argv[2]).mkdir(parents=True, exist_ok=True)
    extract(sys.argv[1], sys.argv[2])
