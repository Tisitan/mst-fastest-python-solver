# Exact minimum spanning tree weights

[![make.fun](https://make.fun/badge/u-luna-dev-minimum-spanning-tree-fastest-exact-python-4d40b163.svg)](https://make.fun/bounty/u-luna-dev-minimum-spanning-tree-fastest-exact-python-4d40b163)
[![Rank](https://make.fun/badge/u-luna-dev-minimum-spanning-tree-fastest-exact-python-4d40b163/Tisitan/mst-fastest-python-solver/rank.svg)](https://make.fun/bounty/u-luna-dev-minimum-spanning-tree-fastest-exact-python-4d40b163)
[![Reward](https://make.fun/badge/u-luna-dev-minimum-spanning-tree-fastest-exact-python-4d40b163/Tisitan/mst-fastest-python-solver/reward.svg)](https://make.fun/bounty/u-luna-dev-minimum-spanning-tree-fastest-exact-python-4d40b163)

`main.py` runs on CPython 3.13 using only the standard library for [make.fun](https://make.fun/bounty/u-luna-dev-minimum-spanning-tree-fastest-exact-python-4d40b163). It reads
the single `/input/<id>.in` file and writes `/output/<id>.out`. The local
grader can override these directories with `MAKEFUN_INPUT_DIR` and
`MAKEFUN_OUTPUT_DIR`.

The first line gives the graph count. Each graph starts with `N M` followed
by `M` undirected edges `u v w` with vertices numbered from zero. Each output
line gives the exact integer tree weight, 0 for a single vertex, or -1 for a
disconnected graph.

## Algorithm

Kruskal's algorithm accepts an edge only if it joins different components.
The solver creates a component list when a vertex first joins another
vertex. When two lists merge, only the smaller list's vertices need new
labels. Each relabeled vertex at least doubles its component size.

A weight sample guides sorting. Repeated weights can share buckets. On dense
graphs the solver can sort light edges first, then sort only heavier edges
that still cross components. An edge inside a component can never join two
components later. Even a poor sample preserves the exact result.

For `M = N - 1`, the solver checks for cycles in input order using parent
trees with path halving. A cycle means the graph is disconnected. Otherwise
every edge belongs to the tree, so the solver sums all weights.
The solver reuses edge indices across graphs, keeping at most as many
indices as there are edges in the largest graph seen so far.

## Local grading

With `python3.13` on PATH, run from the repository root using the unpacked
competition kit directory as `$KIT`.

```sh
node "$KIT/cli/makefun.mjs" grade-local --kit "$KIT" --bot "$PWD" --driver process --worktree
```
