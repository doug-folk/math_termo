"""Simulador de partidas do Termo usando heurística baseada em entropia."""
from __future__ import annotations

import random
from collections import Counter
from dataclasses import dataclass
from typing import Dict, Iterable, List, Sequence

from .metrics import entropy_for_word
from .termo_engine import filter_candidates, score_guess


@dataclass
class SimulationStats:
    starter: str
    total_games: int
    successes: int
    failures: int
    failure_rate: float
    average_attempts: float | None
    distribution: Dict[int, int]


def _best_entropy_guess(candidates: Sequence[str]) -> str:
    """Seleciona o palpite com maior entropia dentro do subconjunto restante."""

    best_word = candidates[0]
    best_entropy = -1.0
    for word in candidates:
        entropy_bits = entropy_for_word(word, candidates)
        if entropy_bits > best_entropy or (
            entropy_bits == best_entropy and word < best_word
        ):
            best_entropy = entropy_bits
            best_word = word
    return best_word


def play_game(
    secret: str,
    starter: str,
    solutions: Sequence[str],
    max_attempts: int = 6,
) -> tuple[int | None, List[tuple[str, str]]]:
    """Executa uma partida completa retornando número de tentativas e histórico."""

    remaining = list(solutions)
    guess = starter
    history: List[tuple[str, str]] = []

    for attempt in range(1, max_attempts + 1):
        pattern = score_guess(secret, guess)
        history.append((guess, pattern))
        if pattern == "22222":
            return attempt, history

        remaining = filter_candidates(remaining, guess, pattern)
        if not remaining:
            break
        guess = remaining[0] if len(remaining) == 1 else _best_entropy_guess(remaining)

    return None, history


def simulate_starter(
    starter: str,
    solutions: Sequence[str],
    sample_size: int | None = None,
    seed: int | None = None,
    max_attempts: int = 6,
) -> SimulationStats:
    """Avalia um palpite inicial em todas (ou parte) das soluções."""

    pool = list(solutions)
    if sample_size is not None and sample_size < len(pool):
        rng = random.Random(seed)
        pool = rng.sample(pool, sample_size)

    starter_up = starter.strip().upper()

    distribution: Counter[int] = Counter()
    successes = 0
    total_attempts = 0

    for secret in pool:
        attempts, _history = play_game(secret, starter_up, solutions, max_attempts)
        if attempts is None:
            continue
        successes += 1
        distribution[attempts] += 1
        total_attempts += attempts

    failures = len(pool) - successes
    average_attempts = total_attempts / successes if successes else None
    failure_rate = failures / len(pool)

    return SimulationStats(
        starter=starter_up,
        total_games=len(pool),
        successes=successes,
        failures=failures,
        failure_rate=failure_rate,
        average_attempts=average_attempts,
        distribution=dict(sorted(distribution.items())),
    )
