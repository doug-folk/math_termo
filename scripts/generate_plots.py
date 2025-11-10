#!/usr/bin/env python3
"""Gera visualizações a partir dos relatórios CSV."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

REPORTS = Path("reports")
PLOTS_DIR = REPORTS / "figures"

sns.set_theme(style="whitegrid")
plt.rcParams.update({"figure.autolayout": True, "figure.dpi": 120})


def save_top_entropy_barplot(starter_metrics: Path, top_n: int = 10) -> None:
    df = pd.read_csv(starter_metrics).nlargest(top_n, "entropy_bits")
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.barplot(
        data=df,
        y="normalized",
        x="entropy_bits",
        palette="crest",
        ax=ax,
    )
    ax.set_xlabel("Entropia (bits)")
    ax.set_ylabel("Palavra")
    ax.set_title(f"Top {top_n} palavras iniciais por entropia")
    fig.savefig(PLOTS_DIR / "top_entropy_bar.png")
    plt.close(fig)


def save_entropy_histogram(starter_metrics: Path) -> None:
    df = pd.read_csv(starter_metrics)
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.histplot(df["entropy_bits"], bins=30, kde=True, color="#6C5B7B", ax=ax)
    ax.set_xlabel("Entropia (bits)")
    ax.set_ylabel("Quantidade de palavras")
    ax.set_title("Distribuição de entropia das palavras válidas")
    fig.savefig(PLOTS_DIR / "entropy_histogram.png")
    plt.close(fig)


def save_positional_heatmap(positional_csv: Path) -> None:
    df = pd.read_csv(positional_csv, index_col=0).T
    fig, ax = plt.subplots(figsize=(7, 3))
    sns.heatmap(
        df,
        cmap="rocket_r",
        ax=ax,
        cbar_kws={"label": "Probabilidade"},
    )
    ax.set_xlabel("Letra")
    ax.set_ylabel("Posição (0 → primeira letra)")
    ax.set_title("Frequência de letras por posição")
    fig.savefig(PLOTS_DIR / "positional_heatmap.png")
    plt.close(fig)


def save_distribution_bars(simulation_csv: Path) -> None:
    df = pd.read_csv(simulation_csv)
    distributions = []
    for _, row in df.iterrows():
        counts = json.loads(row["distribution"])
        for attempt, value in counts.items():
            distributions.append(
                {
                    "starter": row["starter"],
                    "attempt": int(attempt),
                    "games": value,
                }
            )
    dist_df = pd.DataFrame(distributions)
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.barplot(
        data=dist_df,
        x="attempt",
        y="games",
        hue="starter",
        ax=ax,
    )
    ax.set_xlabel("Tentativa")
    ax.set_ylabel("Quantidade de partidas resolvidas")
    ax.set_title("Distribuição de vitórias por tentativa")
    fig.savefig(PLOTS_DIR / "simulation_distribution.png")
    plt.close(fig)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--starter-metrics",
        type=Path,
        default=REPORTS / "starter_metrics.csv",
    )
    parser.add_argument(
        "--positional",
        type=Path,
        default=REPORTS / "positional_frequencies.csv",
    )
    parser.add_argument(
        "--simulation",
        type=Path,
        default=REPORTS / "simulation_summary.csv",
    )
    parser.add_argument("--top", type=int, default=10)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)

    if args.starter_metrics.exists():
        save_top_entropy_barplot(args.starter_metrics, args.top)
        save_entropy_histogram(args.starter_metrics)
    else:
        print(f"[aviso] {args.starter_metrics} não encontrado; pulei gráficos de entropia.")

    if args.positional.exists():
        save_positional_heatmap(args.positional)
    else:
        print(f"[aviso] {args.positional} não encontrado; sem heatmap de posições.")

    if args.simulation.exists():
        save_distribution_bars(args.simulation)
    else:
        print(f"[aviso] {args.simulation} não encontrado; sem gráfico de distribuição.")

    print("Gráficos salvos em", PLOTS_DIR)


if __name__ == "__main__":
    main()
