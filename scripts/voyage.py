#!/usr/bin/env python3
"""Initialize local study journals and display the active expedition."""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DEFAULT_ROUTE = """# Active route

- Island: 1 — Real Analysis (islands/01-real-analysis.md)
- Arc: I — Foundations
- Primary resource: Rudin, Principles of Mathematical Analysis, Chapter 1
- Readiness: not assessed
- Next action: short placement check on real number completeness; then choose
  the next appropriate proof or reading (uniqueness of complete ordered fields
  is a candidate, not a completed achievement).
- Pending assessments/reviews: none recorded
- Last session: none recorded

Replace these fields at meaningful session boundaries. Use the progress CLI for
actual mastery ratings; do not assign levels here. Leave room for the next
action, missing prerequisites, and delayed checks even when moving forward.
"""

STARTER_NOTES = {
    "route.md": DEFAULT_ROUTE,
    "field-book.md": """# Field Book

Capture sparse, useful mathematical insights. See field-book/README.md.
Use a title and the natural mathematical representation; optional recall cue,
hypotheses, connections, and source. This book is not mastery evidence.

""",
    "questions.md": """# Deferred questions

For each worthwhile tangent: date, question, why deferred, return trigger,
status. Revisit when relevant rather than interrupting the current island.

""",
    "training.md": """# Training journal

Record meaningful sessions/checkpoints, not every turn. Suggested fields:
date, arc, mode, optional focused time, task/source IDs and conditions,
independent or assisted outcome, important gaps, next check/repair.
For assessments, include scope, references/time allowed and evidence of
essential reasoning. Use progress.py for official local rating changes.

""",
    "friction.md": """# Friction and improvements

Capture explicit feedback and meaningful recurring observations. Suggested
fields: date, context, observation (not inference), impact, adjustment,
follow-up, status. See improvement/README.md for experiment/proposal guidance.
Avoid private transcripts; keep notes brief and actionable.

""",
}


def init(root):
    """Create missing notes only; never replace existing learning history."""
    local = root / "campaign-local"
    if local.is_symlink():
        raise OSError("campaign-local must be a real local directory")
    local.mkdir(exist_ok=True)
    for name, starter in STARTER_NOTES.items():
        path = local / name
        if path.is_symlink():
            raise OSError(f"Refusing symlink: {path}")
        try:
            with path.open("x", encoding="utf-8") as stream:
                stream.write(starter)
            print(f"Created campaign-local/{name}")
        except FileExistsError:
            if not path.is_file():
                raise OSError(f"Expected a file: {path}")
            print(f"Kept campaign-local/{name}")
    print("These notes are local and Git-ignored. Back them up privately.")


def status(root):
    """Show active arc and existing CLI review queue; never award a grade."""
    local = root / "campaign-local"
    route = local / "route.md"
    if local.is_symlink() or route.is_symlink():
        raise OSError("Refusing symlinked local route")
    if route.exists():
        print(route.read_text(encoding="utf-8").rstrip())
    else:
        print("[Default route — no local navigation save initialized]")
        print(DEFAULT_ROUTE.rstrip())
        print("To initialize persistent notes: python3 scripts/voyage.py init")
    print("\nDue verified-module reviews:", flush=True)
    result = subprocess.run(
        [sys.executable, str(root / "scripts" / "progress.py"), "review"],
        cwd=root, check=False,
    )
    print("For module levels: python3 scripts/progress.py show COURSE")
    print("For pending checks and recent training, see campaign-local/training.md.")
    return result.returncode


def main(argv=None, root=None):
    if root is None:
        root = ROOT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("init", "status"))
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            init(root)
            return 0
        return status(root)
    except OSError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
