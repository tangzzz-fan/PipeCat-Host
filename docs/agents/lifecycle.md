# Lifecycle

This repo ships through Matt Pocock skills. The skill's `SKILL.md` is the procedure. This file is the map: which skill the current phase is, and the completion criterion that ends it.

**Before acting:** name the phase, read that skill's `SKILL.md` in full, then follow it. Summaries here are orientation only.

Skill files live under `~/.claude/skills/<name>/SKILL.md`. `/ask-matt` is the router when the phase is unclear.

## Main flow: idea → ship

Work travels this route. Stay in one context window through grilling, spec, and tickets. Each implement run starts fresh from a ticket.

| Phase | Skill | Reach for it when | Done when |
| --- | --- | --- | --- |
| Sharpen | `/grill-with-docs` | An idea, plan, or design needs decisions, and this repo is the working directory | Shared understanding; glossary and ADRs updated for terms that resolved |
| Prototype | `/prototype` then `/handoff` both ways | A question needs a runnable answer (state, logic, a UI you have to see) | The answer is written back into the idea thread; prototype kept on `prototype/<name>` |
| Spec | `/to-spec` | The conversation already holds the decisions; the build is bigger than one session | Spec published to the tracker at `.scratch/<feature>/spec.md`, `Status: ready-for-agent` |
| Tickets | `/to-tickets` | A spec (or approved breakdown) needs tracer-bullet slices | One file per ticket under `.scratch/<feature>/issues/`, blockers declared, user approved the graph |
| Build | `/implement` per ticket, or `/implement-spec` for the whole graph | Tickets exist and the frontier is unblocked | Ticket acceptance criteria hold; `/tdd` drove the seams; `/code-review` ran |
| PR | `/pr` | The change goes up as a pull request | PR body has the smallest visual of the change, evidence it works, and a one-way or two-way door call |
| Retro | `/retro` | A build just finished, especially one that went sideways | Environment changed: pointers, checks, or standards — not a code dump |

`/tdd` is the build loop inside implement: one red-green slice at a time, only at pre-agreed seams. `/code-review` is the close of a ticket or integration branch: Standards axis and Spec axis in parallel sub-agents.

`/grill-me` is the same interview without a paper trail. Use it only when there is no working directory. In this repo, grill with docs.

## On-ramps

These generate work, then merge onto the main flow.

| Situation | Skill | Then |
| --- | --- | --- |
| Incoming bugs or requests you did not write | `/triage` | Agent-ready issues; `/implement` picks them up. Tickets from `/to-tickets` skip triage |
| A hard bug, flake, or regression between two known-good states | `/diagnosing-bugs` | Tight loop that already goes red on *this* bug, then a regression test, then `/retro` |
| Fog: a greenfield or huge feature where the way is not visible yet | `/wayfinder` | Decision tickets until the map is clear, then `/to-spec` — wayfinder produces decisions, not the build |

## Underneath

Reach for these when the *words* or the *shape* are the problem; other skills pull them in.

- `/domain-modeling` — glossary terms and ADRs. `GLOSSARY.md` and `docs/adr/` at the repo root.
- `/codebase-design` — deep-module vocabulary (module, interface, depth, seam). `/tdd` and `/improve-codebase-architecture` speak it.
- `/improve-codebase-architecture` — codebase health between features; a deepening opportunity becomes an idea at `/grill-with-docs`.
- `/writing-for-agents` — when editing this file, `AGENTS.md`, skills, or other agent-consumed docs.
- `/research` — primary-source reading that feeds grilling, not a substitute for it.
- `/wizard` — steps only a human can take (credentials, dashboards, cutovers).
- `/wait-what` — mid-conversation, when a message did not land.

## Phase boundaries

At the gap between two phases, pick in this order: Continue → `/clear` → `/handoff` → subagent → `/compact`. Continue when the next phase needs this one as a primary source. Compact is the default at the bottom, not the first reach. See `~/.claude/skills/ask-matt/PHASE-BOUNDARIES.md`.

## This repo right now

- Specs: `.scratch/persona-studio-core/spec.md`, `.scratch/persona-studio-advanced/spec.md`
- Work the **frontier**: a ticket whose blockers are done. Core `01`, `02`, `04`, `05` are on `develop`. Next: `06` (needs `04`+`05`). Then `07`. Skip `03` (`ready-for-human`; **blocks-dev** for `12` only — see `device-testing.md`).
- Tracker conventions: `issue-tracker.md` in this folder.
