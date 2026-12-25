# Math Campaign — a Git-backed mathematical education game

**Goal:** attain the *substantive mathematical proficiency* associated with a strong Math 55 student, then extend to a broad honors undergraduate curriculum. This is not Harvard enrollment, equivalency credit, or an exact replica of a particular semester.

## Design

- One reusable tutor: `skills/math-campaign/SKILL.md`.
- One syllabus per course in `syllabi/`; each contains text suggestions, learning goals, sample proof checks, capstone criteria.
- `catalog.json` is the structured source for module IDs, course weights, tiers.
- `state/progress.json` is the canonical LOCAL save file. `state/assessment-log.jsonl` is an append-only evidence journal.
- `scripts/progress.py` is the small, dependency-free state utility (Python 3.10+).
- Keep Git history as your save slots. No background sync. Editing local state never pushes it.

## First playthrough

```bash
python3 scripts/progress.py status
python3 scripts/progress.py show analysis
python3 scripts/progress.py set analysis metric 3 --note 'Provisional diagnostic: compactness recognized, proof needs refresh' --source diagnostic
python3 scripts/progress.py status
```

A tutor should use the *assessment protocol* before entering 4 or 5. The CLI refuses mastery levels 4/5 unless evidence is explicitly supplied via `--evidence` (not a substitute for honest evaluation). For example:

```bash
python3 scripts/progress.py set algebra actions 4 --note 'Reconstructed orbit-stabilizer and solved novel action problem' --source oral --evidence 'unprompted proof + new example, 2027-01-09'
python3 scripts/progress.py clear algebra --evidence 'Passed mixed final test, 2027-08-31'
```

`clear` also checks that all modules are at least 4. Each update logs the old and new values with a timestamp.

## Local save, resume, and recovery

Every state change saves immediately. Before each change, the CLI creates a
local safety checkpoint under state/checkpoints/ (excluded from Git). It then
writes a complete journal record before replacing progress.json. If interrupted
between those writes, ordinary commands stop and direct you to recovery.

~~~bash
python3 scripts/progress.py status
python3 scripts/progress.py review           # due mastered modules
python3 scripts/progress.py review --all     # include future reviews
python3 scripts/progress.py checkpoint       # named local snapshot
python3 scripts/progress.py recover           # preview required action
python3 scripts/progress.py recover --confirm # finish an interrupted write
python3 scripts/progress.py restore CHECKPOINT_NAME
python3 scripts/progress.py restore CHECKPOINT_NAME --confirm
~~~

For a level 4/5 module, the CLI schedules recall for the next day. A successful
--source review update advances the interval to 7, then 30 days; an explicit
--review-date YYYY-MM-DD overrides the next date. The tutor must still evaluate
each review against the rubric. A diagnostic alone is capped at level 3.
Restore creates a fresh journal entry and safety checkpoint, so past evidence
remains auditable. Copy local checkpoints to another disk for disk-loss protection.

## Git save points

```bash
git add .
git commit -m 'Initialize math campaign'
# Optional: create a PRIVATE empty repository, then add its URL as a remote.
```

Agent commits and remote pushes require your explicit approval.

**Save local:** progress CLI writes the state immediately. **Save to remote after approval:**

```bash
git add state/
git commit -m 'save: complete metric compactness checkpoint'
git push
```

For local rollback, use a named CLI checkpoint and restore above. Inspect the
checkpoint summary before confirming. For Git history, inspect git log and git
diff first; keep a local checkpoint before any Git restoration.

**Start a new campaign without destroying history:** create a local checkpoint,
then run python3 scripts/progress.py new-run --confirm. The old assessment log
remains and the new run gets a new ID. Commit only with approval.

## Current placement — provisional

- Abstract algebra: studied through group actions/conjugation; skill not yet verified at level 4. Syllabi include additional group theory, rings, field theory, Galois.
- Real analysis: begin with Pugh metric spaces, especially compactness and equivalence of definitions; previous diagnostic demonstrated knowledge of supremum and Dedekind cuts, but unfamiliarity with compactness/closedness definitions on demand.
- Everything else is **unassessed**, not necessarily unknown.

## Targets

**Phase I — Math 55-equivalent core:** linear algebra, abstract algebra (through Galois for personal target), analysis, topology, complex analysis; see `docs/math55-benchmark.md`.

**Phase II — full honors undergraduate campaign:** proofs, discrete mathematics, number theory, geometry, differential equations, measure theory, probability, optimization/numerics, logic. The stochastic finance course is a post-undergraduate expansion. This curriculum is intentionally broader than Math 55.

## Credit

Tutor flow inspired by Jane Street's open-source [socratic-tutor skill](https://github.com/janestreet/agent_skills/blob/master/socratic-tutor/SKILL.md). Original game architecture, syllabi and rubrics in this repository are custom work. The upstream skill is a conceptual reference, not a dependency.
