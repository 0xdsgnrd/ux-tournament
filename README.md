# UX tournament

An Archon workflow pack that tests a website flow with synthetic personas,
has three designers build opposed redesigns, re-tests them blind, and writes a
teardown page with the evidence.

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
