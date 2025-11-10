#!/usr/bin/env python3
"""Executa o pipeline de métricas e gera rankings de palavras iniciais."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.metrics import (
    compute_entropy_table,
    compute_letter_frequencies,
    compute_positional_frequencies,
    load_clean_words,
)

REPORTS_DIR = Path("reports")


def save_letter_stats(words: list[str]) -> None:
    """Gera arquivos auxiliares com estatísticas de letras."""

    letter_freq = compute_letter_frequencies(words)
    if not letter_freq:
        return
    letter_series = pd.Series(letter_freq, name="frequency").sort_values(ascending=False)
    letter_series.to_csv(REPORTS_DIR / "letter_frequencies.csv", header=True)

    positional = compute_positional_frequencies(words)
    if positional:
        pos_df = (
            pd.DataFrame(positional)
            .T.fillna(0)
            .rename_axis("letter")
        )
        pos_df.to_csv(REPORTS_DIR / "positional_frequencies.csv")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--wordlist",
        type=Path,
        default=Path("data/interim/termo_words_clean.csv"),
        help="Arquivo CSV com a coluna 'normalized' usada como lista de palpites.",
    )
    parser.add_argument(
        "--solutions",
        type=Path,
        default=None,
        help="Wordlist a ser tratada como conjunto de respostas (default: mesma da lista).",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=20,
        help="Quantidade de melhores palavras para exportar separadamente.",
    )
    parser.add_argument(
        "--bottom",
        type=int,
        default=20,
        help="Quantidade de piores palavras para exportar separadamente.",
    )
    args = parser.parse_args()

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    guesses_df = load_clean_words(args.wordlist)
    solutions_df = load_clean_words(args.solutions) if args.solutions else guesses_df

    guesses = guesses_df["normalized"].tolist()
    solutions = solutions_df["normalized"].tolist()

    save_letter_stats(solutions)

    entropy_df = compute_entropy_table(guesses, solutions)
    merged = guesses_df.merge(entropy_df, left_on="normalized", right_on="word", how="left").drop(columns=["word"])
    ranked = merged.sort_values("entropy_bits", ascending=False)

    output_path = REPORTS_DIR / "starter_metrics.csv"
    ranked.to_csv(output_path, index=False)

    top_n = ranked.head(args.top)
    bottom_n = ranked.tail(args.bottom)
    top_n.to_csv(REPORTS_DIR / "best_starters.csv", index=False)
    bottom_n.to_csv(REPORTS_DIR / "worst_starters.csv", index=False)

    print("Total de palavras avaliadas:", len(ranked))
    print("Melhores palavras (top {}):".format(args.top))
    print(top_n[["normalized", "entropy_bits", "unique_letters", "vowel_count"]])
    print("Piores palavras (bottom {}):".format(args.bottom))
    print(bottom_n[["normalized", "entropy_bits", "unique_letters", "vowel_count"]])


if __name__ == "__main__":
    main()
