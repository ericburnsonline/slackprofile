#!/usr/bin/env python3
"""
SlackProfile - Slackware Package Inventory and Tagfile Manager

Recover, generate, and incrementally refine Slackware installation
tagfiles using package inventories from existing systems.

Features:
- Capture installed package inventories
- Generate custom installation tagfiles
- Incrementally merge inventories from multiple systems
- Detect likely full installations
- Preview proposed package selection changes
- Approve all or individual package additions
- Report packages outside the official distribution
- Back up previous profiles
- Maintain merge history

Requirements:
- Python 3.6 or newer
- No external Python dependencies
- No root privileges required
- No internet connection required

License: MIT
"""

import argparse
import datetime
import json
import re
import shutil
import socket
import sys
import tempfile
from pathlib import Path

VERSION = "0.1.0"

TAG = re.compile(
    r"^\s*([^:#\s]+)\s*:\s*(ADD|SKP|REC|OPT)\s*(?:#.*)?$"
)

META = ".slackprofile.json"


def now():
    """Return a UTC timestamp suitable for filenames."""
    return datetime.datetime.utcnow().strftime(
        "%Y%m%dT%H%M%S%fZ"
    )


def capture():
    """Capture the running Slackware system's package inventory."""

    directories = (
        Path("/var/lib/pkgtools/packages"),
        Path("/var/log/packages"),
    )

    for directory in directories:
        if directory.is_dir():
            packages = sorted(
                p.name
                for p in directory.iterdir()
                if p.is_file()
            )

            if packages:
                return {
                    "host": socket.gethostname(),
                    "release": Path(
                        "/etc/slackware-version"
                    ).read_text().strip(),
                    "captured": now(),
                    "packages": packages,
                }

    raise ValueError(
        "No installed Slackware package records found."
    )


def package_name(record):
    """Remove version, architecture and build suffix."""

    if not isinstance(record, str):
        raise ValueError("Invalid package record.")

    parts = record.rsplit("-", 3)

    if len(parts) != 4 or not all(parts) or "/" in record:
        raise ValueError(
            "Invalid package record: " + record
        )

    return parts[0]


def read_tags(root):
    """Read package selections from a Slackware tagfile tree."""

    files = sorted(root.glob("*/tagfile"))

    if not files:
        raise ValueError(
            "No series/tagfile files found in " + str(root)
        )

    entries = {}
    texts = {}

    for file in files:
        series = file.parent.name
        lines = file.read_text().splitlines()
        texts[series] = lines

        for i, line in enumerate(lines):

            if not line.strip():
                continue

            if line.lstrip().startswith("#"):
                continue

            match = TAG.fullmatch(line)

            if not match:
                raise ValueError(
                    "Unrecognized tag entry {}:{}: {}".format(
                        file, i + 1, line
                    )
                )

            key = (series, match[1])

            if key in entries:
                raise ValueError(
                    "Duplicate tag entry: {}".format(key)
                )

            entries[key] = (match[2], i)

    if not entries:
        raise ValueError("Empty tag catalog.")

    return entries, texts


def yes(question):
    """Prompt for confirmation, defaulting to No."""

    return input(
        question + " [y/N] "
    ).strip().lower() in ("y", "yes")


def inside(a, b):
    """Determine whether one path is contained within another."""

    return a == b or b in a.parents


def write_text(path, content):
    """Write text using Unix line endings on all platforms."""

    with path.open("w", encoding="utf-8", newline="\n") as out:
        out.write(content)


