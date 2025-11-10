import pytest

from src.termo_engine import Feedback, filter_candidates, pattern_to_hints, score_guess


def test_score_guess_all_correct():
    assert score_guess("TERMO", "TERMO") == "22222"


def test_score_guess_mixed_feedback():
    assert score_guess("TERMO", "LIMAO") == "00102"


def test_score_guess_handles_repeated_letters():
    assert score_guess("BALAO", "AAAAB") == "02021"


def test_filter_candidates_keeps_only_matching_words():
    candidates = ["NAVIO", "NARIZ", "NOVIO", "NABLA"]
    pattern = score_guess("NAVIO", "NARIZ")
    filtered = filter_candidates(candidates, "nariz", pattern)
    assert filtered == ["NAVIO"]


def test_pattern_to_hints_converts_digits_to_enum():
    hints = pattern_to_hints("021")
    assert hints == [Feedback.ABSENT, Feedback.CORRECT, Feedback.PRESENT]


def test_pattern_to_hints_rejects_invalid_digit():
    with pytest.raises(ValueError):
        pattern_to_hints("031")
