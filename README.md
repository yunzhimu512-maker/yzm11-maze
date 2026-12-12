# 64-Maze Blitz: Fastest Python Solver Wins

An entry for the [make.fun](https://make.fun) bounty: **64-Maze Blitz: Fastest Python Solver Wins**.

[![badge](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/yunzhimu512-maker/yzm11-maze/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/yunzhimu512-maker/yzm11-maze/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

[Bounty page on make.fun](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

## What it does

`main.py` reads a batch of 2D grid mazes from `/input/<id>.in` and writes one
line per maze to `/output/<id>.out`: the minimum number of 4-directional steps
from `S` to `E`, or `-1` when unreachable.

Each maze is solved with one of two strategies, chosen by the open-cell
fraction:

1. **Bit-parallel BFS** for dense grids. The whole maze lives in one Python
   integer, one bit per cell plus a wall column of padding per row so the four
   shift directions never wrap around a row. A whole BFS layer is four shifts,
   one mask and one OR, all executed in C.
2. **Deque BFS** on a flat, border-padded grid for thin corridor mazes, where a
   layer-per-step BFS would spend one layer per corridor cell. Each open cell is
   visited exactly once.

Parsing is done with `bytes.translate` and `int(..., 2)`, so building the
open-cell bitmask is also C-speed.

## Run

```bash
python3 main.py
```

It reads the single file in `/input/`, writes the answer to `/output/`, and
falls back to standard input and output when `/input/` is empty (the sample in
the brief runs this way):

```bash
python3 main.py < sample.txt
```
