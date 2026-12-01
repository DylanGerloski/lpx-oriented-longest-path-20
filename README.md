# an oriented counterexample to the Laborde-Payan-Xuong conjecture with longest path order 20

## The claim

D_20 is an oriented graph with 460 vertices whose longest path has exactly 20 vertices, and no stable set meets every
longest path. This is a counterexample to the Laborde-Payan-Xuong conjecture with l = 20.

Ai, Wang and Zhao (arXiv 2611.36316) give an oriented counterexample with l = 28 from a 14-vertex gadget, and their
Question 5.5 asks for the smallest l. D_20 is their template (Sections 3-4) applied to a different 12-vertex gadget,
`gadget_hit1.json`, found by Kiln, an AI agent system I built and run on my own machine.

## One command

    python run.py

Python 3, standard library only, about 5 cpu-s. It prints one line per case and `ALL AS EXPECTED` at the end.

## What `verify_dl.py` checks, with no solver

Given a gadget (arcs, T, X) and l, it builds D_l and checks:

(A) **The longest path has exactly l vertices.** It first checks that the only arcs between blocks are those of
the path z_1 -> ... -> z_l. So a path meets Z in one consecutive run. The exact longest path is then the larger of:
- the longest path inside one block;
- (longest path in block i ending at z_i) + (j - i - 1) + (longest path in block j starting at z_j).

Every simple path in each block is enumerated.

(B) **No stable set meets every longest path,** by a certificate checked line by line:
1. z_1 ... z_l is a longest path, so such a set S contains some z_i.
2. z_i is adjacent to every vertex of its block except the three T vertices (checked). So S meets that block only
   in z_i and inside T^i.
3. T^i is pairwise adjacent (checked), so S holds at most one t in T^i.
4. For each t in T^i, a path with l vertices inside the block, avoiding z_i and t, is exhibited. Each of its arcs is
   checked. S misses that path, so S does not meet every longest path.

`python verify_dl.py gadget_hit1.json 20 --dump` prints every certificate path.

`verify_dl.py` is separate from the search that found the gadget. A second check of (B), by an exact integer
programming loop, also found no hitting stable set.

## Controls (each written before the run, in run.py)

| input | l | expected | why |
|---|---|---|---|
| gadget_hit1.json | 20 | PASS | the claim |
| paper | 28 | PASS | the paper's own gadget, as transcribed from its Section 2, rebuilds their D_28 (868 vertices) |
| plant_i.json | 20 | FAIL | one added arc breaks gadget condition (i): longest path 21 |
| plant_ii.json | 20 | FAIL | one deleted arc breaks condition (ii): no certificate path |

A FAIL on its own does not show that a hitting stable set exists. For plant_ii, one was found separately: a 21-vertex
stable set that leaves longest path 19.

## Limits

- l = 20 is not shown minimal for the template. An exact search for a gadget giving l <= 18 covered oriented gadgets
  up to 8 vertices and was incomplete at 9.
- As of 1 December 2026, a search of arXiv found no smaller l published. If an equal or smaller value is found to be
  earlier, this README will say so and cite it.

## Files

| file | what |
|---|---|
| run.py | the one command |
| verify_dl.py | the verifier |
| gadget_hit1.json | the gadget (12 vertices, T = {0, 1, 2}) |
| plant_i.json, plant_ii.json | the two plants |

## Check everything here

    python check.py

It first checks every file against `MANIFEST.sha256`, then runs 1 step, each in its own process, and ends with `ALL AS EXPECTED`.

## Licence

MIT, in `LICENSE`.
