"""Simulate reservations with no signing primitive."""

next_index = 0
limit = 4

for event in ("sign", "crash after reserve", "sign"):
    if next_index >= limit:
        raise RuntimeError("Key state exhausted")
    reserved = next_index
    next_index += 1
    print(f"{event}: reserved {reserved}, next index {next_index}")
