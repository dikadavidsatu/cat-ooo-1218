#!/usr/bin/env python3
"""Write the cat's out-of-office auto-reply to /output/entry.txt."""

import os

LINE = (
    "Out of office: the tall one who opens cans is on vacation. "
    "I've taken his chair, keyboard, and authority. "
    "Your email is on the floor now."
)


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    path = "/output/entry.txt"
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(LINE + "\n")
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
