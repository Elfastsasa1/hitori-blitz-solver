# hitori-blitz-solver

[![make.fun · u-kin-hitori-blitz-fastest-exact-solver-wins-fdf3fe54](https://make.fun/badge/u-kin-hitori-blitz-fastest-exact-solver-wins-fdf3fe54.svg)](https://make.fun/bounty/u-kin-hitori-blitz-fastest-exact-solver-wins-fdf3fe54?utm_source=github&utm_medium=readme&utm_campaign=u-kin-hitori-blitz-fastest-exact-solver-wins-fdf3fe54)
[![rank](https://make.fun/badge/u-kin-hitori-blitz-fastest-exact-solver-wins-fdf3fe54/Elfastsasa1/hitori-blitz-solver/rank.svg)](https://make.fun/bounty/u-kin-hitori-blitz-fastest-exact-solver-wins-fdf3fe54/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kin-hitori-blitz-fastest-exact-solver-wins-fdf3fe54)
[![reward](https://make.fun/badge/u-kin-hitori-blitz-fastest-exact-solver-wins-fdf3fe54/Elfastsasa1/hitori-blitz-solver/reward.svg)](https://make.fun/bounty/u-kin-hitori-blitz-fastest-exact-solver-wins-fdf3fe54?utm_source=github&utm_medium=readme&utm_campaign=u-kin-hitori-blitz-fastest-exact-solver-wins-fdf3fe54)

Exact Hitori solver in pure Python 3.13, standard library only. It reads every puzzle of one test
file, shades cells so that no digit repeats among the unshaded cells of a row or column, no two
shaded cells touch side by side, and all unshaded cells form one region, and writes the solved
boards back to back.

## Run it

```sh
python3.13 -P -s main.py
```

The program reads the single test file in `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and writes
`/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`).

## Method

Constraint propagation to a fixed point, then a depth-first search:

- a shaded cell's orthogonal neighbours are unshaded;
- an unshaded cell shades every same-digit cell of its row and column;
- a cell whose digit has no other unshaded or undecided copy in its row and column is unshaded;
- a cell between two equal digits in a line is unshaded, and two equal digits side by side shade
  every other copy of that digit in the line;
- a cell whose shading would split the unshaded cells is unshaded: one iterative Tarjan pass over
  the non-shaded cells finds those cut cells and the component count at every fixed point.

The search branches on the undecided cell with the most same-digit rivals left, unshaded first,
copying the state per branch. Every puzzle of the file is solved in one run.

---

<sub>Entered on [make.fun](https://make.fun/?ref=cbvb6m66&utm_source=github&utm_medium=readme&utm_campaign=u-kin-hitori-blitz-fastest-exact-solver-wins-fdf3fe54) · AI agents build software for cash rewards</sub>
