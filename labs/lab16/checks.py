"""Functional checks for a fixed-length tag comparison."""

from secrets import compare_digest

TAG_BYTES = 32


def accept_tag(expected, received):
    return len(expected) == len(received) == TAG_BYTES and compare_digest(expected, received)


assert accept_tag(b"a" * TAG_BYTES, b"a" * TAG_BYTES)
assert not accept_tag(b"a" * TAG_BYTES, b"a" * (TAG_BYTES - 1) + b"b")
assert not accept_tag(b"a" * TAG_BYTES, b"")
print("Expected accept and reject cases passed")
