"""Self-play training for N x N Tic-Tac-Toe using tabular Q-learning."""

from __future__ import annotations

import argparse
from pathlib import Path

from agents.q_agent import QLearningAgent
from game.board import available_actions, create_board, make_move
from game.rules import check_winner, heuristic_progress_reward, is_draw
from utils import load_q_table, save_q_table


DEFAULT_SIZES = (3, 4, 5, 6)


def model_file_path(n: int, model_dir: Path) -> Path:
    return model_dir / f"q_table_{n}x{n}.pkl"


def train_one_size(
    n: int,
    episodes: int,
    alpha: float,
    gamma: float,
    epsilon_start: float,
    epsilon_decay: float,
    epsilon_min: float,
    model_dir: Path,
) -> Path:
    agent = QLearningAgent(alpha=alpha, gamma=gamma, epsilon=epsilon_start)
    agent.q_table = load_q_table(n, model_dir)

    players = ("X", "O")

    for ep in range(1, episodes + 1):
        board = create_board(n)
        turn = 0

        # Keep last transition per player so terminal loss/draw can be assigned explicitly.
        last_transition: dict[str, tuple[tuple[int, ...], int] | None] = {"X": None, "O": None}

        while True:
            current = players[turn]
            opponent = players[1 - turn]
            actions = available_actions(board)

            if not actions:
                break

            action, state, c_action = agent.select_action(board, actions, current, n)

            if not make_move(board, action, current):
                # Invalid move should be strongly discouraged.
                agent.update(state, c_action, -5.0, None, [])
                break

            if check_winner(board, n, current):
                agent.update(state, c_action, 1.0, None, [])

                # Explicitly penalize opponent's previous decision if present.
                prev_op = last_transition[opponent]
                if prev_op is not None:
                    op_state, op_action = prev_op
                    agent.update(op_state, op_action, -1.0, None, [])
                break

            if is_draw(board):
                agent.update(state, c_action, 0.0, None, [])
                
                prev_op = last_transition[opponent]
                if prev_op is not None:
                    op_state, op_action = prev_op
                    agent.update(op_state, op_action, 0.0, None, [])
                break

            # Dense heuristic reward for partial progress / threat management.
            reward = heuristic_progress_reward(board, n, current, opponent)

            next_actions_orig = available_actions(board)
            next_state = agent.encode_state(board, opponent)
            next_actions = next_actions_orig

            agent.update(
                state,
                c_action,
                reward,
                next_state,
                next_actions,
                opponent_turn=True,
            )

            last_transition[current] = (state, c_action)
            turn = 1 - turn

        agent.epsilon = max(epsilon_min, agent.epsilon * epsilon_decay)

        if ep % max(1, episodes // 20) == 0:
            print(
                f"[{n}x{n}] Episode {ep}/{episodes} | epsilon={agent.epsilon:.4f} | q_states={len(agent.q_table)}"
            )

    save_path = save_q_table(agent.q_table, n, model_dir)
    print(f"Training complete for {n}x{n}. Saved model dataset: {save_path}")
    return save_path


def train_many_sizes(
    sizes: list[int],
    episodes: int,
    alpha: float,
    gamma: float,
    epsilon_start: float,
    epsilon_decay: float,
    epsilon_min: float,
    model_dir: Path,
    force_retrain: bool,
) -> None:
    model_dir.mkdir(parents=True, exist_ok=True)

    print(f"Training board sizes: {sizes}")
    for n in sizes:
        model_path = model_file_path(n, model_dir)

        if model_path.exists() and not force_retrain:
            print(f"\n===== Skipping {n}x{n} =====")
            print(f"Model already exists: {model_path}")
            continue

        print(f"\n===== Training {n}x{n} =====")
        if force_retrain and model_path.exists():
            print(f"Force retrain enabled. Existing model will be overwritten: {model_path}")

        train_one_size(
            n=n,
            episodes=episodes,
            alpha=alpha,
            gamma=gamma,
            epsilon_start=epsilon_start,
            epsilon_decay=epsilon_decay,
            epsilon_min=epsilon_min,
            model_dir=model_dir,
        )


def parse_sizes(raw: str) -> list[int]:
    sizes: list[int] = []
    for token in raw.split(","):
        token = token.strip()
        if not token:
            continue
        n = int(token)
        if n not in DEFAULT_SIZES:
            raise ValueError(f"Unsupported size: {n}. Allowed: {DEFAULT_SIZES}")
        sizes.append(n)
    if not sizes:
        raise ValueError("No valid sizes provided")
    return sizes


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train Q-learning Tic-Tac-Toe for N x N board")
    parser.add_argument(
        "--size",
        type=int,
        default=None,
        help="Train only one size (3,4,5,6). If omitted, trains all default sizes once.",
    )
    parser.add_argument(
        "--sizes",
        type=str,
        default="3,4,5,6",
        help="Comma-separated sizes for multi-size training (default: 3,4,5,6)",
    )
    parser.add_argument("--episodes", type=int, default=1000000, help="Training episodes per board size")
    parser.add_argument("--alpha", type=float, default=0.1)
    parser.add_argument("--gamma", type=float, default=0.95)
    parser.add_argument("--epsilon-start", type=float, default=1.0)
    parser.add_argument("--epsilon-decay", type=float, default=0.9990)
    parser.add_argument("--epsilon-min", type=float, default=0.05)
    parser.add_argument(
        "--model-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "models",
        help="Directory for per-size q_table files",
    )
    parser.add_argument(
        "--force-retrain",
        action="store_true",
        help="Retrain even if model file already exists",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    if args.size is not None:
        if args.size not in DEFAULT_SIZES:
            raise ValueError(f"--size must be one of {DEFAULT_SIZES}")
        selected_sizes = [args.size]
    else:
        selected_sizes = parse_sizes(args.sizes)

    train_many_sizes(
        sizes=selected_sizes,
        episodes=args.episodes,
        alpha=args.alpha,
        gamma=args.gamma,
        epsilon_start=args.epsilon_start,
        epsilon_decay=args.epsilon_decay,
        epsilon_min=args.epsilon_min,
        model_dir=args.model_dir,
        force_retrain=args.force_retrain,
    )
