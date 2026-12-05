"""Protocol-specific Python projects."""

CERTIFICATE = '''from datetime import datetime, timedelta, timezone

from cryptography import x509
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSASIZEPrivateKey
from cryptography.x509.oid import NameOID


def round_trip():
    key = MLDSASIZEPrivateKey.generate()
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "pqc.example")])
    now = datetime.now(timezone.utc)
    certificate = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=1))
        .not_valid_after(now + timedelta(days=1))
        .add_extension(x509.SubjectAlternativeName([x509.DNSName("pqc.example")]), critical=False)
        .sign(key, algorithm=None)
    )
    encoded = certificate.public_bytes(serialization.Encoding.PEM)
    parsed = x509.load_pem_x509_certificate(encoded)
    parsed.verify_directly_issued_by(parsed)
    return encoded


if __name__ == "__main__":
    print(round_trip().decode("ascii"), end="")
'''

TOKEN = '''import base64
import json

import cbor2
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSASIZEPrivateKey

ALGORITHM = "ML-DSA-SIZE"
COSE_ALGORITHM = COSE_ID


def b64url(value):
    return base64.urlsafe_b64encode(value).rstrip(b"=")


def unb64url(value):
    return base64.urlsafe_b64decode(value + b"=" * (-len(value) % 4))


def jwt_sign(key, claims):
    header = b64url(json.dumps({"alg": ALGORITHM, "typ": "JWT"}).encode())
    payload = b64url(json.dumps(claims).encode())
    signed = header + b"." + payload
    return signed + b"." + b64url(key.sign(signed))


def jwt_verify(key, token):
    header, payload, signature = token.split(b".")
    if json.loads(unb64url(header)) != {"alg": ALGORITHM, "typ": "JWT"}:
        raise ValueError("unexpected JWT header")
    key.verify(unb64url(signature), header + b"." + payload)
    return json.loads(unb64url(payload))


def cose_sign(key, payload):
    protected = cbor2.dumps({1: COSE_ALGORITHM})
    signed = cbor2.dumps(["Signature1", protected, b"", payload])
    return cbor2.dumps(cbor2.CBORTag(18, [protected, {}, payload, key.sign(signed)]))


def cose_verify(key, encoded):
    message = cbor2.loads(encoded)
    if not isinstance(message, cbor2.CBORTag) or message.tag != 18:
        raise ValueError("expected a COSE_Sign1 message")
    protected, unprotected, payload, signature = message.value
    if unprotected or cbor2.loads(protected) != {1: COSE_ALGORITHM}:
        raise ValueError("unexpected COSE headers")
    key.verify(signature, cbor2.dumps(["Signature1", protected, b"", payload]))
    return payload


def round_trip():
    key = MLDSASIZEPrivateKey.generate()
    claims = {"sub": "arcade-student"}
    token = jwt_sign(key, claims)
    public_key = key.public_key()
    assert jwt_verify(public_key, token) == claims
    payload = b"Example payload"
    assert cose_verify(public_key, cose_sign(key, payload)) == payload

    header, _, signature = token.split(b".")
    changed = b".".join([header, b64url(b'{"sub":"modified"}'), signature])
    try:
        jwt_verify(public_key, changed)
    except InvalidSignature:
        return
    raise AssertionError("Modified claims were accepted")


if __name__ == "__main__":
    round_trip()
    print("JWT and COSE_Sign1 checks passed")
'''


def generate_profile(algorithm, use_case, requirements):
    size = algorithm.rsplit("-", 1)[1]
    certificate = use_case == "certificates"
    title = "X.509 certificates" if certificate else "JWT and COSE signatures"
    native_requirements = "\n".join(
        line for line in requirements.splitlines() if not line.startswith("liboqs-python")
    ) + "\n"

    if certificate:
        main = CERTIFICATE.replace("SIZE", size)
        extra = (
            "RFC 9881 defines ML-DSA identifiers for X.509. The example verifies a "
            "local self-signed certificate. Production clients need a trust store, "
            "policy and full path validation."
        )
    else:
        main = TOKEN.replace("SIZE", size).replace("COSE_ID", {"44": "-48", "65": "-49", "87": "-50"}[size])
        native_requirements += "cbor2==6.3.0\n"
        extra = (
            "RFC 9964 registers the ML-DSA algorithms for JOSE and COSE. "
            "This demo uses a trusted local verification key. A deployed JWT verifier "
            "also checks issuer, audience, validity and replay policy."
        )
    return {
        "main.py": main,
        "tests.py": 'from main import round_trip\n\n\nif __name__ == "__main__":\n    round_trip()\n',
        "requirements.txt": native_requirements,
        "README.md": f"""# {title} with ML-DSA-{size}

Use Python 3.12 and the pinned cryptography wheel with native ML-DSA support.

```sh
python -m pip install -r requirements.txt
python main.py
python tests.py
```

{extra}

Keep private keys out of logs and use reviewed libraries and deployment profiles.
Check RFC 9964 for public key and signature sizes. Review side-channel properties
and key lifecycle requirements before reusing the example in another environment.
""",
    }
