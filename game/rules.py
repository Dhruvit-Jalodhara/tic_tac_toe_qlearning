"""Rules and reward helpers for generic N x N Tic-Tac-Toe."""

from __future__ import annotations

from functools import lru_cache


@lru_cache(maxsize=None)
def winning_lines(n: int) -> tuple[tuple[int, ...], ...]:
    lines : list[tuple[int, ...]] = []

    # Rows
    for r in range(n):
        lines.append(tuple(r * n + c for c in range(n)))

    # Columns
    for c in range(n):
        lines.append(tuple(r * n + c for r in range(n)))

    # Main diagonal
    lines.append(tuple(i * n + i for i in range(n)))

    # Anti-diagonal
    lines.append(tuple(i * n + (n - 1 - i) for i in range(n)))

    return tuple(lines)


def check_winner(board: list[str], n: int, player: str) -> bool:
    for line in winning_lines(n):
        if all(board[idx] == player for idx in line):
            return True
    return False


def is_draw(board: list[str]) -> bool:
    return " " not in board


def heuristic_progress_reward(board: list[str], n: int, player: str, opponent: str) -> float:
    """
    Dense reward for partial progress on larger boards.
    - Positive if player builds uncontested k-in-a-row (k < n).
    - Negative if opponent builds uncontested k-in-a-row.
    """
    score = 0.0

    for line in winning_lines(n):
        line_values = [board[idx] for idx in line]
        p_count = line_values.count(player)
        o_count = line_values.count(opponent)

        if o_count == 0 and 1 < p_count < n:
            score += 0.1 * (p_count - 1) / (n - 1)

        if p_count == 0 and 1 < o_count < n:
            score -= 0.1 * (o_count - 1) / (n - 1)

    # Keep dense rewards bounded so win/loss rewards stay dominant.
    return max(-0.5, min(0.5, score))
