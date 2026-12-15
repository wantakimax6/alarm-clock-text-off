"""The 5 A.M. Alarm Clock Text-Off.

Writes one line — the text an alarm clock sends its owner at 5 A.M. —
to ``entry.txt`` in the output directory. The directory comes from the
``MAKEFUN_OUTPUT_DIR`` environment variable when set and defaults to
``/output``, as the bounty rules require. Nothing is written into the
repository, so the program also works when the repo is mounted
read-only and when it is launched from any working directory.
"""

from __future__ import annotations

import hashlib
import os
import sys
import tempfile
import unicodedata
from pathlib import Path

# The field is full of snooze buttons, coffee makers and pillows filing
# paperwork, so this clock works a different door: sleep is a club, five
# in the morning is last call, and the clock is the bouncer who has just
# struck the owner's name off the list. Cheerful, faintly smug, and it
# lands in one read.
TEXT = (
    "It's 5 A.M. Last call at the dream club, I'm the bouncer, "
    "and your name just came off the list."
)

MAX_CHARACTERS = 140
MIN_CHARACTERS = 1

# The reviewed line is pinned by length and digest as well as by the
# literal above: an accidental edit to either copy is caught by the
# gate below instead of silently shipping a different text than the
# one that was judged. The digest covers the exact UTF-8 bytes that
# land in ``entry.txt`` (95 bytes, no trailing newline).
EXPECTED_LENGTH = 95
EXPECTED_SHA256 = (
    "a4bc08de7fc376f917c4919242efbc8afa8a0cc5cba2bc7be2075f6f8d8194ce"
)


def validate_text(text: str) -> str:
    """Return ``text`` if it satisfies the gate, otherwise raise."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if not text or not text.strip():
        raise ValueError("text must not be empty or whitespace-only")
    if not MIN_CHARACTERS <= len(text) <= MAX_CHARACTERS:
        raise ValueError(
            f"text is {len(text)} characters, outside the "
            f"{MIN_CHARACTERS}-{MAX_CHARACTERS} character range"
        )
    # ``splitlines`` also splits on exotic boundaries (NEL, LS, PS)
    # that a plain "\n" check would miss, so require it to agree that
    # the text is exactly one line before any other check runs.
    if text.splitlines() != [text]:
        raise ValueError("text must be exactly one line")
    if text != text.strip():
        raise ValueError("text must not have leading or trailing space")
    if any(ch in text for ch in ("\n", "\r", "\t", "\v", "\f", "\0")):
        raise ValueError("text must be one line without control characters")
    if "  " in text:
        raise ValueError("text must not contain double spaces")
    if any(ch != " " and ch.isspace() for ch in text):
        raise ValueError("text must use plain spaces only")
    # The rules ask for a line ending with a period: one text message,
    # finished, not trailing off.
    if not text.endswith("."):
        raise ValueError("text must end with a period")
    if text.endswith(".."):
        raise ValueError("text must not end with a doubled period")
    if ".." in text or "!!" in text or "??" in text:
        raise ValueError("text must not use doubled punctuation")
    # It has to read as the clock texting at five in the morning, so the
    # hour and the joke's working parts must survive any edit: last
    # call, the dream club, the bouncer, and the list.
    lowered = text.lower()
    for required in ("5 a.m.", "last call", "dream club", "bouncer",
                     "came off the list"):
        if required not in lowered:
            raise ValueError(f"text is missing its key detail: {required!r}")
    if "http://" in lowered or "https://" in lowered or "www." in lowered:
        raise ValueError("text must not contain a link")
    # The line must survive a strict UTF-8 round trip byte for byte.
    if text.encode("utf-8", errors="strict").decode("utf-8", errors="strict") != text:
        raise ValueError("text is not clean UTF-8 text")
    if "\ufffd" in text:
        raise ValueError("text must not contain replacement characters")
    words = text.split(" ")
    if not 8 <= len(words) <= 30:
        raise ValueError(
            f"text is {len(words)} words, outside the 8-30 text-message range"
        )
    if any(not word.strip(".,;:!?\"'()") for word in words):
        raise ValueError("text must not contain punctuation-only words")
    # A second, independent pass over the characters themselves. The
    # gate reads the file as UTF-8 text, so anything invisible, oddly
    # normalised, or impossible to print cleanly is rejected here
    # rather than discovered by the grader.
    if unicodedata.normalize("NFC", text) != text:
        raise ValueError("text must already be in NFC normal form")
    if not text.isprintable():
        raise ValueError("text must contain printable characters only")
    for character in text:
        category = unicodedata.category(character)
        if category.startswith("C"):
            raise ValueError("text must not contain control or format marks")
        if 0xD800 <= ord(character) <= 0xDFFF:
            raise ValueError("text must not contain surrogate code points")
        if ord(character) in (0x200B, 0x200C, 0x200D, 0xFEFF):
            raise ValueError("text must not hide zero-width characters")
    encoded = text.encode("utf-8", errors="strict")
    if len(encoded) > MAX_CHARACTERS:
        raise ValueError("text must fit the gate limit in UTF-8 bytes too")
    if encoded.decode("utf-8", errors="strict").encode("utf-8") != encoded:
        raise ValueError("text must survive a UTF-8 round trip unchanged")
    if not text[0].isupper():
        raise ValueError("text must open like a sent message")
    lowered_words = [word.strip(".,;:!?").lower() for word in words]
    for previous, current in zip(lowered_words, lowered_words[1:]):
        if previous and previous == current:
            raise ValueError("text must not repeat a word back to back")
    letter_count = sum(character.isalpha() for character in text)
    if letter_count < len(text) // 2:
        raise ValueError("text must be mostly letters, not punctuation")
    longest_word = max(len(word.strip(".,;:!?")) for word in words)
    if longest_word > 20:
        raise ValueError("text must not contain an implausibly long word")
    # Final pin: the only text allowed through the gate is the exact
    # reviewed line, byte for byte. Length first (cheap), then the
    # digest, so any drift in wording, spacing or punctuation fails
    # here rather than reaching the grader.
    if len(text) != EXPECTED_LENGTH or len(encoded) != EXPECTED_LENGTH:
        raise ValueError(
            f"text must be exactly {EXPECTED_LENGTH} characters/bytes, "
            f"got {len(text)} characters / {len(encoded)} bytes"
        )
    if hashlib.sha256(encoded).hexdigest() != EXPECTED_SHA256:
        raise ValueError("text does not match the reviewed line's digest")
    return text


def output_path() -> Path:
    """Resolve where ``entry.txt`` goes, independent of the working dir."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if "\0" in configured:
        raise ValueError("MAKEFUN_OUTPUT_DIR must not contain NUL bytes")
    directory = Path(configured) if configured else Path("/output")
    # A configured path that already exists as a plain file can never
    # hold ``entry.txt``; fail loudly instead of writing somewhere the
    # grader will not look.
    if directory.exists() and not directory.is_dir():
        raise OSError(f"output path is not a directory: {directory}")
    return directory / "entry.txt"


