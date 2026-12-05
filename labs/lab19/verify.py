"""Verify a fixed fixture and two controlled rejection cases."""

import json
from pathlib import Path

import oqs

fixture = json.loads(Path(__file__).with_name("fixture.json").read_text())
public, message, signature = (bytes.fromhex(fixture[key]) for key in ("public", "message", "signature"))
with oqs.Signature(fixture["algorithm"]) as verifier:
    assert verifier.verify(message, signature, public)
    assert not verifier.verify(message + b"!", signature, public)
    assert not verifier.verify(message, signature[:-1], public)
print("Valid fixture accepted. Changed message and truncated signature rejected.")
