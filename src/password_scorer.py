from pathlib import Path

from . import utils

from typing import Literal
import json, math, re

type StrengthScore = Literal["Weak", "Medium", "Strong"]

default_wordlist = Path(__file__).resolve().parent.parent / "wordlist" / "password.txt"

class PasswordScores:
    def __init__(self, password: str) -> None:

        self.length_score = self.check_length(password)
        self.uppercase_score = self.has_upper(password)
        self.lowercase_score = self.has_lower(password)
        self.digit_score = self.has_digits(password)
        self.special_char_score = self.has_special(password)

        self.repeating_char = self.repeating_pattern(password) * -5
        self.consecutive_pattern_score = self.consecutive_pattern(password) * -5
        self.common_password = self.check_list(password, default_wordlist) * -2
        self.year_check_score = self.year_check(password) * -5
        self.keyboard_pattern_score = self.keyboard_pattern(password) * -5

        self.been_pwned = (self.check_pwned(password) or 0) * -1
        self.entropy_score = self.entropy_entropy(password)

    def to_dict(self) -> dict[str, dict[str, str | int] | str | int]:
        return {
            "Labels": {
                "total_score": self.total_score(),
                "label": self.strength_label(),
            }
        }

    def total_score(self) -> int:
        return sum(
            [
                self.length_score,
                self.uppercase_score,
                self.lowercase_score,
                self.digit_score,
                self.special_char_score,
                self.repeating_char,
                self.consecutive_pattern_score,
                self.common_password,
                self.year_check_score,
                self.been_pwned,
            ]
        )

    def strength_label(self) -> StrengthScore:
        return (
            "Strong"
            if self.total_score() == 6
            else "Medium" if self.total_score() > 2 else "Weak"
        )

    def has_upper(self, pw: str) -> bool:
        return any(c.isupper() for c in pw)

    def has_lower(self, pw: str) -> bool:
        return any(c.islower() for c in pw)

    def has_digits(self, pw: str) -> bool:
        return any(c.isdigit() for c in pw)

    def has_special(self, pw: str) -> bool:
        return len(pw) != 0 and not pw.isalnum()

    def check_length(self, pw: str) -> int:
        if len(pw) < 8:
            return -2
        if len(pw) < 16:
            return 0
        return 2

    def repeating_pattern(self, pw: str) -> bool:
        return re.search(r"(.)\1{2}", pw) is not None

    def consecutive_pattern(self, pw: str) -> bool:
        for i in range(len(pw) - 2):
            n1, n2, n3 = [ord(el.lower()) for el in pw[i : i + 3]]
            if (n1 + 1 == n2 and n2 + 1 == n3) or (n3 + 1 == n2 and n2 + 1 == n1):
                return True
        return False

    def year_check(self, pw: str) -> bool:
        # Checks for years between 1950 -> 2050
        matches = re.findall(r"(?=(\d{4}))", pw)
        if matches:
            return any(1950 <= int(match) <= 2050 for match in matches)
        return False

    def entropy_entropy(self, pw: str):
        # Assumes ascii only
        poolsize = 0
        if self.lowercase_score:
            poolsize += 26
        if self.uppercase_score:
            poolsize += 26
        if self.digit_score:
            poolsize += 10
        if self.special_char_score:
            poolsize += 32

        return int(len(pw) * math.log2(poolsize or 1))

    def keyboard_pattern(self, pw: str) -> bool:
        keyboard_string_map = "`1234567890-=qwertyuiop[]\\asdfghjkl;'zxcvbnm,./"

        for i in range(len(pw) - 2):
            sub = pw[i : i + 3]
            if sub.lower() in keyboard_string_map:
                return True

        return False

    def check_list(self, pw: str, file_name: Path) -> bool:
        try:
            with open(file_name, "r") as file:
                if any(
                    line in pw.lower()
                    for line in file.read().splitlines(False)
                    if len(line) >= 3
                ):
                    return True
            return False
        except:
            print(f"\n\033[91m[!] Error loading password list: {file_name}\033[0m")
            return False

    def check_pwned(self, pw: str) -> None | int:

        hash = utils.get_hash(pw)
        prefix, suffix = hash[:5], hash[5:]

        results = utils.get_suffuxes(prefix)
        return results.get(suffix, None)
