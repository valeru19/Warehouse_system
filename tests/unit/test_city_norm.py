"""Нормализация названий городов: отображаемая подпись и ключ для сравнения."""

import pytest

from app.domain.city_norm import norm_city_key, norm_city_label


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Москва", "Москва"),
        ("  Москва  ", "Москва"),
        ("Санкт   Петербург", "Санкт Петербург"),
        ("Нижний\tНовгород", "Нижний Новгород"),
        ("Ростов-на-Дону\n", "Ростов-на-Дону"),
        ("", ""),
        ("   ", ""),
    ],
)
def test_norm_city_label_collapses_whitespace(raw: str, expected: str) -> None:
    assert norm_city_label(raw) == expected


def test_norm_city_key_is_case_insensitive() -> None:
    assert norm_city_key("МОСКВА") == norm_city_key("москва") == norm_city_key(" Москва ")


def test_norm_city_key_uses_casefold_not_lower() -> None:
    # casefold корректно сводит «ß» к «ss», а str.lower() — нет.
    assert norm_city_key("Straße") == norm_city_key("STRASSE")


def test_norm_city_key_keeps_word_boundaries() -> None:
    assert norm_city_key("Санкт-Петербург") != norm_city_key("СанктПетербург")
