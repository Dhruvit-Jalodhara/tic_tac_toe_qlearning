"""Board helpers for generic N x N Tic-Tac-Toe."""

from __future__ import annotations

from typing import List


def create_board(n: int) -> List[str]:
    return [" "] * (n * n)


def available_actions(board: list[str]) -> list[int]:
    return [idx for idx, cell in enumerate(board) if cell == " "]


def make_move(board: list[str], action: int, player: str) -> bool:
    if action < 0 or action >= len(board):
        return False
    if board[action] != " ":
        return False
    board[action] = player
    return True


def print_board(board: list[str], n: int) -> None:
    sep = "---" + "+---" * (n - 1)
    for r in range(n):
        row = " | ".join(board[r * n + c] for c in range(n))
        print(f" {row} ")
        if r < n - 1:
            print(sep)
    print()
