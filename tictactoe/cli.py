"""Terminal interface for a human game against the optimal computer player."""

from __future__ import annotations

from .ai import choose_move
from .engine import GameState, GameStatus, InvalidMoveError, Player


def _render(state: GameState) -> str:
    symbols = [
        str(index + 1) if cell is None else cell.value
        for index, cell in enumerate(state.board)
    ]
    rows = [
        f" {symbols[offset]} | {symbols[offset + 1]} | {symbols[offset + 2]} "
        for offset in (0, 3, 6)
    ]
    return "\n--+---+--\n".join(rows)


def _choose_human_mark() -> Player | None:
    while True:
        try:
            answer = input("Play as X or O? [X]: ").strip().upper()
        except EOFError:
            return None
        if answer in ("", "X"):
            return Player.X
        if answer == "O":
            return Player.O
        print("Enter X or O.")


def _read_square() -> int | None:
    while True:
        try:
            answer = input("Choose a square (1-9): ").strip()
        except EOFError:
            return None
        if answer.isdecimal() and 1 <= int(answer) <= 9:
            return int(answer) - 1
        print("Enter a number from 1 to 9.")


def main() -> int:
    """Run one terminal game. Returns a process exit status."""
    print("Tic-Tac-Toe")
    human = _choose_human_mark()
    if human is None:
        print()
        return 0

    state = GameState.new(starting_player=Player.X)
    while not state.is_over:
        print()
        print(_render(state))
        if state.current_player is human:
            position = _read_square()
            if position is None:
                print()
                return 0
            try:
                state = state.play(position)
            except InvalidMoveError as error:
                print(error)
        else:
            position = choose_move(state)
            print(f"Computer chooses {state.current_player.value} at square {position + 1}.")
            state = state.play(position)

    print()
    print(_render(state))
    if state.outcome is GameStatus.DRAW:
        print("Draw.")
    else:
        print(f"{state.winner.value} wins.")
    return 0
