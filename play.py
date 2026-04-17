"""Human vs AI play mode for generic N x N Tic-Tac-Toe."""

from __future__ import annotations

import argparse
from pathlib import Path

from agents.q_agent import QLearningAgent
from game.board import available_actions, create_board, make_move, print_board
from game.rules import check_winner, is_draw
from utils import load_q_table


AI_PLAYER = "O"
HUMAN_PLAYER = "X"
VALID_SIZES = (3, 4, 5, 6)


def ask_board_size() -> int:
    print("Choose board size to play:")
    print("1) 3x3")
    print("2) 4x4")
    print("3) 5x5")
    print("4) 6x6")

    mapping = {"1": 3, "2": 4, "3": 5, "4": 6}
    while True:
        choice = input("Enter choice (1-4): ").strip()
        if choice in mapping:
            return mapping[choice]
        print("Invalid choice. Please enter 1, 2, 3, or 4.")


def ask_human_move(board: list[str], n: int) -> int:
    actions = set(available_actions(board))
    while True:
        raw = input(f"Enter move (row col) from 1..{n}, e.g. '1 1': ").strip()
        try:
            r_s, c_s = raw.split()
            r = int(r_s) - 1
            c = int(c_s) - 1
            idx = r * n + c
            if idx in actions:
                return idx
        except Exception:
            pass
        print("Invalid input/move. Try again.")


def play(n: int, model_dir: Path) -> None:
    board = create_board(n)

    agent = QLearningAgent(epsilon=0.0)
    agent.q_table = load_q_table(n, model_dir)

    if not agent.q_table:
        print(f"No Q-table found for {n}x{n} in {model_dir}. Train first.")
        return

    current = HUMAN_PLAYER

    while True:
        print_board(board, n)

        if current == HUMAN_PLAYER:
            action = ask_human_move(board, n)
        else:
            actions = available_actions(board)
            action, _, _ = agent.select_action(board, actions, AI_PLAYER, n)
            print(f"AI move: row {action // n + 1}, col {action % n + 1}")

        valid = make_move(board, action, current)
        if not valid:
            print(f"Invalid move by {current}. Game aborted.")
            break

        if check_winner(board, n, current):
            print_board(board, n)
            print("AI wins!" if current == AI_PLAYER else "Human wins!")
            break

        if is_draw(board):
            print_board(board, n)
            print("Draw.")
            break

        current = HUMAN_PLAYER if current == AI_PLAYER else AI_PLAYER


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Play against trained Q-learning Tic-Tac-Toe AI")
    parser.add_argument("--size", type=int, default=None, help="Board size N (3,4,5,6). If not provided, asks interactively.")
    parser.add_argument(
        "--model-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "models",
        help="Directory containing per-size q_table files",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    n = args.size if args.size in VALID_SIZES else ask_board_size()
    play(n, args.model_dir)
