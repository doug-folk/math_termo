"""Funções de análise estatística e informacional para o Termo."""
from __future__ import annotations

from collections import Counter
from math import log2
from pathlib import Path
from typing import Dict, Iterable, List, Sequence

import pandas as pd

from .termo_engine import score_guess

DEFAULT_CLEAN_CSV = Path("data/interim/termo_words_clean.csv")


def load_clean_words(path: Path = DEFAULT_CLEAN_CSV) -> pd.DataFrame:
    """Carrega a wordlist processada e valida colunas esperadas."""

    if not path.exists():
        raise FileNotFoundError(
            f"Wordlist limpa não encontrada em {path}. Rode scripts/prepare_data.py antes."
        )
    df = pd.read_csv(path)
    if "normalized" not in df.columns:
        raise ValueError("Arquivo de wordlist não contém coluna 'normalized'.")
    return df


def compute_letter_frequencies(words: Sequence[str]) -> Dict[str, float]:
    """Retorna a frequência relativa de cada letra em toda a lista."""

    if not words:
        return {}

    counts = Counter("".join(words))
    total = len(words) * len(words[0])
    return {letter: count / total for letter, count in counts.items()}


def compute_positional_frequencies(words: Sequence[str]) -> List[Dict[str, float]]:
    """Calcula distribuição de letras por posição (0-4)."""

    if not words:
        return []

    word_len = len(words[0])
    counters = [Counter() for _ in range(word_len)]
    for word in words:
        for idx, ch in enumerate(word):
            counters[idx][ch] += 1

    total = len(words)
    return [{letter: count / total for letter, count in counter.items()} for counter in counters]


def entropy_for_word(word: str, solutions: Sequence[str]) -> float:
    """Calcula a entropia esperada de um palpite considerando todas as soluções."""

    if not solutions:
        raise ValueError("Lista de soluções vazia ao calcular entropia.")

    pattern_counts: Dict[str, int] = Counter()
    for secret in solutions:
        pattern = score_guess(secret, word)
        pattern_counts[pattern] += 1

    total = len(solutions)
    entropy = 0.0
    for count in pattern_counts.values():
        probability = count / total
        entropy -= probability * log2(probability)
    return entropy


def compute_entropy_table(
    words: Sequence[str], solutions: Sequence[str] | None = None
) -> pd.DataFrame:
    """Calcula a entropia para cada palavra e retorna um DataFrame."""

    if solutions is None:
        solutions = words

    records = []
    for word in words:
        entropy_bits = entropy_for_word(word, solutions)
        records.append({"word": word, "entropy_bits": entropy_bits})

    return pd.DataFrame(records)
