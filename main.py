#!/usr/bin/env python3
"""Write the AgentQuest one-sentence entry to $MAKEFUN_OUTPUT_DIR/entry.txt.

Stdlib only. Writes atomically (temp file in the same directory +
os.replace) and chmods the output to 0o644 so the grader can read it as
another user. The sentence is validated before anything is written, so an
invalid entry fails loudly instead of being silently produced.
"""

import os
import sys
import tempfile

SENTENCE = (
    "Add a 7-day check-in streak that unlocks a limited streak badge variant, "
    "so players check in every day to earn a rarer badge and a missed day "
    "costs them the streak."
)

DEFAULT_OUTPUT_DIR = "/output"
MIN_LENGTH = 1
MAX_LENGTH = 240


def validate_sentence(sentence: str) -> None:
    """Fail loudly if the entry is not a single sentence of 1-240 chars."""
    if not MIN_LENGTH <= len(sentence) <= MAX_LENGTH:
        raise ValueError(
            f"sentence must be {MIN_LENGTH}-{MAX_LENGTH} chars, "
            f"got {len(sentence)}"
        )
    if sentence != sentence.strip():
        raise ValueError("sentence must not have leading/trailing whitespace")
    if "\n" in sentence or "\r" in sentence:
        raise ValueError("sentence must be a single line")
    # Exactly one sentence: one terminator, at the very end.
    terminators = [c for c in sentence if c in ".!?"]
    if len(terminators) != 1 or not sentence.endswith(terminators[0]):
        raise ValueError("sentence must contain exactly one sentence")


def resolve_output_dir() -> str:
    """Return the output directory, creating it if missing.

    An empty/whitespace-only MAKEFUN_OUTPUT_DIR falls back to the default.
    A path that exists but is not a directory is an error, not something to
    silently overwrite.
    """
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    if not out_dir.strip():
        out_dir = DEFAULT_OUTPUT_DIR
    if os.path.exists(out_dir) and not os.path.isdir(out_dir):
        raise NotADirectoryError(
            f"MAKEFUN_OUTPUT_DIR {out_dir!r} exists and is not a directory"
        )
    os.makedirs(out_dir, exist_ok=True)
    return out_dir


def write_entry(out_dir: str) -> str:
    """Atomically write the sentence to <out_dir>/entry.txt (mode 0644)."""
    path = os.path.join(out_dir, "entry.txt")
    fd, tmp = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(SENTENCE)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
        os.chmod(path, 0o644)
    except BaseException:
        # Never leave a stale temp file behind on a failed write.
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        raise
    return path


def main() -> int:
    try:
        validate_sentence(SENTENCE)
        path = write_entry(resolve_output_dir())
    except (ValueError, NotADirectoryError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {path} ({len(SENTENCE)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