def write_atomically(destination: Path, payload: bytes) -> None:
    """Write ``payload`` so readers only ever see the finished file.

    The bytes land in a temporary file in the same directory first;
    renaming it over the destination is atomic on the same
    filesystem, so a crash mid-write cannot leave a truncated
    text behind for the grader to read.
    """
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.parent.is_dir():
        raise OSError("output directory could not be created")
    handle, temporary_name = tempfile.mkstemp(
        dir=destination.parent, prefix=".entry-", suffix=".tmp"
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(handle, "wb") as stream:
            written = stream.write(payload)
            if written != len(payload):
                raise OSError(
                    f"short write: {written} of {len(payload)} bytes"
                )
            stream.flush()
            os.fsync(stream.fileno())
        # The grader reads the file as another user, so pin a
        # world-readable mode before the rename instead of inheriting
        # whatever umask the sandbox happens to set.
        os.chmod(temporary, 0o644)
        os.replace(temporary, destination)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise


def verify_written(destination: Path, text: str) -> None:
    """Read the entry back and check it byte for byte."""
    expected = text.encode("utf-8", errors="strict")
    written = destination.read_bytes()
    if written != expected:
        raise OSError("written entry does not match the validated text")
    if len(written) != len(expected):
        raise OSError("written entry has the wrong byte length")
    if b"\n" in written or b"\r" in written or b"\t" in written:
        raise OSError("written entry must contain exactly one line")
    if written.startswith(b"\xef\xbb\xbf"):
        raise OSError("written entry must not carry a UTF-8 byte order mark")
    decoded = written.decode("utf-8", errors="strict")
    if decoded != text or validate_text(decoded) != text:
        raise OSError("written entry does not re-validate as the same text")
    if destination.stat().st_size != len(expected):
        raise OSError("written entry size on disk does not match its content")
    # Byte-level read-back, independent of the string comparisons
    # above: the file on disk must hash to the reviewed line's digest.
    if hashlib.sha256(written).hexdigest() != EXPECTED_SHA256:
        raise OSError("written entry digest does not match the reviewed line")


def main() -> int:
    """Validate, write and read back the entry; 0 only on full success."""
    try:
        text = validate_text(TEXT)
        destination = output_path()
        # No trailing newline: the file holds exactly the one
        # reviewed line, byte for byte.
        write_atomically(destination, text.encode("utf-8", errors="strict"))
        verify_written(destination, text)
    except (OSError, TypeError, ValueError) as error:
        # One clear line on stderr and a non-zero exit, so a failed
        # run can never be mistaken for a written entry.
        print(f"alarm-clock-text-off: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
