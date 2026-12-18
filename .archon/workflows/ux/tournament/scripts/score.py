"""Score the live site and each prototype on the same panel, and un-blind.

Counting only: completions, steps and friction by severity, per version. The
recommendation is the rule written in `recommend`, not a judgement.

Reads  : INPUTS_PLAN, INPUTS_BASELINE (live sessions, in plan.items order),
         INPUTS_BLIND (the blind node's output), INPUTS_RETEST (prototype
         sessions, in blind.items order)
Writes : $ARTIFACTS_DIR/scoreboard.json, $ARTIFACTS_DIR/scoreboard.md
Prints : {report, options, recommendation} for the `pick` wait
"""

from __future__ import annotations

import json
import os
from pathlib import Path

LIVE = "live"


def tally(sessions: list[dict]) -> dict:
    ran = [s for s in sessions if s["result"] is not None]
    done = [s for s in ran if s["result"]["completed"]]
    friction = [f for s in ran for f in s["result"]["friction"]]
    return {
        "ran": len(ran),
        "not_run": len(sessions) - len(ran),
        "completed": len(done),
        "mean_steps": round(sum(s["result"]["steps"] for s in done) / len(done), 1) if done else None,
        "high": sum(f["severity"] == "high" for f in friction),
        "medium": sum(f["severity"] == "medium" for f in friction),
        "low": sum(f["severity"] == "low" for f in friction),
    }


def rank(t: dict) -> tuple:
    """Best first: more completions, then fewer blocking problems, then fewer steps."""
    return (-t["completed"], t["high"], t["mean_steps"] if t["mean_steps"] is not None else float("inf"))


def line(t: dict) -> str:
    steps = "no completions" if t["mean_steps"] is None else f"{t['mean_steps']} steps on average"
    text = f"{t['completed']} of {t['ran']} completed, {steps}, {t['high']} blocking and {t['medium']} medium problems"
    return text + (f" ({t['not_run']} session(s) did not run)" if t["not_run"] else "")


def recommend(tallies: dict[str, dict], names: dict[str, str]) -> dict:
    live = tallies[LIVE]
    ordered = sorted((v for v in tallies if v != LIVE), key=lambda v: rank(tallies[v]))
    best = ordered[0]
    if rank(tallies[best]) >= rank(live):
        return {"option": "none", "confidence": "low",
                "why": f"No prototype beat the live site on this panel. Best was {names[best]}: {line(tallies[best])}. Live site: {line(live)}."}
    lead = tallies[best]["completed"] - max(tallies[v]["completed"] for v in [LIVE, *ordered[1:]])
    return {"option": best, "confidence": "medium" if lead >= 2 else "low",
            "why": f"{names[best]}: {line(tallies[best])}. Live site: {line(live)}. "
                   "A panel this small ranks versions; it does not measure them."}


def main() -> None:
    plan = json.loads(os.environ["INPUTS_PLAN"])
    blind = json.loads(os.environ["INPUTS_BLIND"])
    baseline = json.loads(os.environ["INPUTS_BASELINE"])
    retest = json.loads(os.environ["INPUTS_RETEST"])
    names = {d["id"]: d["name"] for d in plan["directions"]}

    def sessions(items: list[dict], results: list, version_of) -> list[dict]:
        out = []
        for item, result in zip(items, results, strict=True):
            failed = isinstance(result, dict) and result.get("archon_failed") is True
            out.append({"version": version_of(item), "persona": item["persona"]["id"], "slug": item["slug"],
                        "result": None if failed else result})
        return out

    every = sessions(plan["items"], baseline, lambda _: LIVE)
    every += sessions(blind["items"], retest, lambda item: blind["key"][item["slug"].split("-", 1)[0]])

    versions = [LIVE, *blind["key"].values()]
    tallies = {v: tally([s for s in every if s["version"] == v]) for v in versions}
    recommendation = recommend(tallies, names)

    rows = ["| Version | Completed | Avg steps | Blocking | Medium | Low |", "|---|---|---|---|---|---|"]
    for v in sorted(versions, key=lambda v: rank(tallies[v])):
        t = tallies[v]
        label = "Live site" if v == LIVE else f"{names[v]} (`{v}`)"
        rows.append(f"| {label} | {t['completed']} of {t['ran']} | {t['mean_steps'] if t['mean_steps'] is not None else '-'} "
                    f"| {t['high']} | {t['medium']} | {t['low']} |")
    report = "\n".join([
        "## Scoreboard", "", *rows, "",
        *(f"Not built, so not tested: {', '.join(blind['missing'])}." for _ in [0] if blind["missing"]),
        "The personas tested the prototypes under letters, without knowing the directions.",
        "Prototypes are in the run's artifacts under `prototypes/<id>/index.html`.",
    ])

    artifacts = Path(os.environ["ARTIFACTS_DIR"])
    (artifacts / "scoreboard.json").write_text(json.dumps(
        {"tallies": tallies, "key": blind["key"], "recommendation": recommendation, "sessions": every}, indent=2) + "\n")
    (artifacts / "scoreboard.md").write_text(report + "\n")

    options = [{"id": v, "label": names[v], "does": f"Puts this redesign forward in the teardown. {line(tallies[v])}."}
               for v in blind["key"].values()]
    options.append({"id": "none", "label": "No winner",
                    "does": f"The teardown reports the live site's problems only. Live site: {line(tallies[LIVE])}."})
    print(json.dumps({"report": report, "options": options, "recommendation": recommendation}))


if __name__ == "__main__":
    main()
