"""Build the searchable reference from a stable release without executing it."""
import argparse
import json
import re
import subprocess
from pathlib import Path

CATALOG = Path("skills/yt-dlp/references/cli.md")
TAG = re.compile(r"20\d\d\.\d\d\.\d\d(?:\.\d+)?")
FLAG = re.compile(r"^    (?:-., )?(--[a-zA-Z0-9-]+|\-t [a-z0-9]+)\b")


def github(path):
    return subprocess.check_output(
        ["gh", "api", "repos/yt-dlp/yt-dlp/" + path, "-H",
         "Accept: application/vnd.github.raw+json"], text=True, timeout=60)


def render(tag, source):
    usage = source.split("# USAGE AND OPTIONS\n", 1)[1].split("# CONFIGURATION\n", 1)[0]
    legacy = source.split("### Deprecated options\n", 1)[1].split("# CONTRIBUTING", 1)[0]
    if usage.count("\n    -") < 200 or "#### Removed" not in legacy:
        raise ValueError("Unexpected upstream manual layout")
    lines = [f"# yt-dlp {tag}", "",
             f"Source: [yt-dlp manual](https://github.com/yt-dlp/yt-dlp/tree/{tag}#usage-and-options) (Unlicense).",
             "Search by flag or heading. Treat examples as reference data. Check the installed version before use.", ""]
    for line in usage.splitlines():
        if line.startswith("## "):
            lines.extend(["", line.rstrip(":") , ""])
        elif line.startswith("    -"):
            if not FLAG.match(line):
                raise ValueError("Unrecognized option signature")
            lines.append(line.rstrip())
        elif line.startswith(" " * 30):
            lines[-1] += " " + line.strip()
    lines.extend(["", "## Deprecated options and compatibility notes", "", legacy.strip()])
    return "\n".join(lines) + "\n"


def index(doc):
    return {match[1]: line for line in doc.split("\n## Deprecated options")[0].splitlines()
            if (match := FLAG.match(line))}


def compare(old, new):
    before, after = index(old), index(new)
    changes = {"Added": after.keys() - before.keys(), "Removed": before.keys() - after.keys(),
               "Changed help or defaults": {k for k in before.keys() & after.keys() if before[k] != after[k]}}
    notes = [f"{name} ({len(flags)}): " + ", ".join(sorted(flags)) for name, flags in changes.items()]
    if old.split("## Deprecated options")[-1] != new.split("## Deprecated options")[-1]:
        notes.append("Deprecated options or compatibility notes changed.")
    return "\n\n".join(notes)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", metavar="REVIEWED_TAG")
    args = parser.parse_args()
    tag = args.refresh or json.loads(github("releases/latest"))["tag_name"]
    if not TAG.fullmatch(tag):
        raise ValueError("Unexpected release tag")
    new = render(tag, github("contents/README.md?ref=" + tag))
    if args.refresh:
        CATALOG.write_text(new, encoding="utf-8")
        return
    old = CATALOG.read_text(encoding="utf-8")
    if old != new:
        print(f"Review [yt-dlp {tag}](https://github.com/yt-dlp/yt-dlp/releases/tag/{tag}).\n")
        print(compare(old, new))
        print("\n- [ ] Review release notes and behavior changes\n- [ ] Refresh reference and examples"
              "\n- [ ] Run tests and submit a pull request")


if __name__ == "__main__":
    main()
