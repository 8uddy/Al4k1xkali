#!/usr/bin/env python3
"""Ver-/entschlüsselt eine Datei symmetrisch mit Fernet (nur für Lab-/Lernzwecke).

Nutzung:
    python3 crypt_file.py encrypt DATEI [--key secret.key]
    python3 crypt_file.py decrypt DATEI [--key secret.key]
"""
import argparse
from pathlib import Path

from cryptography.fernet import Fernet


def generate_key(key_path: Path) -> bytes:
    key = Fernet.generate_key()
    key_path.write_bytes(key)
    return key


def load_or_create_key(key_path: Path) -> bytes:
    if key_path.exists():
        return key_path.read_bytes()
    print(f"Kein Schlüssel unter {key_path} gefunden - erzeuge einen neuen.")
    return generate_key(key_path)


def encrypt(file_path: Path, key: bytes) -> None:
    fernet = Fernet(key)
    data = file_path.read_bytes()
    file_path.write_bytes(fernet.encrypt(data))


def decrypt(file_path: Path, key: bytes) -> None:
    fernet = Fernet(key)
    data = file_path.read_bytes()
    file_path.write_bytes(fernet.decrypt(data))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["encrypt", "decrypt"])
    parser.add_argument("file", type=Path)
    parser.add_argument("--key", type=Path, default=Path("secret.key"))
    args = parser.parse_args()

    key = load_or_create_key(args.key)
    if args.action == "encrypt":
        encrypt(args.file, key)
    else:
        decrypt(args.file, key)
    print(f"{args.action} abgeschlossen: {args.file}")


if __name__ == "__main__":
    main()
