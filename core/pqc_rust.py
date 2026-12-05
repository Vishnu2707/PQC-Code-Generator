"""RustCrypto ML-KEM examples."""

RUST_ALGORITHMS = ("ml-kem-512", "ml-kem-768", "ml-kem-1024")

MAIN = """use ml_kem::{MlKemSIZE, kem::{Decapsulate, Encapsulate, Kem}};
use subtle::ConstantTimeEq;

fn round_trip() -> bool {
    let (recipient, public_key) = MlKemSIZE::generate_keypair();
    let (ciphertext, sender_secret) = public_key.encapsulate();
    let recovered = recipient.decapsulate(&ciphertext);
    bool::from(sender_secret.as_slice().ct_eq(recovered.as_slice()))
}

fn main() {
    assert!(round_trip(), "shared secrets differ");
    println!("ML-KEM-SIZE round trip passed");
}
"""


def generate_rust(algorithm):
    size = algorithm.rsplit("-", 1)[1]
    return {
        "src/main.rs": MAIN.replace("SIZE", size) + '\n#[cfg(test)]\nmod tests;\n',
        "src/tests.rs": """#[test]
fn matching_shared_secrets() {
    assert!(super::round_trip());
}
""",
        "Cargo.toml": """[package]
name = "pqc-arcade-example"
version = "1.0.0"
edition = "2024"
rust-version = "1.95"

[dependencies]
ml-kem = { version = "=0.3.4", features = ["getrandom", "zeroize"] }
subtle = "=2.6.1"
""",
        "README.md": f"""# ML-KEM-{size} in Rust

Use Rust 1.95 or newer. Run `cargo run` and `cargo test`.

The RustCrypto ml-kem crate implements FIPS 203. Refer to its parameter
documentation for key, ciphertext and shared secret sizes. Use a reviewed
protocol to authenticate public keys and keep secret material out of logs.
For hybrid TLS 1.3, use the X25519MLKEM768 group from RFC 10024.
""",
    }
