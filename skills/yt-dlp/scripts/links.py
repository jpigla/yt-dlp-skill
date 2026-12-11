"""List HTTP(S) candidates without resolving or fetching them."""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit


def candidates(text):
    seen = set()
    for url in re.findall(r"""(?i)\bhttps?://[^\s<>"'\x00-\x1f]+""", text):
        url = url.rstrip(".,;!")
        while url.endswith(")") and url.count(")") > url.count("("):
            url = url[:-1]
        try:
            parts = urlsplit(url)
            if not parts.hostname or parts.username is not None or "\\" in url:
                continue
            _ = parts.port
        except ValueError:
            continue
        if url not in seen:
            seen.add(url)
            yield url


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path)
    args = parser.parse_args()
    text = args.file.read_text(encoding="utf-8") if args.file else sys.stdin.read()
    print(json.dumps(list(candidates(text))))
