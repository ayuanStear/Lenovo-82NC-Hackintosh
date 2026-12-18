#!/usr/bin/env python3
"""Complete the Lenovo 82NC EFI with verified upstream inputs."""

import argparse
import hashlib
import io
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import tarfile
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    with path.open("rb") as stream:
        result = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def copy_member(name, install, source, target):
    parts = PurePosixPath(name).parts
    if not parts or parts[0] == "/" or ".." in parts or "\\" in name:
        raise ValueError(f"Unsafe archive member: {name}")
    for destination in install:
        destination = PurePosixPath(destination)
        if destination.name in parts:
            local = parts[parts.index(destination.name) + 1:]
            path = target.joinpath(*destination.parts, *local)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as output:
                shutil.copyfileobj(source, output)
            return True
    return False


def unpack_zip(bundle, install, target):
    nested = []
    extracted = False
    for item in bundle.infolist():
        if item.is_dir() or stat.S_ISLNK(item.external_attr >> 16):
            continue
        if item.filename.lower().endswith(".zip"):
            nested.append(item)
            continue
        with bundle.open(item) as source:
            if copy_member(item.filename, install, source, target):
                extracted = True
    if extracted:
        return True
    for item in nested:
        with zipfile.ZipFile(io.BytesIO(bundle.read(item))) as inner:
            if unpack_zip(inner, install, target):
                return True
    return False


def unpack(archive, install, target):
    if archive.suffix == ".zip":
        with zipfile.ZipFile(archive) as bundle:
            if not unpack_zip(bundle, install, target):
                raise ValueError(f"Missing {install} in {archive.name}")
    elif archive.suffix == ".tgz":
        extracted = False
        with tarfile.open(archive, "r:gz") as bundle:
            for item in bundle:
                if item.isfile():
                    with bundle.extractfile(item) as source:
                        if copy_member(item.name, install, source, target):
                            extracted = True
        if not extracted:
            raise ValueError(f"Missing {install} in {archive.name}")
    else:
        path = target / install[0]
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            raise ValueError(f"Duplicate install path: {path}")
        shutil.copyfile(archive, path)


def complete(cache):
    efi = ROOT / "EFI" / "OC"
    with tempfile.TemporaryDirectory(prefix=".efi-assembly-", dir=ROOT) as tmp:
        temporary = Path(tmp)
        target = temporary / "OC"
        destinations = []
        for line in (ROOT / "UPSTREAM.tsv").read_text().splitlines():
            if not line or line.startswith("#"):
                continue
            checksum, name, url, items = line.split("\t")
            install = items.split(",")
            archive = cache / name if cache else temporary / name
            if not archive.is_file():
                if url == "-":
                    raise ValueError(f"Provide {name} in --archives for the recorded touchpad build.")
                archive = temporary / name
                print(f"Downloading {name}", flush=True)
                subprocess.run(
                    ["curl", "--fail", "--location", "--silent", "--show-error",
                     "--retry", "4", "--retry-all-errors", "--retry-delay", "2",
                     "--max-time", "240", "--output", str(archive), url],
                    check=True,
                )
            if digest(archive) != checksum:
                raise ValueError(f"SHA-256 mismatch: {archive}")
            unpack(archive, install, target)
            destinations.extend(install)

        active_lines = (ROOT / "active-files.sha256").read_text().splitlines()
        for line in active_lines:
            checksum, relative = line.split(maxsplit=1)
            candidate = target / relative
            verified = candidate if candidate.is_file() else efi / relative
            if not verified.is_file() or digest(verified) != checksum:
                raise ValueError(f"Missing or mismatched EFI file: {relative}")

        # Avoid replacing content in an EFI that someone has already customized.
        for relative in destinations:
            source, destination = target / relative, efi / relative
            if not source.exists():
                raise ValueError(f"Missing archive item: {relative}")
            if not destination.exists():
                continue
            files = (p for p in source.rglob("*") if p.is_file()) if source.is_dir() else (source,)
            for item in files:
                installed = destination / item.relative_to(source) if source.is_dir() else destination
                if not installed.is_file() or digest(installed) != digest(item):
                    raise ValueError(f"Existing file differs. Move it aside first: {relative}")
        for relative in destinations:
            destination = efi / relative
            if not destination.exists():
                destination.parent.mkdir(parents=True, exist_ok=True)
                (target / relative).rename(destination)
    print(f"EFI assembled. The {len(active_lines)} recorded active-file SHA-256 values match.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", type=Path, help="Directory with any pre-downloaded archives named as in UPSTREAM.tsv.")
    args = parser.parse_args()
    try:
        complete(args.archives)
    except (OSError, ValueError, subprocess.CalledProcessError, zipfile.BadZipFile, tarfile.TarError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
