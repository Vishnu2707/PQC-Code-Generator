# Verification fixture

The Arcade fixture signs the ASCII string `PQC Arcade fixed verification fixture 1`
with ML-DSA-44 using liboqs 0.16.0 and liboqs-python 0.16.0.2. The public key,
message and signature are encoded as hexadecimal. The generation discarded the
ephemeral private key. The known expected result is successful verification.
This fixture is a local regression check. NIST provides conformance vectors.
