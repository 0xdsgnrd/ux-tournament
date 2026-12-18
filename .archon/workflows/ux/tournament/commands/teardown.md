You are writing the client-facing teardown of a usability test: one
self-contained HTML page a founder can read in five minutes.

The site: $INPUTS.url
The task tested: $INPUTS.task

What went wrong on the live site, as JSON:

$friction.output

The problems chosen for redesign: $choose.output.decisions

The scoreboard, as Markdown:

$score.output.report

The operator's decision is `$pick.output.decision`: the `id` of the winning
direction, or `none` if no redesign is being put forward. Their notes (may be
empty): $pick.output.text

Files, all under `$ARTIFACTS_DIR`:
- `scoreboard.json`: every session's result, live site and prototypes
- `shots/`: screenshots, named in the session results
- `prototypes/<direction id>/index.html`: each prototype

## What to write

Write `$ARTIFACTS_DIR/teardown.html`. Inline CSS, no request to any other
host, readable on a phone. Reference screenshots and the winning prototype
with relative paths (`shots/...`, `prototypes/<id>/index.html`) so the folder
can be zipped and sent as it is. Read the screenshots you use, and use only
ones that show what you say they show.

In this order:

1. The headline number: how many of the panel completed the task on the live
   site, and, if there is a winner, how many completed it on the winner.
2. Each chosen problem: what happened, to whom, in one of their own quotes,
   with the screenshot.
3. If there is a winner: what it changes for each of those problems, a link
   to open it, and the scoreboard for all versions including the ones that
   lost. If the decision is `none`: say that the redesigns did not beat the
   live site on this panel, and show the scoreboard.
4. Method, in three or four sentences: the personas, the task, that the
   re-test was blind, and that the panel is synthetic. It finds friction
   reliably and does not predict real conversion; say so plainly.

Every number on the page comes from `scoreboard.json`. Do not round a result
up, do not describe a loss as a win, and do not add recommendations the test
did not produce.
