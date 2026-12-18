# UX tournament

An Archon workflow that tests a website flow with synthetic users and produces
a tested redesign with the evidence behind it.

You give it a URL and a task, such as "Book a call". A panel of personas each
attempts the task on the live site in a real browser, and an agent merges what
went wrong into a ranked list of problems. You choose which problems to solve.
Three designers then each build a clickable prototype in a deliberately
opposed direction, and the same personas test them blind. A script scores
every version, you pick the winner (or none), and the run writes a
self-contained teardown page with screenshots, quotes and the scoreboard.

It finds friction such as dead ends, unclear labels and keyboard traps. It
doesn't predict real conversion, and nothing is ever submitted to the site
under test.

## Run

From this repository:

    archon workflow run ux-tournament --project <this project> \
      --input url=https://example.com --input "task=Book a demo" --detach

The run pauses twice for a decision: which problems the redesigns should
solve, and which redesign wins (or none). Answer with
`archon workflow attention` and `archon workflow answer`.

Everything a run produces lands in its artifacts: `shots/`, `prototypes/`,
`scoreboard.md` and `teardown.html`. Nothing is written to this repository,
and no form is submitted on the site under test.

## Let an agent run it

`.claude/skills/ux-tournament/` is a skill that teaches Claude Code to operate
the tournament: check the brief, launch, bring you each decision, answer it as
you decide, report the teardown, and publish it as a claude.ai artifact. It loads in any session opened in this
repository. To have it in every session, copy the folder to
`~/.claude/skills/`.

## Needs

- Archon with the Claude provider
- `uv`, `jq` and `npx` on the path
- write access to the browser output directory named in
  `.archon/workflows/ux/.shared/mcp/`

## Change the panel or the directions

Edit `.archon/workflows/ux/.shared/personas.json` and `directions.json`. One
run starts one session per persona on the live site, one per direction to
design, and one per persona per prototype to re-test.

## Check a change

    archon validate workflows ux-tournament
    archon workflow test ux-tournament

## Limits

Synthetic personas find friction such as dead ends, unclear labels and
keyboard traps. They do not predict real preference or conversion.
