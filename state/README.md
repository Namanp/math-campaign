# Save files

`progress.json` holds current module ratings and earned clearances. Absence means **unassessed**, not unable. `assessment-log.jsonl` records updates and evidence for audits. Both should be committed to Git together as save points. They are editable and not cryptographically secure: credibility depends on honest assessments.

The CLI makes an ignored local checkpoint before each change, writes a complete
journal entry, and then atomically replaces progress.json. If those files
disagree after an interruption, recover --confirm completes the last journal
write. checkpoint and restore NAME --confirm provide named local snapshots;
restore appends a new journal event rather than erasing later evidence.
