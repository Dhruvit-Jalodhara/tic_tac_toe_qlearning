# Tic-Tac-Toe Q-Learning (Scalable N x N)

Tabular Q-learning implementation that works with configurable board size `N`.

Supported sizes out of the box: **3x3, 4x4, 5x5, 6x6** (and any `N >= 3`, though large `N` grows quickly).

## Project Structure

```
tic_tac_toe_qlearning/
│
├── game/
│   ├── board.py
│   └── rules.py
├── agents/
│   └── q_agent.py
├── train.py
├── play.py
├── utils.py
└── README.md
```

## Design Notes

- **Algorithm**: pure tabular Q-learning (no deep learning).
- **State**: tuple(board) with symbols `'X'`, `'O'`, `' '`.
- **Action space**: empty board indices.
- **Optimization for larger boards**:
  - Stores only visited states in dictionary.
  - Symmetry reduction via 8 board transforms (rotations + reflections).
  - Invalid move penalty (`-5`).
  - Dense heuristic reward for partial progress/threats.

## Reward Scheme

- Win: `+1`
- Loss: `-1`
- Draw: `0`
- Invalid move: `-5`
- Intermediate heuristic reward from line progress/threats (bounded in `[-0.5, +0.5]`).

## Train

Run from this folder:

```bash
python3 train.py --size 3 --episodes 100000
python3 train.py --size 4 --episodes 200000
python3 train.py --size 5 --episodes 300000
python3 train.py --size 6 --episodes 500000
```

Models are saved as:

- `models/q_table_3x3.pkl`
- `models/q_table_4x4.pkl`
- `models/q_table_5x5.pkl`
- `models/q_table_6x6.pkl`

## Play

```bash
python3 play.py --size 3
python3 play.py --size 4
python3 play.py --size 5
python3 play.py --size 6
```

AI is `X`, human is `O`.

## Practical Notes on Memory

Tabular Q-learning can grow large for bigger boards.
Use these controls for stability:

- lower episodes while testing,
- tune epsilon decay,
- keep symmetry reduction enabled,
- train one board size at a time.
# tic_tac_toe_qlearning
