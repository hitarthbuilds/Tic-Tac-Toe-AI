# Tic-Tac-Toe AI

A small Python game project growing from its original Tkinter prototype into a dependable, reusable game engine and AI.

## Play

The original desktop interface is still available:

    python Tic-Tac-Toe-AI.py

The new terminal game runs on Python 3.10 or newer and uses only the standard library:

    python -m tictactoe

Choose X or O when prompted. Enter a square number from 1 to 9:

    1 | 2 | 3
    --+---+--
    4 | 5 | 6
    --+---+--
    7 | 8 | 9

The computer uses minimax search and plays optimally.

## Install as a command

    python -m pip install -e .
    tictactoe

## Engine API

The engine is independent of Tkinter and the terminal UI:

    from tictactoe import GameState, Player

    game = GameState.new(starting_player=Player.X)
    game = game.play(4)  # zero-based square index
    print(game.outcome)

Moves use zero-based indexes in Python (0 through 8). The command-line interface translates the human-friendly square numbers 1 through 9.

GameState is immutable. A legal move returns a new state; invalid, occupied, out-of-range, and post-game moves raise InvalidMoveError. The AI exposes choose_move(game) and returns a legal zero-based square index.

## Development

The project currently has no runtime dependencies. The package is designed so future interfaces, replay tools, and tournament features can reuse the same rules and strategy code.
