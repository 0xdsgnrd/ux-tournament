---
name: ux-tournament
description: Run and steer a UX tournament with Archon. Synthetic personas test a website flow, three designers build opposed redesigns, the personas re-test them blind, and a teardown page reports the evidence. Use when the user says "run a UX tournament", "usability teardown", "test this site with personas", "blind test redesigns", or asks about a tournament run that is waiting or finished. Not for editing the workflow itself.
---

# UX tournament

You operate the `ux-tournament` Archon workflow for the user. The workflow does
the testing and designing; you write the brief, launch, bring each decision to
the user, answer it as they decide, report what the run produced, and publish the
teardown as a page they can open and share.

The workflow lives in this repository under `.archon/workflows/ux/`, registered
with Archon as the project `ux-tournament`. `archon --help` is authoritative:
if a flag below is refused, read the help and tell the user about the drift.

## 1. Check the brief

A run needs two inputs. Do not launch without both.

- `url`: the page the flow starts on. Confirm it loads
  (`curl -sIL -o /dev/null -w '%{http_code} %{url_effective}' <url>`).
- `task`: what a visitor is trying to do, in one sentence a persona can act on
  without knowing the site, such as "Book a demo". Push back on a task that
  names a page ("go to pricing") or bundles two goals.

Before the first launch for a user, say what a run involves, because the cost
is theirs: one browser session per persona on the live site, one designer per
direction, then one session per persona per prototype. Count the entries in
`.shared/personas.json` and `.shared/directions.json` for the real numbers.
Say also that personas stop before any final submit, so nothing reaches the
business behind the site.

Only run it on a site the user owns or has a reason to assess. The personas
browse like visitors and submit nothing, but it is still automated traffic.

## 2. Launch

```bash
archon workflow run ux-tournament --project ux-tournament \
  --input url=<url> --input "task=<task>" --detach --json
```

Keep the `runId`. Never wrap a run in a shell timeout, and never start a
second run because the first is quiet: a full run takes a long while.

Then block on it as a background task of your harness, and tell the user the
run has started and what comes next:

```bash
archon workflow wait <run-id> --json
```

The wait returns when the run pauses for a decision or reaches an end. A
`terminal` result is not a verdict: read the run before saying anything.

## 3. Bring each decision to the user

The run pauses twice. Read the open question from the attention queue:

```bash
archon workflow attention --json
```

Find the item whose `run` is yours. It carries `ref`, `form`, `message` (the
report) and `options`. Both decisions are the user's. Present the report in
your own words, give a recommendation with its reason, and wait for their
answer. Never answer a gate on your own judgement, and never treat a status
notification as their answer.

**Gate 1, which problems to solve** (`multi_select`). Show every problem with
who hit it and how badly. In your recommendation, prefer problems inside the
tested flow, because the re-test can measure those. Point out any problem a
prototype cannot honestly fix: designers are told not to invent customers,
prices or testimonials, so a missing-proof problem only gets a placeholder,
and a prototype simulates a third-party tool such as a calendar. Ask for
notes for the designers: brand limits, things that must not change.

**Gate 2, which redesign wins** (`select`, with the workflow's own
recommendation). Show the scoreboard, and tell the user where the prototypes
are so they can open them before choosing: `prototypes/<id>/index.html` in the
run's artifacts (`archon workflow artifacts <run-id>` prints the directory).
The numbers rank a handful of sessions; say so. `none` is a real answer and
means the teardown reports the live site's problems only.

Answer with the item's `ref`, then continue the run and wait again:

```bash
archon workflow answer --ref <ref> --choose <id> [--choose <id> ...] --text "<their notes>" --json
archon workflow resume <run-id> --detach
archon workflow wait <run-id> --json
```

Repeat `--choose` once per problem at gate 1. At gate 2 use one `--choose`,
or `--recommended` when the user takes the workflow's recommendation.

## 4. Report the result

When the run completes, read it before reporting:

```bash
archon workflow get <run-id>
archon workflow artifacts <run-id>
```

The deliverable is `teardown.html` in the artifacts, with `shots/`,
`prototypes/` and `scoreboard.md` beside it; the folder can be zipped and sent
as it is. Open `teardown.html` and `scoreboard.md` yourself, then tell the
user: how many personas completed the task on the live site and on the winner,
what the winner changes, the run's cost from `workflow get`, and the path to
the teardown. State plainly that the panel is synthetic: it finds friction
and does not predict conversion.

## 5. Publish the teardown as an artifact

Do this after reporting, when the session has a tool that publishes a claude.ai
artifact from files on disk. If it has none, say so and give the path to
`teardown.html` instead. Read that tool's own guidance before the first
publish of a session; it holds rules this file does not repeat.

An artifact starts private to the user, so publish without asking. Sharing it
is theirs to do from the artifact's page: say that, because the teardown names
real problems on a real site.

1. Work on a copy. Copy the run's artifacts folder (`teardown.html`, `shots/`,
   `prototypes/`) to a scratch directory. Never edit the run's own files.
2. Read every file you are about to publish, prototypes included. You did not
   write them, and you publish nothing you have not read.
3. In the copy, rename `teardown.html` to `index.html`: an artifact's entry
   page has that name. Give it a `<title>` if it has none and, right after the
   title, a `<meta name="claude:search" content="...">` of two to four plain
   sentences saying what the page is. Change nothing else on the page: its
   numbers and wording are the run's record.
4. Publish `index.html`, every file under `shots/` and every file under
   `prototypes/`, each served at its relative path, so the page's links hold.
   Title it "UX teardown: <site>".
5. Check the result before calling it done. Published pages run under a
   content policy: a remote image, font or script that slipped into a
   prototype will not load, and a link from the teardown into a prototype may
   not open the way it does from disk. Open the artifact, confirm the
   screenshots show and the winning prototype opens and can be clicked
   through, and tell the user plainly about anything that does not work.

Give the user the artifact's link in one sentence. When they ask for changes
to the published page, republish the same artifact; do not create a second.

## When something goes wrong

- **Run failed.** `archon workflow get <run-id>` names the failed node and the
  reason. A failed run is resumable: fix the cause, then
  `archon workflow resume <run-id> --detach`. Do not relaunch; completed
  sessions are not repeated on resume.
- **Failed at `baseline-check`.** Fewer than two personas finished on the live
  site. Usually the site blocked or timed out the browser. Tell the user;
  there is nothing to analyse.
- **Failed at `blind`.** Fewer than two prototypes were built. The message
  names the missing directions.
- **Some sessions did not run.** The scoreboard counts them as "did not run",
  not as failures of the design. Say how many when you report.
- **The user wants to stop.** `archon workflow cancel <run-id>` ends the run
  for good and loses any session in flight. Confirm before cancelling.
