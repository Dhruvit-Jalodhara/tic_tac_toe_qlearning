"""Tabular Q-learning agent with old-style direct state/action mapping."""

from __future__ import annotations

import random

from utils import board_to_player_state


class QLearningAgent:
    def __init__(self, alpha: float = 0.1, gamma: float = 0.95, epsilon: float = 1.0):
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.q_table: dict[tuple[int, ...], dict[int, float]] = {}

    def get_q(self, state: tuple[int, ...], action: int) -> float:
        return self.q_table.get(state, {}).get(action, 0.0)

    def _ensure_state(self, state: tuple[int, ...]) -> dict[int, float]:
        if state not in self.q_table:
            self.q_table[state] = {}
        return self.q_table[state]

    def encode_state(self, board: list[str], current_player: str) -> tuple[int, ...]:
        return board_to_player_state(board, current_player)

    def select_action(
        self,
        board: list[str],
        actions: list[int],
        current_player: str,
        n: int,
    ) -> tuple[int, tuple[int, ...], int]:
        del n  # kept for API compatibility with callers
        state = self.encode_state(board, current_player)

        if random.random() < self.epsilon:
            action = random.choice(actions)
        else:
            q_vals = [self.get_q(state, a) for a in actions]
            max_q = max(q_vals)
            best = [a for a in actions if self.get_q(state, a) == max_q]
            action = random.choice(best)

        return action, state, action

    def update(
        self,
        state: tuple[int, ...],
        action: int,
        reward: float,
        next_state: tuple[int, ...] | None,
        next_actions: list[int],
        opponent_turn: bool = False,
    ) -> None:
        state_actions = self._ensure_state(state)
        old_q = state_actions.get(action, 0.0)

        if next_state is None or not next_actions:
            future_q = 0.0
        else:
            future_q = max(self.get_q(next_state, a) for a in next_actions)
            if opponent_turn:
                future_q = -future_q

        new_q = old_q + self.alpha * (reward + self.gamma * future_q - old_q)
        state_actions[action] = new_q
