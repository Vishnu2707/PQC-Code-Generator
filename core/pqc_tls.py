"""Local TLS 1.3 demonstration of the RFC 10024 hybrid group."""

TLS_ALGORITHM = "x25519mlkem768"
TLS_GROUP = "X25519MLKEM768"

MAIN = '''"""Negotiate X25519MLKEM768 with OpenSSL 3.5 or newer."""

import os
import socket
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

GROUP = "X25519MLKEM768"
OPENSSL = os.environ.get("OPENSSL", "openssl")


def round_trip():
    with TemporaryDirectory() as directory:
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            port = listener.getsockname()[1]

        Path(directory, "openssl.cnf").write_text(
            "[req]\\ndistinguished_name = dn\\n[dn]\\n", encoding="ascii",
        )
        certificate = subprocess.run(
            [OPENSSL, "req", "-config", "openssl.cnf", "-x509", "-newkey", "rsa:2048", "-noenc",
             "-keyout", "key.pem", "-out", "cert.pem", "-days", "1",
             "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost"],
            cwd=directory, capture_output=True, text=True, timeout=10,
        )
        if certificate.returncode:
            raise RuntimeError(certificate.stderr)
        server = subprocess.Popen(
            [OPENSSL, "s_server", "-accept", f"127.0.0.1:{port}", "-www",
             "-tls1_3", "-groups", GROUP, "-cert", "cert.pem", "-key", "key.pem"],
            cwd=directory, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            command = [
                OPENSSL, "s_client", "-connect", f"127.0.0.1:{port}", "-tls1_3",
                "-groups", GROUP, "-CAfile", "cert.pem", "-verify_hostname", "localhost",
                "-verify_return_error", "-brief",
            ]
            for attempt in range(20):
                result = subprocess.run(
                    command, cwd=directory, input="", capture_output=True,
                    text=True, timeout=5,
                )
                if result.returncode == 0:
                    break
                if server.poll() is not None or "Connection refused" not in result.stderr:
                    break
                time.sleep(0.1)
            result.check_returncode()
            if GROUP not in result.stderr or "Verification: OK" not in result.stderr:
                raise RuntimeError(result.stderr)
            return result.stderr
        finally:
            if server.poll() is None:
                server.terminate()
            server.wait(timeout=5)


if __name__ == "__main__":
    print(round_trip())
'''

TEST = '''from main import GROUP, round_trip


if __name__ == "__main__":
    assert GROUP in round_trip()
'''

README = """# X25519MLKEM768 in TLS 1.3

This example starts an OpenSSL server bound to loopback, negotiates only the
hybrid group from RFC 10024 and verifies the server certificate and hostname.
The local certificate and key are generated for each run. The RSA certificate
authenticates the server in this demo. The group supplies hybrid key agreement.

Requires Python 3.12 and OpenSSL 3.5 or newer. Set OPENSSL to the path of
your OpenSSL binary if needed. Run:

```sh
python main.py
python tests.py
```

Check the negotiated group and certificate verification output. Use the TLS stack
for deployment instead of constructing a hybrid handshake from primitives.
Consult RFC 10024 for the client and server share sizes. Review the library's
side-channel protections and use managed certificates for public deployments.
"""


def generate_tls():
    return {
        "main.py": MAIN,
        "tests.py": TEST,
        "requirements.txt": "# Standard library only. Install OpenSSL 3.5 or newer.\n",
        "README.md": README,
    }
