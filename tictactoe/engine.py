"""Immutable Tic-Tac-Toe rules and state transitions."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import TypeAlias


class Player(str, Enum):
    """A player mark used on the board."""

    X = "X"
    O = "O"

    @property
    def opponent(self) -> Player:
        """Return the other player."""
        return Player.O if self is Player.X else Player.X


class GameStatus(str, Enum):
    """The outcome of a game position."""

    ACTIVE = "active"
    DRAW = "draw"
    X_WON = "x_won"
    O_WON = "o_won"


class InvalidMoveError(ValueError):
    """Raised when a move cannot be applied to a game position."""


class InvalidGameStateError(ValueError):
    """Raised when a position violates the game's structural invariants."""


Board: TypeAlias = tuple[Player | None, ...]

WINNING_LINES: tuple[tuple[int, int, int], ...] = (
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
)


def winning_line(board: Board, player: Player) -> tuple[int, int, int] | None:
    """Return the first completed line for player, if one exists."""
    for line in WINNING_LINES:
        if all(board[index] is player for index in line):
            return line
    return None


def _winner(board: Board) -> Player | None:
    winners = [player for player in Player if winning_line(board, player) is not None]
    if len(winners) > 1:
        raise InvalidGameStateError("A valid game cannot have two winners.")
    return winners[0] if winners else None


@dataclass(frozen=True, slots=True)
class GameState:
    """An immutable position. Board indexes are zero-based, from left to right."""

    board: Board
    current_player: Player
    starting_player: Player = Player.X

    def __post_init__(self) -> None:
        if not isinstance(self.board, tuple) or len(self.board) != 9:
            raise InvalidGameStateError("The board must be a tuple of exactly nine cells.")
        if any(cell is not None and not isinstance(cell, Player) for cell in self.board):
            raise InvalidGameStateError("Each board cell must be empty, X, or O.")
        if not isinstance(self.current_player, Player) or not isinstance(
            self.starting_player, Player
        ):
            raise InvalidGameStateError("The current and starting players must be X or O.")

        first_count = self.board.count(self.starting_player)
        second_count = self.board.count(self.starting_player.opponent)
        if first_count not in (second_count, second_count + 1):
            raise InvalidGameStateError("The mark counts do not match a legal turn order.")

        expected_player = (
            self.starting_player
            if first_count == second_count
            else self.starting_player.opponent
        )
        if self.current_player is not expected_player:
            raise InvalidGameStateError("The current player does not match the mark counts.")

        winner = _winner(self.board)
        if winner is not None:
            if self.current_player is not winner.opponent:
                raise InvalidGameStateError("The winner must have made the most recent move.")
            winner_count = self.board.count(winner)
            other_count = self.board.count(winner.opponent)
            required_lead = 1 if winner is self.starting_player else 0
            if winner_count != other_count + required_lead:
                raise InvalidGameStateError("The winning mark counts are inconsistent.")

    @classmethod
    def new(cls, starting_player: Player = Player.X) -> GameState:
        """Create an empty game with the selected player to move first."""
        if not isinstance(starting_player, Player):
            raise ValueError("starting_player must be Player.X or Player.O")
        return cls(
            board=(None,) * 9,
            current_player=starting_player,
            starting_player=starting_player,
        )

    @property
    def outcome(self) -> GameStatus:
        """Return whether the position is active, drawn, or won."""
        winner = _winner(self.board)
        if winner is Player.X:
            return GameStatus.X_WON
        if winner is Player.O:
            return GameStatus.O_WON
        if all(cell is not None for cell in self.board):
            return GameStatus.DRAW
        return GameStatus.ACTIVE

    @property
    def winner(self) -> Player | None:
        """Return the winner, or None while active or drawn."""
        return _winner(self.board)

    @property
    def winning_line(self) -> tuple[int, int, int] | None:
        """Return the winning square indexes, or None when there is no winner."""
        winner = self.winner
        return winning_line(self.board, winner) if winner is not None else None

    @property
    def is_over(self) -> bool:
        """Whether no further moves are allowed."""
        return self.outcome is not GameStatus.ACTIVE

    @property
    def legal_moves(self) -> tuple[int, ...]:
        """Return available zero-based square indexes in stable board order."""
        if self.is_over:
            return ()
        return tuple(index for index, cell in enumerate(self.board) if cell is None)

    def play(self, position: int) -> GameState:
        """Return the state after the current player occupies position."""
        if isinstance(position, bool) or not isinstance(position, int):
            raise InvalidMoveError("A move must be an integer square index from 0 to 8.")
        if not 0 <= position < 9:
            raise InvalidMoveError("A move must be an integer square index from 0 to 8.")
        if self.is_over:
            raise InvalidMoveError("The game is already over.")
        if self.board[position] is not None:
            raise InvalidMoveError(f"Square {position} is already occupied.")

        next_board = list(self.board)
        next_board[position] = self.current_player
        return GameState(
            board=tuple(next_board),
            current_player=self.current_player.opponent,
            starting_player=self.starting_player,
        )
