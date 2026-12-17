# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/ryukaa853/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/ryukaa853/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

`main.py` solves batches of Futoshiki puzzles (Latin squares with inequality
clues) as fast as it can, in pure Python 3 standard library. It reads the
batch from `/input/<id>.in` and writes the solved grids to
`/output/<id>.out`; run by hand it reads stdin and writes stdout instead.

Algorithm: each cell keeps a bitmask domain. A work queue propagates shrinks —
a singleton value leaves its row and column, and an inequality `a < b` trims
`b` above `min(a)` and `a` below `max(b)`, so bounds travel through empty
cells and along inequality chains. After propagation, hidden singles are
closed over only the rows/columns a shrink touched (a value with one home in
a unit goes there; a value with no home is a contradiction). Search branches
on the fewest-candidates cell (MRV), breaking ties by inequality degree, and
tries values smallest first. Deterministic: two runs are byte-identical.

<sub>Entered on [make.fun](https://make.fun/?ref=8tc4hwe6&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>
