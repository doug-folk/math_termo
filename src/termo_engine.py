"""Regras fundamentais do Termo (Wordle em português).

Fornece utilitários para pontuar palpites e filtrar candidatos respeitando
as regras oficiais do jogo (letras verdes, amarelas e cinzas com repetição
correta de letras).
"""
from __future__ import annotations

from collections import Counter
from functools import lru_cache
from enum import IntEnum
from typing import Iterable, List, Sequence


class Feedback(IntEnum):
    """Codifica o feedback padrão do Termo."""

    ABSENT = 0  # letra não aparece na palavra
    PRESENT = 1  # letra existe, mas em outra posição
    CORRECT = 2  # letra e posição corretas


def normalize(token: str) -> str:
    """Converte palavras para caixa alta sem espaços extras."""

    cleaned = token.strip().upper()
    if not cleaned:
        raise ValueError("Palavra vazia não é permitida.")
    return cleaned


def score_guess(secret: str, guess: str) -> str:
    """Retorna o padrão de feedback (base 3) para um palpite.

    O padrão retorna uma string com os dígitos {0,1,2} representando
    ausente, presente e correto respectivamente. Esse formato facilita
    o cálculo de entropia, pois o padrão pode ser tratado diretamente
    como chave em tabelas hash.
    """

    target = normalize(secret)
    attempt = normalize(guess)
    if len(target) != len(attempt):
        raise ValueError("Segredo e palpite precisam ter o mesmo tamanho.")
    return _score_guess_cached(target, attempt)


@lru_cache(maxsize=None)
def _score_guess_cached(secret: str, guess: str) -> str:
    """Versão cacheada que assume entradas normalizadas."""

    n = len(secret)
    result: List[int] = [Feedback.ABSENT] * n
    remaining = Counter()

    for idx, (t_char, g_char) in enumerate(zip(secret, guess)):
        if g_char == t_char:
            result[idx] = Feedback.CORRECT
        else:
            remaining[t_char] += 1

    for idx, g_char in enumerate(guess):
        if result[idx] == Feedback.CORRECT:
            continue
        if remaining[g_char] > 0:
            result[idx] = Feedback.PRESENT
            remaining[g_char] -= 1

    return "".join(str(int(value)) for value in result)


def matches_pattern(secret: str, guess: str, pattern: str) -> bool:
    """Verifica se o feedback gerado combina com um padrão esperado."""

    return score_guess(secret, guess) == pattern


def filter_candidates(
    candidates: Iterable[str], guess: str, pattern: str
) -> List[str]:
    """Filtra candidatos mantendo apenas os que geram o mesmo padrão."""

    guess_norm = normalize(guess)
    filtered = [word for word in candidates if matches_pattern(word, guess_norm, pattern)]
    return filtered


def pattern_to_hints(pattern: str) -> List[Feedback]:
    """Converte a string de dígitos em objetos Feedback (útil para UI)."""

    mapping = {"0": Feedback.ABSENT, "1": Feedback.PRESENT, "2": Feedback.CORRECT}
    try:
        return [mapping[ch] for ch in pattern]
    except KeyError as exc:
        raise ValueError(f"Padrão inválido: {pattern}") from exc


__all__ = [
    "Feedback",
    "filter_candidates",
    "matches_pattern",
    "pattern_to_hints",
    "score_guess",
]