def merge(args):
    """Review and merge an inventory into master tagfiles."""

    src = args.source.resolve()
    dst = args.profile.resolve()

    # Protect the original distribution tree.

    if inside(src, dst) or inside(dst, src):
        raise ValueError(
            "Source and profile directories must not overlap."
        )

    catalog, templates = read_tags(src)

    # Load a saved inventory or capture the running system.

    if args.inventory:
        inv = json.loads(args.inventory.read_text())
    else:
        inv = capture()

    release = inv["release"]

    if (
        not isinstance(release, str)
        or not release.strip()
        or not inv["packages"]
    ):
        raise ValueError(
            "Inventory missing release or package records."
        )

    installed = {
        package_name(p)
        for p in inv["packages"]
    }

    official = {
        p for _, p in catalog
    }

    matched = installed & official

    if not matched:
        raise ValueError(
            "No packages match the catalog. "
            "Check inventory and release."
        )

    exists = dst.exists()

    # Load an existing profile or create a new one in memory.

    if exists:

        profile, lines = read_tags(dst)

        if set(profile) != set(catalog):
            raise ValueError(
                "Profile and source catalog differ. "
                "Use a matching release/catalog."
            )

        if any(
            tag not in ("ADD", "SKP")
            for tag, _ in profile.values()
        ):
            raise ValueError(
                "Existing profile must contain "
                "only ADD/SKP entries."
            )

        metadata = dst / META

        if metadata.exists():
            history = json.loads(metadata.read_text())
        else:
            history = {
                "release": release,
                "history": [],
            }

        if history["release"] != release:
            raise ValueError(
                "Release mismatch: profile {} vs inventory {}".format(
                    history["release"], release
                )
            )

    else:

        profile = {
            k: ("SKP", v[1])
            for k, v in catalog.items()
        }

        lines = {
            s: list(v)
            for s, v in templates.items()
        }

        history = {
            "release": release,
            "history": [],
        }

    # Calculate package coverage.

    coverage = 100 * len(matched) / len(official)

    print()
    print("=" * 60)
    print("SlackProfile " + VERSION)
    print("=" * 60)

    print("Hostname:           " + inv["host"])
    print("Slackware release:  " + release)
    print("Catalog packages:   " + str(len(official)))
    print("Installed matches:  " + str(len(matched)))
    print("Package coverage:   {:.1f}%".format(coverage))
    print(
        "Unmatched packages: "
        + str(len(installed - official))
    )

    # Report coverage by package series.

    print("\nCoverage by package series:")

    for series in sorted(templates):

        names = {
            p for s, p in catalog
            if s == series
        }

        if names:

            count = len(names & installed)

            print(
                "  {:6} {:4}/{:<4} {:6.1f}%".format(
                    series,
                    count,
                    len(names),
                    100 * count / len(names),
                )
            )

    # Report installed packages outside the source catalog.

    if installed - official:

        print(
            "\nInstalled packages absent from source catalog:"
        )

        for record in sorted(inv["packages"]):

            if package_name(record) not in official:
                print("  " + record)

    # Detect potentially full installations.

    if coverage >= args.full_threshold:

        if coverage == 100:
            warning = "All catalog packages installed"
        else:
            warning = "Likely full installation"

        print("\nWARNING: " + warning)

        print(
            "This inventory may add unwanted packages "
            "to your master profile."
        )

        if not yes(
            "Continue to review this inventory anyway?"
        ):
            print("No changes made.")
            return

    elif coverage >= 90:

        print(
            "\nWARNING: High package coverage. "
            "Review carefully."
        )

    if not exists:

        print(
            "\nNo existing profile. "
            "Starting from an all-SKP template."
        )

    # Identify proposed additions.
    # Existing ADD entries are never automatically removed.

    candidates = sorted(
        k for k, (tag, _) in profile.items()
        if tag == "SKP" and k[1] in installed
    )

    retained = sum(
        tag == "ADD" and k[1] not in installed
        for k, (tag, _) in profile.items()
    )

    print()
    print("=" * 60)
    print("PROPOSED CHANGES")
    print("=" * 60)

    for series, package in candidates:

        print(
            "  {}/{}: SKP -> ADD".format(
                series, package
            )
        )

    print()

    print(
        "Proposed additions: " + str(len(candidates))
    )

    print("Proposed removals:  0")

    print(
        "Existing ADD entries retained: "
        + str(retained)
    )

    if not candidates:

        print("\nNo changes needed.")
        return

    # Obtain user approval.

    print()
    print("[A] Accept all proposed additions")
    print("[R] Review additions individually")
    print("[Q] Quit without changes")

    choice = input(
        "\nSelection [Q]: "
    ).strip().lower()

    if choice == "a":

        selected = candidates

    elif choice == "r":

        selected = [
            k for k in candidates
            if yes("Add {}/{}?".format(*k))
        ]

    else:

        print("No changes made.")
        return

    if not selected:

        print("No changes selected.")
        return

    additions = set(selected)

    # Warn about packages marked ADD in the official tagfiles.

    missing_base = sorted(
        k for k, (tag, _) in catalog.items()
        if tag == "ADD"
        and profile[k][0] != "ADD"
        and k not in additions
    )

    if missing_base:

        print()
        print("=" * 60)
        print("DEFAULT ADD PACKAGE WARNING")
        print("=" * 60)

        print(
            "The following packages are marked ADD "
            "in the official Slackware tagfiles but "
            "will remain SKP in your profile."
        )

        for series, package in missing_base:

            print(
                "  {}/{}".format(series, package)
            )

        print(
            "\nReview these before using the profile "
            "for a new installation."
        )

    # Final confirmation before modifying files.

    print()
    print("Selected additions: " + str(len(selected)))
    print("Destination: " + str(dst))

    if not yes("Write tagfiles now?"):

        print("No changes made.")
        return

    # Prepare the updated profile in a staging directory.

    dst.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    stage = Path(
        tempfile.mkdtemp(
            prefix="." + dst.name + "-stage-",
            dir=str(dst.parent),
        )
    )

    backup = None

    try:

        if exists:

            shutil.copytree(
                str(dst),
                str(stage / "copy")
            )

            work = stage / "copy"

        else:

            work = stage / "new"
            work.mkdir()

        # Update approved package selections.

        for key, (tag, index) in profile.items():

            series, package = key

            if key in additions:

                lines[series][index] = package + ":ADD"

            elif not exists:

                lines[series][index] = package + ":SKP"

        # Write native Slackware tagfiles.

        for series, content in lines.items():

            out = work / series / "tagfile"

            out.parent.mkdir(exist_ok=True)

            write_text(
                out,
                "\n".join(content) + "\n"
            )

        # Record merge history.

        history["history"].append({

            "host": inv["host"],
            "captured": inv.get("captured"),
            "merged": now(),
            "coverage": coverage,

            "added": [
                "/".join(k)
                for k in selected
            ],

        })

        write_text(
            work / META,
            json.dumps(history, indent=2) + "\n"
        )

        # Preserve the previous profile before replacing it.

        if exists:

            backup = dst.with_name(
                dst.name + ".backup-" + now()
            )

            dst.rename(backup)

        try:

            work.rename(dst)

        except BaseException:

            # Attempt to restore the previous profile.

            if backup is not None and not dst.exists():
                backup.rename(dst)

            raise

    finally:

        shutil.rmtree(stage)

    print()
    print("=" * 60)
    print("MERGE COMPLETE")
    print("=" * 60)

    print(
        "Packages added: " + str(len(selected))
    )

    print("Profile: " + str(dst))

    if backup:
        print("Backup:  " + str(backup))


