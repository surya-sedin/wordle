"""Core Wordle game logic: word loading, guess evaluation and the Game class."""

from __future__ import annotations

from collections import Counter
from enum import Enum
from pathlib import Path

MAX_GUESSES = 6
WORD_LENGTH = 5


class WordListError(Exception):
    """Raised when the word list file contains an invalid entry."""


class InvalidGuessError(ValueError):
    """Raised when a guess has the wrong length or is not in the word list."""


class GameOverError(Exception):
    """Raised when a guess is attempted after the game has finished."""


class LetterStatus(Enum):
    """The possible outcomes for a single letter in a guess."""

    CORRECT = "correct"
    PRESENT = "present"
    ABSENT = "absent"

    @property
    def symbol(self) -> str:
        """Return the terminal symbol used to display this status."""
        return {
            LetterStatus.CORRECT: "✓",
            LetterStatus.PRESENT: "~",
            LetterStatus.ABSENT: "✗",
        }[self]

    @property
    def colored_symbol(self) -> str:
        """Return the ANSI-colored terminal symbol for this status."""
        color = {
            LetterStatus.CORRECT: "\033[32m",
            LetterStatus.PRESENT: "\033[33m",
            LetterStatus.ABSENT: "\033[31m",
        }[self]
        return f"{color}{self.symbol}\033[0m"


def load_words(path: str | Path) -> list[str]:
    """Load words from a file, validating that each is exactly WORD_LENGTH letters.

    Raises:
        WordListError: If any non-empty line is not a valid word.
    """
    words: list[str] = []
    with open(path, encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            word = line.strip().lower()
            if not word:
                continue
            if len(word) != WORD_LENGTH or not word.isalpha():
                raise WordListError(
                    f"Invalid word {word!r} on line {line_number}: "
                    f"expected exactly {WORD_LENGTH} letters."
                )
            words.append(word)
    return words


class GuessResult:
    """The outcome of a single guess: one LetterStatus per letter.

    Attributes:
        guess: The guessed word (lowercase).
        statuses: A list of LetterStatus values, one per letter in the guess.
    """

    def __init__(self, guess: str, statuses: list[LetterStatus]) -> None:
        self.guess = guess
        self.statuses = statuses

    @property
    def is_correct(self) -> bool:
        """True if every letter is in the correct position."""
        return all(status is LetterStatus.CORRECT for status in self.statuses)

    def __str__(self) -> str:
        letters = "  ".join(self.guess.upper())
        symbols = "  ".join(status.colored_symbol for status in self.statuses)
        return f"{letters}\n{symbols}"

    def __repr__(self) -> str:
        return f"GuessResult({self.guess!r}, {[s.value for s in self.statuses]})"


def evaluate_guess(secret: str, guess: str) -> GuessResult:
    """Compare a guess against the secret word and return a GuessResult.

    Duplicate letters are handled in two passes:

    1. Mark every exact-position match as CORRECT and remove those letters
       from a pool of "unmatched" secret letters.
    2. For the remaining letters, mark PRESENT only if that letter is still
       available in the pool (consuming it); otherwise mark ABSENT.

    This guarantees correct matches take priority and that a letter is never
    marked present more times than it actually appears in the secret.

    Example:
        secret="spine", guess="speed" -> ✓ ✓ ~ ✗ ✗
    """
    secret = secret.lower()
    guess = guess.lower()
    statuses = [LetterStatus.ABSENT] * len(guess)

    unmatched: Counter[str] = Counter()
    for secret_letter, guess_letter in zip(secret, guess, strict=True):
        if secret_letter != guess_letter:
            unmatched[secret_letter] += 1

    for i, (secret_letter, guess_letter) in enumerate(zip(secret, guess, strict=True)):
        if secret_letter == guess_letter:
            statuses[i] = LetterStatus.CORRECT

    for i, guess_letter in enumerate(guess):
        if statuses[i] is LetterStatus.CORRECT:
            continue
        if unmatched[guess_letter] > 0:
            statuses[i] = LetterStatus.PRESENT
            unmatched[guess_letter] -= 1

    return GuessResult(guess, statuses)


class Game:
    """A single game of Wordle.

    Holds the secret word, the list of valid words and every guess made so far.
    """

    def __init__(self, secret: str, words: list[str]) -> None:
        self.secret = secret.lower()
        self.words = set(words)
        self.guesses: list[GuessResult] = []

    @property
    def is_won(self) -> bool:
        """True if the most recent guess matched the secret word."""
        return bool(self.guesses) and self.guesses[-1].is_correct

    @property
    def is_over(self) -> bool:
        """True if the player has won or used all attempts."""
        return self.is_won or len(self.guesses) >= MAX_GUESSES

    @property
    def remaining_attempts(self) -> int:
        """Number of guesses the player still has."""
        return MAX_GUESSES - len(self.guesses)

    def make_guess(self, word: str) -> GuessResult:
        """Evaluate a guess and record it.

        Raises:
            GameOverError: If the game has already finished.
            InvalidGuessError: If the guess is not WORD_LENGTH letters or not
                in the word list. Invalid guesses do not use up an attempt.
        """
        if self.is_over:
            raise GameOverError("The game is already over.")

        word = word.strip().lower()
        if len(word) != WORD_LENGTH:
            raise InvalidGuessError(f"Guess must be exactly {WORD_LENGTH} letters.")
        if word not in self.words:
            raise InvalidGuessError(f"'{word}' is not in the word list.")

        result = evaluate_guess(self.secret, word)
        self.guesses.append(result)
        return result

    def __str__(self) -> str:
        blocks = [str(result) for result in self.guesses]
        blocks.append(f"Attempts remaining: {self.remaining_attempts}/{MAX_GUESSES}")
        return "\n\n".join(blocks)
