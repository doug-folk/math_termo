#!/usr/bin/env python3
"""Simula partidas completas para avaliar palavras iniciais do Termo."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.metrics import load_clean_words  # noqa: E402
from src.simulation import simulate_starter  # noqa: E402

REPORTS_DIR = Path("reports")


def resolve_default_starters(wordlist_path: Path) -> list[str]:
    """Obtém uma lista padrão de starters (top 5 do ranking gerado)."""

    best_path = REPORTS_DIR / "best_starters.csv"
    if best_path.exists():
        df = pd.read_csv(best_path)
        if "normalized" in df.columns:
            return df["normalized"].head(5).tolist()

    df_words = load_clean_words(wordlist_path)
    return df_words["normalized"].head(5).tolist()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--wordlist",
        type=Path,
        default=Path("data/interim/termo_words_clean.csv"),
        help="CSV com a coluna 'normalized' a ser usada como conjunto de soluções.",
    )
    parser.add_argument(
        "--starters",
        nargs="*",
        default=None,
        help="Palavras iniciais a testar. Caso omisso, usa top 5 do ranking.",
    )
    parser.add_argument(
        "--sample-size",
        type=int,
        default=None,
        help="Número de palavras a amostrar para acelerar a simulação (default: todas).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Semente para amostragem (usada apenas quando --sample-size está definido).",
    )
    parser.add_argument(
        "--max-attempts",
        type=int,
        default=6,
        help="Limite máximo de tentativas por partida.",
    )
    args = parser.parse_args()

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    solutions_df = load_clean_words(args.wordlist)
    solutions = solutions_df["normalized"].tolist()

    starters = [word.upper() for word in (args.starters or resolve_default_starters(args.wordlist))]

    rows = []
    for starter in starters:
        stats = simulate_starter(
            starter=starter,
            solutions=solutions,
            sample_size=args.sample_size,
            seed=args.seed,
            max_attempts=args.max_attempts,
        )
        avg = stats.average_attempts if stats.average_attempts is not None else float("nan")
        rows.append(
            {
                "starter": stats.starter,
                "total_games": stats.total_games,
                "successes": stats.successes,
                "failures": stats.failures,
                "failure_rate": stats.failure_rate,
                "average_attempts": stats.average_attempts,
                "distribution": json.dumps(stats.distribution, ensure_ascii=False),
            }
        )
        print(f"Starter {starter}: média {avg:.3f} tentativas | falha {stats.failure_rate:.2%}")
        print("Distribuição:", stats.distribution)

    summary_df = pd.DataFrame(rows).sort_values(["failure_rate", "average_attempts"])
    output_path = REPORTS_DIR / "simulation_summary.csv"
    summary_df.to_csv(output_path, index=False)
    print("Resumo salvo em", output_path)


if __name__ == "__main__":
    main()
