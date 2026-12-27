from hashlib import sha1
from pathlib import Path
import secrets
import tempfile, json, requests
from secrets import choice


def generate_password(num_words: int, seperator: str, capitals: bool, nums: bool) -> str:
    wordlist = (
        Path(__file__).resolve().parent.parent / "wordlist" / "eff_large_wordlist.txt"
    )
    words: list[str] = [
        secrets.choice(wordlist.read_text().splitlines(False)).split().pop() for _ in range(num_words)
    ]

    if capitals: words = [el.capitalize() for el in words]
    if nums: words = [str(secrets.randbelow(100))] + words + [str(secrets.randbelow(100))]

    return seperator[1].join(words)


def format_time(seconds: int) -> str:

    years, rem = divmod(seconds, 60 * 60 * 24 * 31 * 12)
    months, rem = divmod(rem, 60 * 60 * 24 * 31)
    days, rem = divmod(rem, 60 * 60 * 24)
    hours, rem = divmod(rem, 60 * 60)
    minutes, seconds = divmod(rem, 60)

    formated_time = []

    if years and years > 10_000:
        return f"{years:.2e} Years"

    if years:
        formated_time.append(f"{years} Years ")
    if months:
        formated_time.append(f"{months} Months ")
    if days:
        formated_time.append(f"{days} Days ")
    if hours:
        formated_time.append(f"{hours} Hours ")
    if minutes:
        formated_time.append(f"{minutes} Minutes ")
    if seconds:
        formated_time.append(f"{seconds} Seconds ")

    if not formated_time:
        formated_time = ["0 Seconds"]

    return "".join(formated_time[:3])


def get_hash(pw: str) -> str:
    return sha1(pw.encode()).hexdigest().upper()


def temp_cache(func):
    tempdir = Path(tempfile.gettempdir())
    tempfile_path = tempdir / "passguard.cache"

    try:
        with open(tempfile_path, "r") as file:
            cache: dict[str, dict[str, int]] = json.load(file)

    except FileNotFoundError:
        cache: dict[str, dict[str, int]] = {}

    def save_changes(cache: dict[str, dict[str, int]]):
        with open(tempfile_path, "w") as file:
            json.dump(cache, file)

    def inner(prefix: str):
        if prefix not in cache:
            cache[prefix] = func(prefix)
            save_changes(cache)

        return cache[prefix]

    return inner


@temp_cache
def get_suffuxes(prefix: str) -> dict[str, int]:

    try:
        base_url = "https://api.pwnedpasswords.com/range/"
        response = requests.get(f"{base_url}{prefix}", timeout=5)
    except:
        print(f"\n[!] Could not connect to pwnedpasswords for breach check")
        return {}

    if response.status_code != 200:
        return {}

    results: dict[str, int] = {}
    raw_result = response.text
    for line in raw_result.splitlines(False):
        if not line or line.count(":") != 1:
            continue
        suffix, num = line.split(":")
        results[suffix] = int(num)

    return results
