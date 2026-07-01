#!/usr/bin/env python3
"""
file_ops.py — rename, move, and archive files in bulk with a dry-run.
"""
import argparse, os, shutil, sys, datetime
from pathlib import Path

def iter_files(root):
    for p in Path(root).rglob("*"):
        if p.is_file():
            yield p

def format_new_name(p: Path, pattern: str) -> str:
    stat = p.stat()
    mtime = datetime.datetime.fromtimestamp(stat.st_mtime)
    d = {
        "name": p.name,
        "stem": p.stem,
        "suffix": p.suffix,
        "parent": str(p.parent),
        "mtime": mtime,
        "size": stat.st_size,
    }
    return pattern.format(**d)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, help="Directory to process")
    ap.add_argument("--action", required=True, choices=["rename","move","archive"])
    ap.add_argument("--pattern", help="New name pattern for rename, e.g. '{stem}_{mtime:%Y%m%d}{suffix}'")
    ap.add_argument("--by-ext", help="For move: mapping like '.jpg=.images,.png=.images,.pdf=.docs'")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--zip", help="For archive: output zip name")
    args = ap.parse_args()

    root = Path(args.dir)
    if not root.exists():
        print(f"Missing dir: {root}", file=sys.stderr); sys.exit(1)

    if args.action == "rename":
        if not args.pattern:
            print("--pattern required for rename", file=sys.stderr); sys.exit(1)
        for p in iter_files(root):
            new_name = format_new_name(p, args.pattern)
            target = p.with_name(new_name)
            print(f"{p.name} -> {target.name}")
            if not args.dry_run:
                p.rename(target)

    elif args.action == "move":
        if not args.by-ext:
            print("--by-ext required for move", file=sys.stderr); sys.exit(1)
        mapping = {}
        for pair in args.by_ext.split(","):
            ext, folder = pair.split("=")
            mapping[ext.strip()] = folder.strip()
        for p in iter_files(root):
            dest_folder = mapping.get(p.suffix.lower())
            if dest_folder:
                d = root / dest_folder
                d.mkdir(parents=True, exist_ok=True)
                target = d / p.name
                print(f"{p} -> {target}")
                if not args.dry_run:
                    shutil.move(str(p), str(target))

    elif args.action == "archive":
        zip_name = args.zip or f"{root.name}_{datetime.datetime.now().strftime('%Y%m%d')}.zip"
        print(f"Archiving {root} -> {zip_name}")
        if not args.dry_run:
            shutil.make_archive(zip_name.replace(".zip",""), 'zip', root)
        print("Done.")
    else:
        print("Unknown action", file=sys.stderr)

if __name__ == "__main__":
    main()
