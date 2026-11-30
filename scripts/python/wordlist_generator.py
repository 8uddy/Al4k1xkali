#!/usr/bin/env python3
"""Erzeugt eine Test-Wordlist für Brute-Force-Übungen gegen die eigene Lab-Umgebung.

Nutzung:
    python3 wordlist_generator.py [--password PASSWORT] [--count N] [--output PFAD]
"""
import argparse
import random
import string
from pathlib import Path


def generate_random_password(length: int = 10) -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(random.choice(alphabet) for _ in range(length))


def build_wordlist(real_password: str, total: int) -> list:
    if total < 1:
        raise ValueError("total muss mindestens 1 sein")
    decoys = max(total - 1, 0)
    wordlist = [generate_random_password() for _ in range(decoys)]
    insert_at = random.randrange(len(wordlist) + 1)
    wordlist.insert(insert_at, real_password)
    return wordlist


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--password", default="changeme123",
                         help="echtes Passwort, das in der Liste versteckt wird")
    parser.add_argument("--count", type=int, default=100,
                         help="Gesamtzahl der Passwörter in der Wortliste")
    parser.add_argument("--output", default="kali/kali-files/wordlist.txt",
                         help="Zielpfad relativ zum Repo-Root")
    args = parser.parse_args()

    wordlist = build_wordlist(args.password, args.count)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(wordlist) + "\n")
    print(f"{len(wordlist)} Passwörter geschrieben nach {output_path}")


if __name__ == "__main__":
    main()
