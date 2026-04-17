"""Utility functions: old-style state conversion and model persistence."""

from __future__ import annotations

import pickle
from pathlib import Path


HUMAN = "X"
AGENT = "O"


def board_to_state(board: list[str]) -> tuple[int, ...]:
    """Old-project compatible encoding.

    - AGENT 'O' -> 1
    - HUMAN 'X' -> -1
    - empty ' ' -> 0
    """
    state = []
    for cell in board:
        if cell == AGENT:
            state.append(1)
        elif cell == HUMAN:
            state.append(-1)
        else:
            state.append(0)
    return tuple(state)


def state_to_board(state: tuple[int, ...]) -> list[str]:
    board = []
    for v in state:
        if v == 1:
            board.append(AGENT)
        elif v == -1:
            board.append(HUMAN)
        else:
            board.append(" ")
    return board


def board_to_player_state(board: list[str], current_player: str) -> tuple[int, ...]:
    """Old-project perspective logic using numeric sign flip.
    Base state uses O=+1, X=-1. When X is current player, multiply by -1.
    """
    base_state = board_to_state(board)
    if current_player == AGENT:  # O turn
        return base_state
    return tuple(-v for v in base_state)

def save_q_table(q_table: dict, n: int, base_dir: Path) -> Path:
    base_dir.mkdir(parents=True, exist_ok=True)
    path = base_dir / f"q_table_{n}x{n}.pkl"
    with path.open("wb") as f:
        pickle.dump(q_table, f)
    return path


def load_q_table(n: int, base_dir: Path) -> dict:
    path = base_dir / f"q_table_{n}x{n}.pkl"
    if not path.exists():
        return {}
    with path.open("rb") as f:
        return pickle.load(f)
