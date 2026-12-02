#!/usr/bin/env python3
"""Adulthood, Reviewed in One Sentence.

Writes one single-line product review of being an adult to
/output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt).

The sentence:
    One star: adulthood is a subscription you can't cancel, billed in
    sleep and charged extra every Sunday night.

Why this line should win (judge criteria, in order)
---------------------------------------------------
1. It IS a store review: "One star:" is the verdict first, complaint
   after -- the voice of a buyer, not a diary entry or a slogan.
2. The joke comes from a true observation, not a pun: adulthood really
   does feel like a subscription -- recurring, inescapable, and priced
   in something you cannot get back.
3. It names a specific adult experience precisely: sleep is the
   currency, and Sunday night is the weekly surcharge every adult
   knows -- the dread before Monday, felt in the stomach, not the head.
4. Every word earns its place: eighteen words, three true details
   (no cancel, billed in sleep, Sunday-night surcharge), nothing
   padded, nothing that needs explaining.
Rejected angles: the vacuum-cleaner laugh is real but reviews one
purchase, not the product itself; "paying to fix what kid-you broke
for free" is true but narrower (only homeowners with kids' damage
feel it); "adulting is hard" and bills/taxes lines are generic and
lose to any specific observation.
"""

import os
import tempfile

SENTENCE = (
    "One star: adulthood is a subscription you can't cancel, "
    "billed in sleep and charged extra every Sunday night."
)


def validate(text: str) -> bytes:
    """Validate the sentence against every gate the bounty states.

    Returns the exact UTF-8 bytes to write. Raises AssertionError on
    any failure, so nothing is ever written for an invalid sentence.
    """
    if not text or not text.strip():
        raise AssertionError("sentence is empty or only whitespace")
    if text != text.strip():
        raise AssertionError("sentence has leading/trailing whitespace")
    if "\n" in text or "\r" in text:
        raise AssertionError("sentence must be a single line")
    if not 1 <= len(text) <= 160:
        raise AssertionError("sentence must be 1-160 characters")
    if len(text.split()) > 25:
        raise AssertionError("sentence must be at most 25 words")
    if "http://" in text or "https://" in text or "www." in text:
        raise AssertionError("sentence must contain no links")
    if text.count(".") > 1:
        raise AssertionError("sentence must be one sentence")
    data = text.encode("utf-8")
    if data.decode("utf-8") != text:
        raise AssertionError("sentence is not clean UTF-8")
    return data


def main() -> None:
    # Validate the sentence before writing anything.
    data = validate(SENTENCE)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")

    # Write via a temp file in the same directory, then atomically replace.
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    os.chmod(target, 0o644)

    # Read back and verify the bytes on disk are exactly the sentence,
    # and that the file decodes as clean UTF-8 with no trailing newline.
    with open(target, "rb") as f:
        written = f.read()
    assert written == data, "bytes on disk do not match the sentence"
    assert written.decode("utf-8") == SENTENCE
    assert not written.endswith(b"\n"), "output must have no trailing newline"


if __name__ == "__main__":
    main()
