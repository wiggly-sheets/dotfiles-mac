#!/usr/bin/env python3
"""Group loose album folders under <root>/<Band>/<album folder>.

Reads tags with mediainfo, never rewrites tags or renames album folders.
Dry run by default; pass --apply to move.

shortcut: one band per album folder. Split releases and multi-artist folders
are reported, not moved; handle those by hand.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

AUDIO = {".mp3", ".wma", ".flac", ".m4a", ".ogg", ".opus", ".aac", ".wav", ".aiff", ".ape", ".wv"}
BATCH = 200


def read_tags(files):
    """Yield (path, band) using mediainfo, AlbumArtist first."""
    for start in range(0, len(files), BATCH):
        chunk = [str(f) for f in files[start:start + BATCH]]
        out = subprocess.run(
            ["mediainfo", "--File_TestContinuousFileNames=0", "--Output=JSON", *chunk],
            capture_output=True, text=True, check=True).stdout
        data = json.loads(out)
        entries = data if isinstance(data, list) else [data]
        for path, entry in zip(chunk, entries):
            media = entry.get("media") or {}
            tracks = media.get("track") or []
            track = tracks[0] if tracks else {}
            band = track.get("Album/Performer") or track.get("Performer") or ""
            yield Path(path), band.strip()


def band_name(raw):
    """Return (name, None) or (None, reason)."""
    if not raw:
        return None, "no band tag"
    parts = [p.strip() for p in raw.split("/") if p.strip()]
    if len(parts) > 1 and len({p.lower() for p in parts}) > 1:
        return None, "multiple artists: " + " / ".join(parts)
    return (parts[0] if parts else raw.strip()), None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        sys.exit(f"not a directory: {root}")

    loose = [p for p in root.iterdir() if p.is_file() and p.suffix.lower() in AUDIO]
    folders = [d for d in root.iterdir() if d.is_dir() and not d.name.startswith(".")]

    canonical = {}      # lower band -> first spelling seen
    plan, skipped = [], []

    for folder in sorted(folders):
        files = [p for p in folder.rglob("*") if p.suffix.lower() in AUDIO]
        if not files:
            skipped.append((folder.name, "no audio files"))
            continue
        bands, reason = set(), None
        for _, raw in read_tags(files):
            name, why = band_name(raw)
            if why:
                reason = why
                break
            bands.add(name.lower())
            canonical.setdefault(name.lower(), name)
        if reason:
            skipped.append((folder.name, reason))
            continue
        if len(bands) != 1:
            skipped.append((folder.name, "tracks disagree on band"))
            continue
        band = canonical[bands.pop()]
        if folder.name.lower() == band.lower():
            skipped.append((folder.name, "folder name equals band name"))
            continue
        target = root / band / folder.name
        if target.exists():
            skipped.append((folder.name, f"target exists: {band}/{folder.name}"))
            continue
        plan.append((folder, target))

    for src, dst in plan:
        verb = "move" if args.apply else "would move"
        print(f"{verb}: {src.name} -> {dst.parent.name}/{dst.name}")
        if args.apply:
            dst.parent.mkdir(parents=True, exist_ok=True)
            src.rename(dst)
    for name, why in skipped:
        print(f"skip: {name} ({why})")
    for f in loose:
        print(f"skip loose file: {f.name}")

    print(f"\n{len(plan)} album folders {'moved' if args.apply else 'to move'}, "
          f"{len(skipped)} skipped, {len(loose)} loose files left alone")
    if not args.apply and plan:
        print("dry run: rerun with --apply to move")


if __name__ == "__main__":
    main()
