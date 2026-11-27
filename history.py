"""Persistent game history and statistics."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULT_HISTORY_FILE = Path("history.json")


class GameHistory:
    """Loads, stores and summarises completed games from a JSON file.

    Each record has the keys: won (bool), attempts (int), word (str).
    """

    def __init__(self, path: str | Path = DEFAULT_HISTORY_FILE) -> None:
        self.path = Path(path)
        self.games: list[dict[str, Any]] = []
        self.load()

    def load(self) -> None:
        """Load games from disk, creating the file if it does not exist."""
        if not self.path.exists():
            self.games = []
            self.save()
            return
        try:
            with open(self.path, encoding="utf-8") as file:
                data = json.load(file)
            self.games = data if isinstance(data, list) else []
        except json.JSONDecodeError:
            # Corrupt file: start fresh rather than crash the game.
            self.games = []

    def save(self) -> None:
        """Write all games to disk."""
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump(self.games, file, indent=2)

    def record_game(self, won: bool, attempts: int, word: str) -> None:
        """Record a completed game and save it immediately."""
        self.games.append({"won": won, "attempts": attempts, "word": word})
        self.save()

    @property
    def total_games(self) -> int:
        """Total number of games played."""
        return len(self.games)

    @property
    def total_wins(self) -> int:
        """Total number of games won."""
        return sum(1 for game in self.games if game["won"])

    @property
    def win_percentage(self) -> float:
        """Percentage of games won (0.0 if no games played)."""
        if not self.games:
            return 0.0
        return self.total_wins / self.total_games * 100

    @property
    def current_streak(self) -> int:
        """Consecutive wins ending at the most recent game."""
        streak = 0
        for game in reversed(self.games):
            if not game["won"]:
                break
            streak += 1
        return streak

    @property
    def best_streak(self) -> int:
        """Longest run of consecutive wins ever recorded."""
        best = 0
        running = 0
        for game in self.games:
            running = running + 1 if game["won"] else 0
            best = max(best, running)
        return best
