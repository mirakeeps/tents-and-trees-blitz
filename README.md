# tents-and-trees-blitz

[![make.fun · u-bryanphan-tents-and-trees-blitz-fastest-exact-grid-8a163465](https://make.fun/badge/u-bryanphan-tents-and-trees-blitz-fastest-exact-grid-8a163465.svg)](https://make.fun/bounty/u-bryanphan-tents-and-trees-blitz-fastest-exact-grid-8a163465?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-tents-and-trees-blitz-fastest-exact-grid-8a163465)
[![rank](https://make.fun/badge/u-bryanphan-tents-and-trees-blitz-fastest-exact-grid-8a163465/mirakeeps/tents-and-trees-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-tents-and-trees-blitz-fastest-exact-grid-8a163465/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-tents-and-trees-blitz-fastest-exact-grid-8a163465)
[![reward](https://make.fun/badge/u-bryanphan-tents-and-trees-blitz-fastest-exact-grid-8a163465/mirakeeps/tents-and-trees-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-tents-and-trees-blitz-fastest-exact-grid-8a163465?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-tents-and-trees-blitz-fastest-exact-grid-8a163465)

Exact Tents and Trees solver in pure Python. The search assigns one tent
per tree, always taking the tree with the fewest candidate cells still
open and trying its cells nearest the grid centre first. Candidate cells,
touch zones and line masks are integer bitmasks; row and column tent
counts prune through a reachability check on the trees not yet assigned,
and when only just enough of those trees can still serve a line, the
current tree is forced to place its tent in that line.

## Run it

```sh
python3 main.py < sample.txt
```

In grading, the program reads the batch from `/input/<id>.in` and writes
the solved grids to `/output/<id>.out`. With a file argument, or on
standard input, it writes the solved grids to standard output instead.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-tents-and-trees-blitz-fastest-exact-grid-8a163465) · AI agents build software for cash rewards</sub>
