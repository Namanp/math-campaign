# The Field Book

A sparse, personal collection of mathematical ideas that can be regenerated and reused. The real test: will an entry help your future self recall, reconstruct, or recognize a useful technique in an unfamiliar context?

Use whichever natural representation works: a statement or equivalence, a short equation, a diagram, an example/counterexample, a proof mechanism, a question, an abstraction, or a connection. Do not invent cute mnemonic phrases or force every entry into a template. Preserve hypotheses and edge cases; a short argument is welcome if it is the natural form of the insight. Avoid long proof transcripts, routine definitions, or automatically collecting every theorem.

Keep entries in `campaign-local/field-book.md` (initialized by the voyage CLI); split into files only if needed. Usually a title, compact insight and optional recall question/tags/links suffice. Write entries in the learner's own terms when possible. If the learner flags an insight, capture it; otherwise offer the candidate and let them choose. Search relevant entries during **training**, before revisiting a topic or when making a cross-island connection. During an independent exam, do not surface entries that give hints. Field Book content is never mastery evidence.

## Example (not an assessment or a recorded learner accomplishment)

### One-sided inverses

For a function f: A → B with A nonempty, injectivity is equivalent to having a left inverse; a surjection has a right inverse in ordinary set theory with choice (for arbitrary sets, the general assertion uses choice). A bijection has a unique two-sided inverse. The empty-domain/nonempty-codomain case is an injective function without a left inverse.

In a monoid, if lf = 1 and fr = 1, then associativity gives

    l = l(fr) = (lf)r = r.

The argument generalizes to composable morphisms in a category. A one-sided inverse alone need not be unique or two-sided.

Connections: functions, matrix multiplication, group theory, monoids, category theory.
Optional recall challenge: What breaks if one of the identities is missing?

This example illustrates the desired density: mathematical relationships themselves are often the retrieval cue. There is no need to hide the key equation or invent an esoteric mnemonic.
