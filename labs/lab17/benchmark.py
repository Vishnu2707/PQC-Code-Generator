"""Measure complete local crypto round trips."""

from secrets import compare_digest
from statistics import median
from time import perf_counter_ns

import oqs

SAMPLES = 31


def kem():
    with oqs.KeyEncapsulation("ML-KEM-768") as a, oqs.KeyEncapsulation("ML-KEM-768") as b:
        public = a.generate_keypair()
        ciphertext, sent = b.encap_secret(public)
        assert compare_digest(a.decap_secret(ciphertext), sent)
        return len(public), len(ciphertext)


def signature():
    with oqs.Signature("ML-DSA-44") as signer, oqs.Signature("ML-DSA-44") as verifier:
        public = signer.generate_keypair()
        message = b"PQC Arcade benchmark"
        sig = signer.sign(message)
        assert verifier.verify(message, sig, public)
        return len(public), len(sig)


for label, run in (("ML-KEM-768 ciphertext", kem), ("ML-DSA-44 signature", signature)):
    run()
    times = []
    for _ in range(SAMPLES):
        start = perf_counter_ns()
        public_size, result_size = run()
        times.append((perf_counter_ns() - start) / 1_000_000)
    print(f"{label}: {result_size} bytes, public key {public_size} bytes")
    print(f"Median round trip: {median(times):.3f} ms ({SAMPLES} samples)")
