from unittest import mock
import json

from passguard import (
    StrengthScore,
    generate_json,
    has_upper,
    has_lower,
    has_digits,
    has_special,
    consecutive_pattern,
    repeating_pattern,
    check_length,
    year_check,
    keyboard_pattern,
    check_pwned,
    get_hash,
    get_suffuxes,
    main,
)


def test_has_upper():
    assert has_upper("AaA") == True
    assert has_upper("a") == False
    assert has_upper("") == False
    assert has_upper("12&&2") == False


def test_has_lower():
    assert has_lower("AaA") == True
    assert has_lower("A") == False
    assert has_lower("") == False
    assert has_lower("12&&2") == False


def test_has_digits():
    assert has_digits("A123A") == True
    assert has_digits("A") == False
    assert has_digits("") == False
    assert has_digits("q&*asfjadnkdjn)") == False


def test_has_special():
    assert has_special("kasojf!oij") == True
    assert has_special("A") == False
    assert has_special("") == False
    assert has_special("122askabASJN") == False


def test_consecutive_pattern():
    assert consecutive_pattern("ABCD") == True
    assert consecutive_pattern("abcd") == True
    assert consecutive_pattern("AbCd") == True
    assert consecutive_pattern("1234") == True
    assert consecutive_pattern("3210") == True

    assert consecutive_pattern("asdapfofeke") == False
    assert consecutive_pattern("") == False


def test_repeating_pattern():
    assert repeating_pattern("aaa") == True
    assert repeating_pattern("babbbb") == True
    assert repeating_pattern("BABBB") == True
    assert repeating_pattern("12222345") == True
    assert repeating_pattern("Hello!!!") == True

    assert repeating_pattern("HHello1223!!") == False
    assert repeating_pattern("") == False


def test_check_length():
    assert check_length("") == -2
    assert check_length("a" * 2) == -2
    assert check_length("a" * 8) == 0
    assert check_length("a" * 9) == 0
    assert check_length("a" * 16) == 2
    assert check_length("a" * 18) == 2


def test_year_check():
    assert year_check("") == False
    assert year_check("abcd") == False
    assert year_check("1234") == False

    assert year_check("2004") == True
    assert year_check("2032") == True
    assert year_check("1984") == True


def test_keyboard_pattern():
    assert keyboard_pattern("asdfg") == True
    assert keyboard_pattern("asjdjhasfjjnghjk") == True
    assert keyboard_pattern("ajcywop[]a") == True
    assert keyboard_pattern("a567") == True

    assert keyboard_pattern("adgvdj") == False
    assert keyboard_pattern("") == False


def test_api_call():
    import passguard

    fake_response = {
        "e23bd5b727046a9e3b4b7db57bd8d6ee684".upper(): 2021671,
        "50b79973e5e455cb4101d0bda6847966c8b".upper(): 62082,
    }

    with mock.patch("passguard.get_suffuxes", return_value=fake_response) as mock_patch:
        assert check_pwned("pass") == 2021671
        assert check_pwned("abc123!") == 62082
        assert check_pwned("passguard_mock_test") is None

        assert mock_patch.call_count == 3


def test_main():
    password_report = main("Password2024!", json=True)
    assert password_report is not None

    strength = password_report.get("strength")
    score = password_report.get("scores")

    assert type(strength) == str
    assert type(score) == dict

    assert strength == "Weak"
    assert score.get("year_check") == -5
    assert score.get("common_password") == -5
