from unittest import mock
import json

from passguard import (
#     StrengthScore,
#     generate_json,
#     has_upper,
#     has_lower,
#     has_digits,
#     has_special,
#     consecutive_pattern,
#     repeating_pattern,
#     check_length,
#     year_check,
#     keyboard_pattern,
#     check_pwned,
#     get_hash,
#     get_suffuxes,
    main,
)

from src.password_scorer import PasswordScores


def test_has_upper():
    assert PasswordScores("AaA").uppercase_score == True
    assert PasswordScores("a").uppercase_score == False
    assert PasswordScores("").uppercase_score == False
    assert PasswordScores("12&&2").uppercase_score == False


def test_has_lower():
    assert PasswordScores("AaA").lowercase_score == True
    assert PasswordScores("A").lowercase_score == False
    assert PasswordScores("").lowercase_score == False
    assert PasswordScores("12&&2").lowercase_score == False


def test_has_digits():
    assert PasswordScores("A123A").digit_score == True
    assert PasswordScores("A").digit_score == False
    assert PasswordScores("").digit_score == False
    assert PasswordScores("q&*asfjadnkdjn)").digit_score == False


def test_has_special():
    assert PasswordScores("kasojf!oij").special_char_score == True
    assert PasswordScores("A").special_char_score == False
    assert PasswordScores("").special_char_score == False
    assert PasswordScores("122askabASJN").special_char_score == False


def test_consecutive_pattern():
    assert PasswordScores("ABCD").consecutive_pattern_score == -5
    assert PasswordScores("abcd").consecutive_pattern_score == -5
    assert PasswordScores("AbCd").consecutive_pattern_score == -5
    assert PasswordScores("1234").consecutive_pattern_score == -5
    assert PasswordScores("3210").consecutive_pattern_score == -5

    assert PasswordScores("asdapfofeke").consecutive_pattern_score == 0
    assert PasswordScores("").consecutive_pattern_score == 0


def test_repeating_pattern():
    assert PasswordScores("aaa").repeating_char == -5
    assert PasswordScores("babbbb").repeating_char == -5
    assert PasswordScores("BABBB").repeating_char == -5
    assert PasswordScores("12222345").repeating_char == -5
    assert PasswordScores("Hello!!!").repeating_char == -5

    assert PasswordScores("HHello1223!!").repeating_char == 0
    assert PasswordScores("").repeating_char == 0


def test_check_length():
    assert PasswordScores("").length_score == -2
    assert PasswordScores("a" * 2).length_score == -2
    assert PasswordScores("a" * 8).length_score == 0
    assert PasswordScores("a" * 9).length_score == 0
    assert PasswordScores("a" * 16).length_score == 2
    assert PasswordScores("a" * 18).length_score == 2


def test_year_check():
    assert PasswordScores("").year_check_score == False
    assert PasswordScores("abcd").year_check_score == False
    assert PasswordScores("1234").year_check_score == False

    assert PasswordScores("2004").year_check_score == -5
    assert PasswordScores("2032").year_check_score == -5
    assert PasswordScores("1984").year_check_score == -5


def test_keyboard_pattern():
    assert PasswordScores("asdfg").keyboard_pattern_score == -5
    assert PasswordScores("asjdjhasfjjnghjk").keyboard_pattern_score == -5
    assert PasswordScores("ajcywop[]a").keyboard_pattern_score == -5
    assert PasswordScores("a567").keyboard_pattern_score == -5

    assert PasswordScores("adgvdj").keyboard_pattern_score == False
    assert PasswordScores("").keyboard_pattern_score == False


def test_api_call():
    import passguard

    fake_response = {
        "e23bd5b727046a9e3b4b7db57bd8d6ee684".upper(): 2021671,
        "50b79973e5e455cb4101d0bda6847966c8b".upper(): 62082,
    }

    with mock.patch("src.utils.get_suffuxes", return_value=fake_response) as mock_patch:
        assert PasswordScores("pass").been_pwned == -2021671
        assert PasswordScores("abc123!").been_pwned == -62082
        assert PasswordScores("passguard_mock_test").been_pwned == 0

        assert mock_patch.call_count == 3


def test_main():
    password_report = main("Password2024!", json=True)
    assert password_report is not None

    strength = password_report.get("strength")
    score = password_report.get("scores")

    assert type(strength) == str
    assert type(score) == dict

    assert strength == "Weak"
    assert score.get("year_check_score") == -5
    assert score.get("common_password") == -5
