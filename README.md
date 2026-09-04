# Chess Engine

A Python chess engine using minimax search with alpha-beta pruning and iterative deepening. Built to experiment with different evaluation functions (balanced, aggressive, defensive, randomized) and compare how they perform against each other.

## How to Run

Play a game against the bot (or watch bot vs. bot):

```bash
./run.sh
```

This creates a virtualenv, installs dependencies, and starts `main.py`. You'll be asked to pick a color and set the bot's thinking time per move.

To run a batch of engine-vs-engine games and log results (used for the evaluation experiments):

```bash
python run_experiment.py
```

Games are saved as PGN files in `games/`, and experiment results are written to a CSV.

## Main Features

- **Minimax search with alpha-beta pruning** and **iterative deepening** (`engine.py`), so the bot always returns a move even if it runs out of time.
- **Quiescence search** to avoid misjudging positions mid-capture.
- **Multiple evaluation functions** — balanced, aggressive, defensive, and randomized — that can be swapped in per side to test different playstyles.
- **Game logging** — every game is saved as a PGN, viewable in any chess GUI or on Lichess.
- **Experiment runner** (`run_experiment.py`) to pit evaluation functions against each other over many games and collect win/loss/draw stats.
