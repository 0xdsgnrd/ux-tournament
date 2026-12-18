"""Lay out the run: where files go, who is on the panel, which sessions run first.

The browser server lets a session save a screenshot only inside its own
output directory or the checkout, never in the run's artifacts. So sessions
save under that output directory, in a folder of this run's own, and the
`collect` node copies them into the artifacts once the testing is over. The
directory is read from the two browser configs, which must agree on it.

Reads  : INPUTS_URL, and under PACK_DIR/.shared: personas.json,
         directions.json, mcp/browser-live.json, mcp/browser-local.json
Writes : the run's screenshot folder, $ARTIFACTS_DIR/prototypes/ (both empty)
Prints : {shots, protos, personas, directions, items}; `items` is one live-site
         session per persona, in panel order
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlparse


def browser_output_dir(shared: Path) -> Path:
    dirs = set()
    for name in ("browser-live.json", "browser-local.json"):
        args = json.loads((shared / "mcp" / name).read_text())["browser"]["args"]
        if "--output-dir" not in args:
            sys.exit(f"{name} sets no --output-dir, so sessions have nowhere to save screenshots")
        dirs.add(args[args.index("--output-dir") + 1])
    if len(dirs) != 1:
        sys.exit(f"the browser configs disagree on --output-dir: {sorted(dirs)}")
    return Path(dirs.pop())


def main() -> None:
    url = os.environ["INPUTS_URL"].strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        sys.exit(f"url must be an http(s) address, got: {url!r}")

    shared = Path(os.environ["PACK_DIR"]) / ".shared"
    personas = json.loads((shared / "personas.json").read_text())
    directions = json.loads((shared / "directions.json").read_text())
    if len(personas) < 2:
        sys.exit("personas.json needs at least two personas; one session is an anecdote")
    if len(directions) < 2:
        sys.exit("directions.json needs at least two directions; one prototype is not a comparison")

    artifacts = Path(os.environ["ARTIFACTS_DIR"])
    run_key = hashlib.sha1(str(artifacts).encode()).hexdigest()[:12]
    shots = browser_output_dir(shared) / run_key
    protos = artifacts / "prototypes"
    shots.mkdir(parents=True, exist_ok=True)
    protos.mkdir(parents=True, exist_ok=True)

    items = [{"slug": f"live-{p['id']}", "url": url, "persona": p} for p in personas]
    print(json.dumps({
        "shots": str(shots),
        "protos": str(protos),
        "personas": personas,
        "directions": directions,
        "items": items,
    }))


if __name__ == "__main__":
    main()