def main():
    """Process command-line arguments."""

    parser = argparse.ArgumentParser(
        description=__doc__
    )

    parser.add_argument(
        "--version",
        action="version",
        version=VERSION
    )

    sub = parser.add_subparsers(
        dest="command"
    )

    # Capture command.

    cap = sub.add_parser(
        "capture",
        help="Capture live package inventory to JSON"
    )

    cap.add_argument(
        "output",
        type=Path
    )

    # Merge command.

    m = sub.add_parser(
        "merge",
        help="Review and merge inventory into a profile"
    )

    m.add_argument(
        "--source",
        type=Path,
        required=True,
        help="Matching Slackware package-series directory"
    )

    m.add_argument(
        "--profile",
        type=Path,
        required=True,
        help="Writable master tagfile directory"
    )

    m.add_argument(
        "--inventory",
        type=Path,
        help="Saved JSON; omit to capture live system"
    )

    m.add_argument(
        "--full-threshold",
        type=float,
        default=95,
        help="Full installation warning threshold (default: 95)"
    )

    args = parser.parse_args()

    try:

        if args.command == "capture":

            inv = capture()

            # Refuse to overwrite existing inventory files.

            with args.output.open(
                "x", encoding="utf-8"
            ) as out:

                json.dump(inv, out, indent=2)
                out.write("\n")

            print()
            print("Hostname: " + inv["host"])
            print("Release:  " + inv["release"])

            print(
                "Captured {} package records.".format(
                    len(inv["packages"])
                )
            )

            print(
                "Inventory: " + str(args.output)
            )

        elif args.command == "merge":

            if not 0 < args.full_threshold <= 100:

                raise ValueError(
                    "Threshold must be greater than 0 "
                    "and at most 100."
                )

            merge(args)

        else:

            parser.print_help()

    except (ValueError, OSError, KeyError, TypeError) as err:

        print(
            "ERROR: {}".format(err),
            file=sys.stderr
        )

        return 1

    except (EOFError, KeyboardInterrupt):

        print("\nCancelled.", file=sys.stderr)

        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
