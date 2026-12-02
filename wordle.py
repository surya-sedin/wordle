"""Entry point for the command-line Wordle game."""

import random
from pathlib import Path

from game import (
    MAX_GUESSES,
    Game,
    GameOverError,
    InvalidGuessError,
    LetterStatus,
    WordListError,
    load_words,
)
from history import GameHistory

BASE_DIR = Path(__file__).parent
WORDS_FILE = BASE_DIR / "words.txt"
HISTORY_FILE = BASE_DIR / "history.json"


def print_stats(history: GameHistory) -> None:
    """Print the player's overall statistics."""
    print("\n--- Your stats ---")
    print(f"Games played:   {history.total_games}")
    print(f"Wins:           {history.total_wins}")
    print(f"Win percentage: {history.win_percentage:.0f}%")
    print(f"Current streak: {history.current_streak}")
    print(f"Best streak:    {history.best_streak}")


def play(game: Game) -> None:
    """Run the guess loop until the game is over."""
    while not game.is_over:
        print()
        print(game)
        guess = input("\nYour guess: ")
        try:
            game.make_guess(guess)
        except (InvalidGuessError, GameOverError) as error:
            print(f"Error: {error}")


def main() -> None:
    """Load words, play one round, then save and show stats."""
    try:
        words = load_words(WORDS_FILE)
    except (OSError, WordListError) as error:
        print(f"Could not load word list: {error}")
        return

    game = Game(random.choice(words), words)
    history = GameHistory(HISTORY_FILE)

    print("Welcome to Wordle! Guess the 5-letter word.")
    print(
        f"{LetterStatus.CORRECT.colored_symbol} = correct spot, "
        f"{LetterStatus.PRESENT.colored_symbol} = wrong spot, "
        f"{LetterStatus.ABSENT.colored_symbol} = not in word"
    )

    try:
        play(game)
    except (KeyboardInterrupt, EOFError):
        print("\nGame abandoned.")
        return

    print()
    print(game)
    if game.is_won:
        print(f"\nYou got it in {len(game.guesses)}/{MAX_GUESSES}!")
    else:
        print(f"\nThe word was {game.secret.upper()}")

    history.record_game(game.is_won, len(game.guesses), game.secret)
    print_stats(history)


if __name__ == "__main__":
    main()
