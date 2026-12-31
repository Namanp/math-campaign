# Math Campaign — a voyage toward original mathematics

**Mission:** become a mathematician capable of solving a problem humanity has not solved and make an original, meaningful mathematical contribution. See [MISSION.md](MISSION.md) and [CONSTITUTION.md](CONSTITUTION.md).

Train for independent reasoning, not textbook completion. Explore one island at a time, learn locally, practice cumulatively, assess independently, and retain indefinitely. The existing Math 55-equivalent benchmark is an early self-study milestone, not Harvard enrollment, certification, or the end of the voyage.

## Start or resume

The current island is [Real Analysis](islands/01-real-analysis.md), with Baby Rudin as the primary textbook. Start with Chapter 1; a focused diagnostic should determine what needs work. In a persistent checkout:

```bash
python3 scripts/voyage.py init
python3 scripts/voyage.py status
python3 scripts/progress.py show analysis
```

Tell the agent **"Resume the math campaign"**. It should follow `AGENTS.md` and the Navigator skill. Ask ordinary mathematical questions along the way; the Navigator will answer, guide, explain or defer depending on learning value. Say "field book" to record a useful insight, "friction" to flag a problem, or "improve" to invoke the Architect.

## How it works

- [Navigator](skills/math-campaign/SKILL.md): adaptive tutoring, independent assessment and pacing.
- [Field Book](field-book/README.md): sparse mathematical insights and connections, in the most natural form.
- [Training protocol](assessments/protocol.md) and [rubric](assessments/rubric.md): readiness to move forward is not the same as verified mastery. Prepare for cumulative midterms/finals, solve novel problems independently, and revisit earlier material.
- [Architect](skills/architect/SKILL.md) and [improvement workflow](improvement/README.md): detect friction, make low-risk adaptations and propose evidence-guided improvements.
- [Roadmap](ROADMAP.md), `catalog.json` and `syllabi/`: the map of possible islands and module IDs. No need to plan the whole journey.
- `campaign-local/`: Git-ignored living route, Field Book, deferred questions, training journal and friction log. The init command creates missing files without overwriting existing ones. The agent updates them locally; privately back up this directory to keep it across machines or sessions.
- `state/progress.json`: existing canonical mastery ratings; `state/assessment-log.jsonl`: append-only evidence journal. Use `scripts/progress.py` (Python 3.10+ on a POSIX system) for rating updates, checkpoints and recovery.

**Privacy:** this upstream repository is public. The existing tracked progress files may become sensitive as you study; committing/pushing them exposes their contents. New personal notes are ignored by Git by default. Keep real study evidence in a private checkout/backup, and review any commit contents before explicitly approving remote publication. No background sync or automatic commits.

## Mastery CLI reference

```bash
python3 scripts/progress.py status
python3 scripts/progress.py show analysis
python3 scripts/progress.py set analysis metric 3 --note 'Provisional diagnostic: compactness recognized, proof needs refresh' --source diagnostic
python3 scripts/progress.py status
```

The Navigator must use the [assessment protocol](assessments/protocol.md) before entering 4 or 5; when retention is still pending, say so. The CLI refuses mastery levels 4/5 unless evidence is explicitly supplied via `--evidence` (not a substitute for honest evaluation). For example:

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

Local saves happen immediately; committing or pushing requires explicit approval.
Keep the progress and assessment log together when creating a private backup or
an approved Git save point. Do not publish personal journals by accident; make
the upstream private or use a separate private backup if you want synchronized
personal data. `git status --short` and `git diff` before any approved commit.
Never use a blanket `git add .` for study data.

For rollback use a named CLI checkpoint and inspect its summary before confirming.
For Git history inspect the log/diff first and keep a local checkpoint before any
restoration. The voyage notes are separate from progress CLI checkpoints: back up
`campaign-local/` privately; restoring a rating checkpoint does not rewind notes.

To begin a new run without destroying historical evidence, create a checkpoint
and use `python3 scripts/progress.py new-run --confirm`. The old assessment log
remains and the new run receives a new ID. This does not reset personal notes.

## Current placement — provisional

Real Analysis is the active island, starting at Chapter 1 of Rudin. Prior
familiarity with completeness and metric spaces is context, not scored mastery.
Algebra study through group actions/conjugation remains a placement note for
a future island. Everything unassessed is unknown to the system, not necessarily
unknown to the learner. See [the island plan](islands/01-real-analysis.md).

## Targets

The initial undergraduate benchmark and elective syllabus are described in
[ROADMAP.md](ROADMAP.md). The path beyond them will be discovered through
training and increasingly serious mathematical work.

## Credit

Tutor flow inspired by Jane Street's open-source [socratic-tutor skill](https://github.com/janestreet/agent_skills/blob/master/socratic-tutor/SKILL.md). Original game architecture, syllabi and rubrics in this repository are custom work. The upstream skill is a conceptual reference, not a dependency.
