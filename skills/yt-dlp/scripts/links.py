"""Discover links offline, export them privately or inspect one selected item."""
import argparse
import json
import math
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit


def candidates(text):
    seen = set()
    for match in re.finditer(r"""(?i)\bhttps?://[^\s<>"'\x00-\x1f]+""", text):
        url = match[0]
        # Standalone URL lines may end in signed punctuation. Only trim prose.
        if (match.start() and text[match.start()-1] not in "\r\n") or (
                match.end() < len(text) and text[match.end()] not in "\r\n"):
            url = url.rstrip(".,;!")
            excess = url.count(")") - url.count("(")
            if excess > 0:
                url = url[:len(url) - min(excess, len(url) - len(url.rstrip(")")))]
        try:
            parts = urlsplit(url)
            if not parts.hostname or "%" in parts.netloc or parts.username is not None or "\\" in url:
                continue
            if any(unicodedata.category(c).startswith("C") for c in url):
                continue
            host = parts.hostname.encode("idna").decode("ascii")
            if not re.fullmatch(r"[a-zA-Z0-9._:-]+", host):
                continue
            _ = parts.port
        except ValueError:
            continue
        if url not in seen:
            seen.add(url)
            yield url


def preview(url):
    # Paths, query strings and fragments can all carry bearer credentials.
    parts = urlsplit(url)
    host = parts.hostname.encode("idna").decode("ascii")
    authority = f"[{host}]" if ":" in host else host
    if parts.port is not None:
        authority += f":{parts.port}"
    return f"{parts.scheme}://{authority}/" + ("..." if parts.path or parts.query or parts.fragment else "")


def export_private(path, urls):
    # On Windows the containing directory's ACL controls access.
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as out:
        for url in urls:
            out.write(url + "\n")


FIELDS = ("duration", "width", "height", "fps", "filesize", "is_live", "playlist_index")


def summary(item):
    if not isinstance(item, dict):
        raise ValueError
    result = {}
    for key in FIELDS:
        value = item.get(key)
        if key == "is_live":
            if type(value) is bool:
                result[key] = value
        elif type(value) in (int, float) and 0 <= value <= 2**53 and math.isfinite(value):
            result[key] = value
    return result


def inspect_url(url):
    # A single validated input line goes to stdin, never argv. No pass-through flags.
    command = ["yt-dlp", "--ignore-config", "--no-plugin-dirs", "--no-remote-components",
               "--no-cache-dir", "--no-update", "--no-playlist", "-I", "1",
               "--simulate", "--quiet", "--print", "%(.{" + ",".join(FIELDS) + "})j",
               "--batch-file", "-"]
    result = subprocess.run(command, input=(url + "\n").encode(), stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, timeout=60, check=True)
    return summary(json.loads(result.stdout))


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "Invalid arguments. See --help.\n")


def main():
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--file", type=Path, help="Read selected UTF-8 input instead of stdin")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--export", type=Path, help="Save complete links to a new private batch file")
    modes.add_argument("--inspect", type=int, metavar="N", help="Fetch item N (1-based) and print numeric facts")
    modes.add_argument("--metadata", action="store_true", help="Filter one local JSON object without fetching")
    args = parser.parse_args()
    try:
        text = args.file.read_text(encoding="utf-8") if args.file else sys.stdin.read()
        if args.metadata:
            output = summary(json.loads(text))
        else:
            urls = list(candidates(text))
            if args.export:
                export_private(args.export, urls)
                output = {"exported": len(urls)}
            elif args.inspect is not None:
                if not 1 <= args.inspect <= len(urls):
                    raise ValueError
                output = inspect_url(urls[args.inspect - 1])
            else:
                output = [preview(url) for url in urls]
        print(json.dumps(output, allow_nan=False))
    except (OSError, ValueError, RecursionError, subprocess.SubprocessError):
        parser.exit(1, "Operation failed. Check input, permissions, destination and yt-dlp locally.\n")


if __name__ == "__main__":
    main()
