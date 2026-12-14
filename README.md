# Minimum Vertex Cover: Fast Exact Graph Kernel

[![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/Devfina05/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/rank.svg)](https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/Devfina05/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/reward.svg)](https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact minimum vertex cover sizes for batches of up to 64 undirected graphs
(up to 40 vertices each), in pure Python (standard library only), tuned for
least CPU. Entry for the [make.fun bounty](https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd).

## How it works

`main.py` reads the batch from `$MAKEFUN_INPUT_DIR/<id>.in` (falling back to
`/input`) and writes one exact optimum per line to
`$MAKEFUN_OUTPUT_DIR/<id>.out` (falling back to `/output`).

Graphs are held as integer bitmask adjacency (duplicate edges collapse for
free). Each graph is split into connected components, and each component is
solved exactly by the cheapest applicable route:

- **Complete graph** — answer `n - 1` immediately.
- **Bipartite component** (bit-parallel BFS colouring) — König's theorem:
  the answer is the size of a maximum matching (Kuhn augmenting paths).
  This covers trees, forests, grids, even cycles and bipartite random graphs.
- **Reductions** — isolated vertices drop out; a leaf forces its neighbour
  into the cover; a degree-2 vertex in a triangle forces both neighbours.
  Applied to a fixpoint, then the remainder is re-split and re-checked.
- **General component** — `tau = n - alpha`, where `alpha` is a maximum
  clique in the complement graph, found by Tomita-style branch and bound
  with greedy bitmask colouring bounds and greedy-clique lower bounds.

## Verification

- All three public examples (`ex1-brief`, `ex2-edges`, `p1-practice`) match
  the reference outputs exactly.
- 1,440 random small graphs (n ≤ 12, densities 0–1, duplicate edges
  included) match brute-force subset enumeration.
- Structured cases (odd/even cycles, Petersen, K40, star, matching,
  complete multipartite, empty graphs) match known optima.
- Timing on this machine: practice example ≈ 83 ms/run including Python
  startup; synthetic 64-graph batches of 40-vertex graphs run in
  ≈ 10–121 ms depending on family (regular, random, dense, bipartite,
  planted, circulant) — well inside the 1.9 s per-test cap.

## License

MIT (see `LICENSE`).

Verified against the public examples and brute force as described above.
