"""Deterministic optimal-play strategy for Tic-Tac-Toe."""

from __future__ import annotations

from functools import lru_cache

from .engine import Board, GameState, Player, WINNING_LINES

# Prefer the center, then corners, then edges when moves have equal value.
_MOVE_ORDER = (4, 0, 2, 6, 8, 1, 3, 5, 7)


def _winning_player(board: Board) -> Player | None:
    for player in Player:
        if any(all(board[index] is player for index in line) for line in WINNING_LINES):
            return player
    return None


@lru_cache(maxsize=None)
def _minimax(board: Board, to_move: Player, root: Player, depth: int) -> int:
    winner = _winning_player(board)
    if winner is root:
        return 10 - depth
    if winner is root.opponent:
        return depth - 10
    if all(cell is not None for cell in board):
        return 0

    scores: list[int] = []
    for position in _MOVE_ORDER:
        if board[position] is not None:
            continue
        next_board = list(board)
        next_board[position] = to_move
        scores.append(_minimax(tuple(next_board), to_move.opponent, root, depth + 1))

    return max(scores) if to_move is root else min(scores)


def choose_move(state: GameState) -> int:
    """Choose an optimal legal move, returning its zero-based square index.

    The search prefers faster wins and delays forced losses. Equal-scoring moves
    use a fixed center/corner/edge order so identical positions are repeatable.
    """
    if state.is_over:
        raise ValueError("Cannot choose a move for a completed game.")

    player = state.current_player
    best_position: int | None = None
    best_score = -11
    for position in _MOVE_ORDER:
        if state.board[position] is not None:
            continue
        next_board = list(state.board)
        next_board[position] = player
        score = _minimax(tuple(next_board), player.opponent, player, 1)
        if score > best_score:
            best_position = position
            best_score = score

    if best_position is None:
        raise ValueError("No legal move is available in an active game.")
    return best_position
