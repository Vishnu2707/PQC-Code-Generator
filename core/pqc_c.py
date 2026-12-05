"""C examples using the liboqs public API."""

KEM = r'''#include <oqs/oqs.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    OQS_KEM *kem = OQS_KEM_new("MECHANISM");
    if (kem == NULL) {
        fputs("Requested KEM is disabled in this liboqs build.\n", stderr);
        return EXIT_FAILURE;
    }

    uint8_t *public_key = malloc(kem->length_public_key);
    uint8_t *secret_key = malloc(kem->length_secret_key);
    uint8_t *ciphertext = malloc(kem->length_ciphertext);
    uint8_t *sender_secret = malloc(kem->length_shared_secret);
    uint8_t *recipient_secret = malloc(kem->length_shared_secret);
    int result = EXIT_FAILURE;

    if (public_key && secret_key && ciphertext && sender_secret && recipient_secret
        && OQS_KEM_keypair(kem, public_key, secret_key) == OQS_SUCCESS
        && OQS_KEM_encaps(kem, ciphertext, sender_secret, public_key) == OQS_SUCCESS
        && OQS_KEM_decaps(kem, recipient_secret, ciphertext, secret_key) == OQS_SUCCESS
        && OQS_MEM_secure_bcmp(sender_secret, recipient_secret, kem->length_shared_secret) == 0) {
        printf("Round trip passed. Public key: %zu bytes. Ciphertext: %zu bytes.\n",
               kem->length_public_key, kem->length_ciphertext);
        result = EXIT_SUCCESS;
    }

    free(public_key);
    OQS_MEM_secure_free(secret_key, kem->length_secret_key);
    free(ciphertext);
    OQS_MEM_secure_free(sender_secret, kem->length_shared_secret);
    OQS_MEM_secure_free(recipient_secret, kem->length_shared_secret);
    OQS_KEM_free(kem);
    return result;
}
'''

SIGNATURE = r'''#include <oqs/oqs.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    OQS_SIG *scheme = OQS_SIG_new("MECHANISM");
    if (scheme == NULL) {
        fputs("Requested signature scheme is disabled in this liboqs build.\n", stderr);
        return EXIT_FAILURE;
    }

    uint8_t *public_key = malloc(scheme->length_public_key);
    uint8_t *secret_key = malloc(scheme->length_secret_key);
    uint8_t *signature = malloc(scheme->length_signature);
    const uint8_t message[] = "Example firmware";
    const uint8_t changed_message[] = "Changed firmware";
    size_t signature_length = 0;
    int result = EXIT_FAILURE;

    if (public_key && secret_key && signature
        && OQS_SIG_keypair(scheme, public_key, secret_key) == OQS_SUCCESS
        && OQS_SIG_sign(scheme, signature, &signature_length, message, sizeof(message), secret_key) == OQS_SUCCESS
        && OQS_SIG_verify(scheme, message, sizeof(message), signature, signature_length, public_key) == OQS_SUCCESS
        && OQS_SIG_verify(scheme, changed_message, sizeof(changed_message), signature, signature_length, public_key) == OQS_ERROR) {
        printf("Verification passed. Public key: %zu bytes. Signature: %zu bytes.\n",
               scheme->length_public_key, signature_length);
        result = EXIT_SUCCESS;
    }

    free(public_key);
    OQS_MEM_secure_free(secret_key, scheme->length_secret_key);
    free(signature);
    OQS_SIG_free(scheme);
    return result;
}
'''

CMAKE = """cmake_minimum_required(VERSION 3.16)
project(pqc_arcade_example LANGUAGES C)
find_package(liboqs 0.16.0 EXACT CONFIG REQUIRED)
add_executable(example main.c)
target_link_libraries(example PRIVATE OQS::oqs)
set_target_properties(example PROPERTIES C_STANDARD 99 C_STANDARD_REQUIRED ON)
include(tests.cmake)
"""


def generate_c(label, mechanism, is_kem):
    template = KEM if is_kem else SIGNATURE
    return {
        "main.c": template.replace("MECHANISM", mechanism),
        "tests.cmake": "include(CTest)\nadd_test(NAME round_trip COMMAND example)\n",
        "CMakeLists.txt": CMAKE,
        "README.md": f"""# {label} in C

Install liboqs 0.16.0 with the selected mechanism enabled. Set CMAKE_PREFIX_PATH
to its install prefix if CMake cannot locate it.

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

The program prints public output sizes. Use the library's mechanism metadata for
buffer sizes. Use a reviewed protocol and implementation, authenticate keys,
protect secrets, and check the target platform for side-channel risks.
For hybrid TLS use a stack that supports RFC 10024.
""",
    }
