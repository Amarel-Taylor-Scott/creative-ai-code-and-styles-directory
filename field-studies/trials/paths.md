# Playful tile sets

MarkovJunior → DeBroglie → Penrose

A puzzle publisher can compare 100 maze seeds on a 20 by 20 grid. The trial records contradictions and tests entrance-to-exit paths separately, then draws a dependency diagram for the failed adjacency rules.

This is a proposed trial. The counts define a test plan.

## Procedure

Sketch maze rules, then encode their tile vocabulary in a separate solver. Check entrance-to-exit reachability for 100 seeds. Map failed adjacency pairs into a diagram. This needs a custom grid adapter.

## Expected outputs

A per-seed grid, a connectivity check and a diagram for each distinct failure type.

## Acceptance check

Implement a shared tile dictionary first. Validate with a second breadth-first traversal even after the solver reports success.

## Upstream projects

- [MarkovJunior](https://github.com/mxgmn/MarkovJunior)
- [DeBroglie](https://github.com/BorisTheBrave/DeBroglie)
- [Penrose](https://github.com/penrose/penrose)
