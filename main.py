#!/usr/bin/env python3
"""Write the cat's out-of-office auto-reply to /output/entry.txt."""

import os
import tempfile

LINE = (
    "Out of office: the tall one who opens cans is on vacation. "
    "I've taken his chair, keyboard, and authority. "
    "Your email is on the floor now."
)

MIN_LEN = 1
MAX_LEN = 200


def validated_payload(line: str) -> bytes:
    """Return the exact bytes to write, or raise if the line is unusable.

    Guards the judged invariants before touching disk: a single line
    (no embedded CR/LF), length within the 1-200 gate, and cleanly
    UTF-8 encodable. Output is deterministic: the line plus one
    trailing newline.
    """
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not MIN_LEN <= len(line) <= MAX_LEN:
        raise ValueError(f"entry length {len(line)} outside {MIN_LEN}-{MAX_LEN}")
    return (line + "\n").encode("utf-8", errors="strict")


def main() -> None:
    payload = validated_payload(LINE)
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")

    # Write atomically: stage in a temp file in the same directory,
    # fsync, set the final mode, then os.replace() so a reader never
    # sees a partially written entry.txt. On any failure the temp
    # file is removed and the previous entry (if any) is untouched.
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(payload)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except FileNotFoundError:
            pass
        raise


if __name__ == "__main__":
    main()
