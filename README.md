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

The board lives in one padded bit plane: cell `(r, c)` is bit `r*(C+1)+c`, so a row is `C`
contiguous bits and a column is a stride of `C+1` bits. Every rule below is then a few shifts
and masks on a single Python integer, and the per-digit masks come from nine
`bytes.translate` passes squeezed down from one byte per cell to one bit per cell.

Deductions, applied to a fixed point:

- a shaded cell's orthogonal neighbours are unshaded;
- an unshaded cell shades every same-digit cell of its row and column;
- a cell whose digit has no other unshaded or undecided copy left in its row and column is
  unshaded;
- a cell between two equal digits in a line is unshaded, and two equal digits side by side
  shade every other copy of that digit in the line.

Connectivity is then checked and used as a deduction. One breadth-first pass over the
non-shaded cells, kept as a list of distance layers, decides whether they still form one
region. If they do, the cells whose shading could split them are found by a local test on
those layer masks: for an undecided cell that is a cut candidate the pass is restarted from its
neighbourhood with the cell removed, and a cell that no longer reaches its own neighbours is
forced unshaded. Cells that cannot be a cut (at most one surviving neighbour, or all
neighbours still joined through the diagonals) are masked out first, so the expensive test
runs on a handful of cells.

What remains is a depth-first search on the undecided cell with the most same-digit rivals
left, unshaded first, copying the state per branch. Every puzzle of the file is solved in one
run.

---

<sub>Entered on [make.fun](https://make.fun/?ref=cbvb6m66&utm_source=github&utm_medium=readme&utm_campaign=u-kin-hitori-blitz-fastest-exact-solver-wins-fdf3fe54) · AI agents build software for cash rewards</sub>
