"""Tests for the Wordle game logic."""

import pytest
from game import (
    MAX_GUESSES,
    Game,
    GameOverError,
    InvalidGuessError,
    LetterStatus,
    evaluate_guess,
)

CORRECT = LetterStatus.CORRECT
PRESENT = LetterStatus.PRESENT
ABSENT = LetterStatus.ABSENT

WORDS = ["spine", "speed", "crane", "stone", "apple"]


def test_evaluate_guess_fully_correct() -> None:
    result = evaluate_guess("spine", "spine")
    assert result.statuses == [CORRECT] * 5
    assert result.is_correct


def test_evaluate_guess_mixed() -> None:
    # secret: crane,
    # guess: stone -> s,t,o absent; n present? no: n is at index 3 in both
    result = evaluate_guess("crane", "stone")
    assert result.statuses == [ABSENT, ABSENT, ABSENT, CORRECT, CORRECT]


def test_evaluate_guess_mixed_with_present() -> None:
    result = evaluate_guess("crane", "nacre")
    assert result.statuses == [PRESENT, PRESENT, PRESENT, PRESENT, CORRECT]


def test_evaluate_guess_duplicate_letters() -> None:
    # SPINE has one E: first E is present, second E is absent.
    result = evaluate_guess("spine", "speed")
    assert result.statuses == [CORRECT, CORRECT, PRESENT, ABSENT, ABSENT]


def test_evaluate_guess_correct_beats_present() -> None:
    # Secret has one E at the end; the correct E must win over the earlier E.
    result = evaluate_guess("spine", "eerie")
    assert result.statuses[4] is CORRECT
    assert result.statuses[0] is ABSENT
    assert result.statuses[1] is ABSENT


def test_make_guess_rejects_word_not_in_list() -> None:
    game = Game("spine", WORDS)
    with pytest.raises(InvalidGuessError):
        game.make_guess("zzzzz")


def test_make_guess_rejects_wrong_length() -> None:
    game = Game("spine", WORDS)
    with pytest.raises(InvalidGuessError):
        game.make_guess("spin")


def test_invalid_guess_does_not_use_attempt() -> None:
    game = Game("spine", WORDS)
    with pytest.raises(InvalidGuessError):
        game.make_guess("zzzzz")
    assert game.remaining_attempts == MAX_GUESSES


def test_is_won_after_correct_guess() -> None:
    game = Game("spine", WORDS)
    game.make_guess("spine")
    assert game.is_won
    assert game.is_over


def test_is_over_after_max_failed_guesses() -> None:
    game = Game("spine", WORDS)
    for _ in range(MAX_GUESSES):
        game.make_guess("crane")
    assert game.is_over
    assert not game.is_won


def test_make_guess_rejected_when_game_over() -> None:
    game = Game("spine", WORDS)
    game.make_guess("spine")
    with pytest.raises(GameOverError):
        game.make_guess("crane")


def test_colored_symbols() -> None:
    assert CORRECT.colored_symbol == "\033[32m✓\033[0m"
    assert PRESENT.colored_symbol == "\033[33m~\033[0m"
    assert ABSENT.colored_symbol == "\033[31m✗\033[0m"


def test_guess_result_str_uses_colored_symbols() -> None:
    result = evaluate_guess("spine", "speed")
    expected_symbols = "  ".join(
        [
            CORRECT.colored_symbol,
            CORRECT.colored_symbol,
            PRESENT.colored_symbol,
            ABSENT.colored_symbol,
            ABSENT.colored_symbol,
        ]
    )
    assert str(result) == f"S  P  E  E  D\n{expected_symbols}"
