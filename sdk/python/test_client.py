from quardian_pqc_client import QuardianPQCClient

def main():
    client = QuardianPQCClient("http://127.0.0.1:8000")

    res = client.generate_code(
        algorithm="kyber512",
        language="python",
        use_case="key_exchange",
    )

    print("Config:", res.config)
    print("\nFiles returned:")
    for name in res.files:
        print(" -", name)

    print("\nREADME.md preview:\n")
    print(res.files["README.md"][:400])

if __name__ == "__main__":
    main()
