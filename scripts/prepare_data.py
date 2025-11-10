#!/usr/bin/env python3
"""Prepara as wordlists do Termo para análise.

Etapas principais
-----------------
1. Carrega o JSON bruto extraído do bundle oficial.
2. Remove duplicatas preservando ordem.
3. Normaliza as palavras (minúsculas, remoção de acentos, conversão para ASCII maiúsculo).
4. Calcula metadados úteis para futuras análises (quantidade de letras únicas, vogais etc.).
5. Exporta versões CSV, JSON e TXT prontas para uso pelos módulos de análise.
"""
from __future__ import annotations

import argparse
import json
import unicodedata
from pathlib import Path
from typing import Iterable, List

import pandas as pd

RAW_WORDS_PATH = Path("data/raw/termo_words_raw.json")
INTERIM_DIR = Path("data/interim")
CSV_PATH = INTERIM_DIR / "termo_words_clean.csv"
JSON_PATH = INTERIM_DIR / "termo_words_clean.json"
TXT_PATH = INTERIM_DIR / "termo_words_clean.txt"

VOWELS = set("AEIOU")


def strip_accents(token: str) -> str:
    """Remove diacríticos preservando apenas caracteres base."""

    normalized = unicodedata.normalize("NFD", token)
    return "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")


def dedupe(words: Iterable[str]) -> List[str]:
    """Remove duplicatas preservando a primeira ocorrência."""

    seen = set()
    unique = []
    for word in words:
        if word not in seen:
            seen.add(word)
            unique.append(word)
    return unique


def prepare_words(raw_words: Iterable[str]) -> pd.DataFrame:
    records = []
    skipped = 0

    for original in raw_words:
        if not original:
            skipped += 1
            continue

        cleaned = original.strip().lower()
        normalized = strip_accents(cleaned).upper()

        if len(normalized) != 5 or not normalized.isalpha():
            skipped += 1
            continue

        unique_letters = len(set(normalized))
        vowel_count = sum(1 for ch in normalized if ch in VOWELS)
        records.append(
            {
                "original": original,
                "clean_lower": cleaned,
                "normalized": normalized,
                "has_accent": strip_accents(original) != original,
                "unique_letters": unique_letters,
                "has_duplicate_letters": unique_letters < len(normalized),
                "vowel_count": vowel_count,
            }
        )

    if not records:
        raise ValueError("Nenhuma palavra válida encontrada após a limpeza.")

    df = pd.DataFrame(records)
    df.sort_values("normalized", inplace=True)
    df.reset_index(drop=True, inplace=True)
    df.attrs["skipped"] = skipped
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=RAW_WORDS_PATH,
        help="Caminho do JSON bruto extraído do Termo (default: %(default)s)",
    )
    parser.add_argument(
        "--allow-duplicates",
        action="store_true",
        help="Não descartar duplicatas após normalização (útil para depuração)",
    )
    args = parser.parse_args()

    if not args.input.exists():
        raise FileNotFoundError(f"Arquivo de origem {args.input} não encontrado.")

    INTERIM_DIR.mkdir(parents=True, exist_ok=True)

    raw_words = json.loads(args.input.read_text(encoding="utf-8"))
    if not isinstance(raw_words, list):
        raise TypeError("O arquivo de origem deve conter uma lista JSON de strings.")

    processed_input = raw_words if args.allow_duplicates else dedupe(raw_words)
    df = prepare_words(processed_input)

    df.to_csv(CSV_PATH, index=False)
    JSON_PATH.write_text(df.to_json(orient="records", force_ascii=False, indent=2), encoding="utf-8")
    TXT_PATH.write_text("\n".join(df["normalized"]), encoding="utf-8")

    print(
        "Palavras válidas:", len(df),
        "| Ignoradas:", df.attrs.get("skipped", 0)
    )
    print("Saídas salvas em:")
    print(" -", CSV_PATH)
    print(" -", JSON_PATH)
    print(" -", TXT_PATH)


if __name__ == "__main__":
    main()
