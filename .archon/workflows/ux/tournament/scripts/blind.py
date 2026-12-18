"""Hide which prototype is which, and list the re-test sessions.

Each prototype that exists is copied to blind/<letter>/ in an order shuffled
per run, so neither a path nor a position tells a persona which direction it
is looking at. The key goes to blind-key.json, outside the folders a session
opens.

Reads  : INPUTS_PLAN (the plan node's output), INPUTS_DESIGNS (the design
         fan-out's results, in direction order)
Writes : $ARTIFACTS_DIR/blind/<letter>/, $ARTIFACTS_DIR/blind-key.json
Prints : {key: {letter: direction id}, missing: [direction id], items}; `items`
         is one session per letter per persona
"""

from __future__ import annotations

import json
import os
import random
import shutil
import sys
from pathlib import Path


def main() -> None:
    plan = json.loads(os.environ["INPUTS_PLAN"])
    designs = json.loads(os.environ["INPUTS_DESIGNS"])
    artifacts = Path(os.environ["ARTIFACTS_DIR"])
    protos = Path(plan["protos"])

    built, missing = [], []
    for direction, result in zip(plan["directions"], designs, strict=True):
        failed = isinstance(result, dict) and result.get("archon_failed") is True
        entry = protos / direction["id"] / "index.html"
        (missing if failed or not entry.is_file() else built).append(direction["id"])

    if len(built) < 2:
        sys.exit(f"only {len(built)} prototype(s) were built (missing: {', '.join(missing) or 'none'}); "
                 "a blind comparison needs at least two")

    # Seeded by the run's own directory: stable across a resume, different per run.
    random.Random(str(artifacts)).shuffle(built)
    blind = artifacts / "blind"
    key = {}
    for letter, direction_id in zip("ABCDEFGH", built):
        target = blind / letter
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(protos / direction_id, target)
        key[letter] = direction_id
    (artifacts / "blind-key.json").write_text(json.dumps(key, indent=2) + "\n")

    items = [
        {"slug": f"{letter}-{p['id']}", "url": (blind / letter / "index.html").as_uri(), "persona": p}
        for letter in key
        for p in plan["personas"]
    ]
    print(json.dumps({"key": key, "missing": missing, "items": items}))


if __name__ == "__main__":
    main()
