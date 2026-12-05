"""Go standard-library ML-KEM examples."""

GO_ALGORITHMS = ("ml-kem-768", "ml-kem-1024")

MAIN = """package main

import (
    "crypto/mlkem"
    "crypto/subtle"
    "fmt"
    "log"
)

func roundTrip() error {
    recipient, err := mlkem.GenerateKeySIZE()
    if err != nil {
        return err
    }
    sharedBySender, ciphertext := recipient.EncapsulationKey().Encapsulate()
    sharedByRecipient, err := recipient.Decapsulate(ciphertext)
    if err != nil {
        return err
    }
    if subtle.ConstantTimeCompare(sharedBySender, sharedByRecipient) != 1 {
        return fmt.Errorf("shared keys differ")
    }
    return nil
}

func main() {
    if err := roundTrip(); err != nil {
        log.Fatal(err)
    }
    fmt.Println("ML-KEM-SIZE round trip passed")
}
"""

TEST = """package main

import "testing"

func TestRoundTrip(t *testing.T) {
    if err := roundTrip(); err != nil {
        t.Fatal(err)
    }
}
"""


def generate_go(algorithm):
    size = algorithm.rsplit("-", 1)[1]
    return {
        "main.go": MAIN.replace("SIZE", size),
        "main_test.go": TEST,
        "go.mod": "module pqc-arcade-example\n\ngo 1.24.0\n",
        "README.md": f"""# ML-KEM-{size} in Go

Install Go 1.24 or later. Run `go run .` and `go test ./...`.

The Go standard library performs key generation, encapsulation and
decapsulation. Consult `go doc crypto/mlkem` for this parameter set's
key, ciphertext and shared-key sizes.

This example establishes a shared key. Authenticate public keys in a
real protocol, never log secrets and use a reviewed implementation.
For hybrid TLS 1.3, use X25519MLKEM768 from RFC 10024 through your TLS stack.
""",
    }
