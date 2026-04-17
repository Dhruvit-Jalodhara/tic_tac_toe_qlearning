"""Small bridge for JavaFX frontend to query the trained Q-learning AI."""

from __future__ import annotations

import sys
from pathlib import Path
from agents.q_agent import QLearningAgent
from game.board import available_actions, make_move
from game.rules import check_winner, is_draw
from utils import load_q_table

AI_PLAYER = "O"
HUMAN_PLAYER = "X"
MODEL_DIR = Path(__file__).resolve().parent / "models"


def parse_board(board_text: str, size: int) -> list[str]:
    cells = board_text.split(",")
    if len(cells) != size * size:
        raise ValueError("Board cell count does not match size")

    board = []
    for cell in cells:
        token = cell.strip()
        if token in {"X", "O"}:
            board.append(token)
        else:
            board.append(" ")
    return board


def main() -> int:
    if len(sys.argv) != 3:
        print("ERROR: usage python3 ai_move.py <size> <board_csv>")
        return 1

    size = int(sys.argv[1])
    board = parse_board(sys.argv[2], size)

    if check_winner(board, size, HUMAN_PLAYER):
        print("STATUS:HUMAN_WIN")
        return 0

    if check_winner(board, size, AI_PLAYER):
        print("STATUS:AI_WIN")
        return 0

    if is_draw(board):
        print("STATUS:DRAW")
        return 0

    agent = QLearningAgent(epsilon=0.0)
    agent.q_table = load_q_table(size, MODEL_DIR)

    if not agent.q_table:
        print("ERROR: model not found")
        return 1

    actions = available_actions(board)
    if not actions:
        print("STATUS:DRAW")
        return 0

    action, _, _ = agent.select_action(board, actions, AI_PLAYER, size)
    make_move(board, action, AI_PLAYER)

    row = action // size
    col = action % size
    status = "CONTINUE"

    if check_winner(board, size, AI_PLAYER):
        status = "AI_WIN"
    elif is_draw(board):
        status = "DRAW"

    print(f"MOVE:{row},{col}:{status}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
