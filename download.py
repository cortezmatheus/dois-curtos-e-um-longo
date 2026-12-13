"""Fetch selected assets from the v1.0.0 release. No third-party packages required."""

import argparse
import hashlib
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

BASE = "https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/"
ROOT = Path(__file__).resolve().parent


def manifest():
    entries = {}
    for row in (ROOT / "SHA256SUMS").read_text(encoding="utf8").splitlines():
        digest, name = row.split("  ", 1)
        if not re.fullmatch(r"[a-f0-9]{64}", digest) or not re.fullmatch(
            r"[a-zA-Z0-9][a-zA-Z0-9_.-]+", name
        ):
            raise ValueError("Invalid manifest entry")
        if name in entries:
            raise ValueError(f"Repeated file {name}")
        entries[name] = digest
    return entries


def fetch(folder, name, expected):
    path = folder / name
    if path.exists():
        with path.open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != expected:
                raise FileExistsError(
                    f"Preserving modified file {path}. Use --output for a new folder."
                )
        print("Verified", name)
        return
    print("Downloading", name, flush=True)
    tmp = None
    try:
        digest = hashlib.sha256()
        with (
            urlopen(BASE + name, timeout=120) as response,
            NamedTemporaryFile(dir=folder, suffix=".partial", delete=False) as out,
        ):
            tmp = Path(out.name)
            while chunk := response.read(1024 * 1024):
                digest.update(chunk)
                out.write(chunk)
        if digest.hexdigest() != expected:
            raise ValueError(f"Checksum failed for {name}")
        if path.exists():
            raise FileExistsError(path)
        tmp.rename(path)
        print("Verified", name, flush=True)
    finally:
        if tmp is not None and tmp.is_file():
            tmp.unlink()


def main():
    assets = manifest()
    scenes = {n.split("-")[0]: n for n in assets if n.endswith(".blend")}
    choices = dict(scenes)
    choices.update(
        film="two-short-one-long-1080p.mp4",
        edit="edit.zip",
        music="soundtrack.wav",
        frames="frames.zip",
        storyboard="storyboard.zip",
        credits="CREDITS.txt",
    )
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("items", nargs="*", metavar="ID", help=", ".join(choices))
    p.add_argument("--scenes", action="store_true", help="All 13 .blend files (1.68 GB)")
    p.add_argument("--all", action="store_true", help="Entire release (2.33 GB)")
    p.add_argument("--output", type=Path, default=ROOT / "downloads")
    args = p.parse_args()
    if set(args.items) - choices.keys():
        p.error("Choose from " + ", ".join(choices))
    selected = [choices[k] for k in args.items]
    if args.scenes:
        selected.extend(scenes.values())
    if args.all:
        selected = list(assets)
    if not selected:
        p.print_help()
        return
    args.output.mkdir(exist_ok=True, parents=True)
    for name in dict.fromkeys(selected + ["CREDITS.txt"]):
        fetch(args.output, name, assets[name])


if __name__ == "__main__":
    main()
