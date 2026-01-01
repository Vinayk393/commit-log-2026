#!/usr/bin/env python3
"""Create an isolated repository of explicitly generated activity commits."""

import argparse
import json
import subprocess
from datetime import datetime
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--count", type=int, default=1001)
    parser.add_argument("--spread-year", type=int, help="Spread synthetic dates from January 1 through today")
    args = parser.parse_args()
    if args.count < 1:
        parser.error("--count must be positive")
    now = datetime.now().astimezone()
    if args.spread_year is not None and args.spread_year != now.year:
        parser.error("--spread-year must be the current year")
    directory = args.directory.resolve()
    directory.mkdir(parents=True, exist_ok=True)
    if any(directory.iterdir()):
        parser.error("Destination must be empty; existing repositories are never modified")

    def git(*arguments):
        return subprocess.check_output(
            ["git", "-C", str(directory), *arguments], text=True,
            stderr=subprocess.STDOUT,
        ).strip()

    git("init", "-b", "main")
    git("config", "user.name", "Vinay Krishna")
    git("config", "user.email", "147259262+Vinayk393@users.noreply.github.com")
    git("config", "commit.gpgsign", "false")
    (directory / "README.md").write_text(
        "# Generated commit log\n\n"
        "This repository contains synthetic activity commits generated at the owner's request.\n"
        "These commits are a Git activity experiment and do not represent software development work.\n"
        + (f"Commit dates are deliberately backdated and distributed across {args.spread_year} through the generation date.\n"
         if args.spread_year else "All commits use their actual creation date; no dates are backdated.\n"),
        encoding="utf-8",
    )
    (directory / "generate_commits.py").write_text(
        Path(__file__).read_text(encoding="utf-8"), encoding="utf-8"
    )
    stream = bytearray()
    def data(value):
        raw = value.encode("utf-8")
        stream.extend(f"data {len(raw)}\n".encode() + raw + b"\n")

    start = now.replace(month=1, day=1, hour=12, minute=0, second=0, microsecond=0)
    for number in range(1, args.count + 1):
        timestamp = (start + (now - start) * ((number - 1) / max(args.count - 1, 1))
                     if args.spread_year else datetime.now().astimezone())
        activity = json.dumps({
                "generated": True,
                "sequence": number,
                "synthetic_commit_date": timestamp.isoformat(),
                "generated_at": now.isoformat(),
            }, indent=2) + "\n"
        identity = f"Vinay Krishna <147259262+Vinayk393@users.noreply.github.com> {int(timestamp.timestamp())} {timestamp.strftime('%z')}"
        stream.extend(f"commit refs/heads/main\nauthor {identity}\ncommitter {identity}\n".encode())
        data(f"Generated activity {number:04d}/{args.count}\n")
        if number == 1:
            for filename in ("README.md", "generate_commits.py"):
                stream.extend(f"M 100644 inline {filename}\n".encode())
                data((directory / filename).read_text(encoding="utf-8"))
        stream.extend(b"M 100644 inline activity.json\n")
        data(activity)
        stream.extend(b"\n")
        if number % 100 == 0 or number == args.count:
            print(f"Created {number}/{args.count} commits", flush=True)
    subprocess.run(["git", "-C", str(directory), "fast-import", "--quiet"],
                   input=bytes(stream), check=True)
    git("reset", "--hard", "HEAD")
    total = int(git("rev-list", "--count", "HEAD"))
    if total != args.count or git("status", "--porcelain"):
        raise RuntimeError("Repository verification failed")
    print(json.dumps({"directory": str(directory), "commits": total,
                      "head": git("rev-parse", "HEAD")}, indent=2))


if __name__ == "__main__":
    main()
