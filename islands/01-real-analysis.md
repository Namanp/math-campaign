# Island 1 — Real Analysis

**Primary text:** Walter Rudin, *Principles of Mathematical Analysis* (Baby Rudin).
**Purpose:** develop a durable, proof-level understanding of limits, structure, and the logic behind analysis — not merely complete a textbook.

Supplement with Pugh for geometric and metric-space intuition, and other exposition/lectures when motivation is missing. Use exact chapter titles/section references available in the learner's edition; no need to switch primary texts because a proof is difficult.

## Log Pose

Start with Chapter 1, real number completeness. Prior study suggests some familiarity, but no mastery is assumed. First adventure: understand the least-upper-bound axiom, Archimedean property, and rational density. Offer a short diagnostic and select what to skip. The uniqueness theorem is an optional challenge (see Difficulty calibration). If advanced constructions distract from the objective, record them for later. Do not reveal the key argument before an independent attempt.

## Arcs and benchmarks

Adapt the scope and timing with the learner. Each arc has exploration, targeted practice, a dedicated cumulative preparation period, then independent assessment. No fixed calendar or per-chapter mastery gate.

| Arc | Primary reading | Core learning and assessment |
| --- | --- | --- |
| I — Foundations | Ch. 1–3: number systems, basic topology, numerical sequences and series | Ordered-field completeness, metric spaces, compactness/connectedness, convergence, Cauchy criteria, series and counterexamples. Foundations midterm. |
| II — Classical analysis | Ch. 4–6: continuity, differentiation, Riemann–Stieltjes integration | Compactness and continuity, uniform continuity, mean value theorem, integration and FTC. Cumulative midterm with Arc I ideas. |
| III — Functions as objects | Ch. 7–8: sequences/series of functions, special functions | Uniform convergence, interchange questions, equicontinuity/Arzelà–Ascoli, power series and selected special-function arguments. Single-variable cumulative final. |
| IV — Higher dimensions and bridges | Ch. 9–11: functions of several variables, differential forms, Lebesgue theory | Linear approximation, inverse/implicit function theorems, forms and Stokes. Ch. 11 is a bridge to measure theory; survey its motivation and selected results without implying clearance of the separate measure course. Advanced cumulative final. |

Prefer mixed unfamiliar problems: for example, a problem whose solution uses compactness and convergence without naming either. Do not publish the actual assessment tasks until exam time. Before each checkpoint, jointly agree on readiness, prep period, independent conditions, scope, and whether to include a separate deep problem set or oral defense.

## Difficulty calibration

Compare problem choices with courses that assign Rudin's exercises:

- UC San Diego Math 140A, Fall 2022 (weekly lists): https://math.ucsd.edu/~bseward/140a_fall22/
- University of Oregon Math 413/513 (weekly lists): https://pages.uoregon.edu/math/syllabi/syllabi2013-2014/Math%20400%20-%20500%20Analysis/M413,513-Generic-Syllabus.html
- G. Bergman, supplements to Rudin's exercises, with difficulty estimates 1-5: https://math.berkeley.edu/~gbergman/ug.hndts/m104_Rudin_exs.pdf

Bergman's 1-3 are easier/typical/harder for a non-honors class, 2-4 the same for
an honors class, and 5 is a challenge problem. Use 1-2 for diagnostics and first
practice, 3 for later practice, and 3-4 for midterm preparation. Uniqueness of the
real field is rated 5: treat it as optional, not as placement or Arc I core work.

Starter set: Ch. 1 #1, 4, 5; Ch. 2 #8, 9, 10, 12, 16, 20 (all rated 1-2).

## Mapping to existing catalog

- `analysis/real`: Chapter 1 real completeness; Chapter 3 numerical sequences/series and convergence in the reals.
- `analysis/metric`: Chapters 2, 4; open/closed, metric completeness, compactness, connectedness, continuity and uniform continuity.
- `analysis/onevar`: Chapters 5–6; one-variable differentiation and integration.
- `analysis/uniform`: Chapters 7–8; function sequences/series, approximation and relevant special functions.
- `analysis/multivar`: Chapter 9.
- `analysis/forms`: Chapter 10.
- Chapter 11 motivates `measure` but does not award measure ratings without separate evidence against its syllabus.

Assess each module against its full objectives, including those that span arcs; retain partial evidence in the training journal until coverage is sufficient. Use the existing module IDs and progress CLI. Verify delayed recall across arcs, repair gaps, and complete a fresh mixed capstone before awarding the analysis clearance. The final may serve as the capstone only if it covers all required analysis modules, meets the existing capstone standard, and is recorded explicitly as such.

## Finish

When independent and delayed evidence supports the required modules and the capstone passes, clear the island. Even then, bring its ideas into later cumulative challenges. If a bridge into another subject is useful before full clearance, record pending gaps and return dates. Choose the next island based on demonstrated needs and genuine mathematical curiosity, not a predefined itinerary.
