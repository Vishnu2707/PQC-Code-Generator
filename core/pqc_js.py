"""JavaScript and TypeScript examples using noble-post-quantum."""

KEM = """import { timingSafeEqual } from 'node:crypto';
import { PRIMITIVE } from '@noble/post-quantum/MODULE.js';

export function roundTrip() {
  const { publicKey, secretKey } = PRIMITIVE.keygen();
  try {
    const { cipherText, sharedSecret } = PRIMITIVE.encapsulate(publicKey);
    const recovered = PRIMITIVE.decapsulate(cipherText, secretKey);
    try {
      return timingSafeEqual(sharedSecret, recovered);
    } finally {
      sharedSecret.fill(0);
      recovered.fill(0);
    }
  } finally {
    secretKey.fill(0);
  }
}
"""

SIGNATURE = """import { PRIMITIVE } from '@noble/post-quantum/MODULE.js';

export function roundTrip() {
  const { publicKey, secretKey } = PRIMITIVE.keygen();
  const encoder = new TextEncoder();
  const message = encoder.encode('PQC Arcade example');
  try {
    const signature = PRIMITIVE.sign(message, secretKey);
    return PRIMITIVE.verify(signature, message, publicKey)
      && !PRIMITIVE.verify(signature, encoder.encode('Modified message'), publicKey);
  } finally {
    secretKey.fill(0);
  }
}
"""


def generate_js(algorithm, label, language, is_kem):
    if algorithm.startswith("ml-"):
        family, size = algorithm.rsplit("-", 1)
        module, primitive = family, family.replace("-", "_") + size
    elif algorithm.startswith("slh-dsa-"):
        module, primitive = "slh-dsa", algorithm.replace("-", "_")
    else:
        module, primitive = "falcon", "falcon512"

    extension = "ts" if language == "typescript" else "js"
    main_file = f"main.{extension}"
    test_file = f"main.test.{extension}"
    template = KEM if is_kem else SIGNATURE
    return {
        main_file: template.replace("MODULE", module).replace("PRIMITIVE", primitive)
        + """
if (import.meta.url === new URL(process.argv[1], 'file:').href) {
  if (!roundTrip()) throw new Error('Round trip failed');
  console.log('Round trip passed');
}
""",
        test_file: f"""import assert from 'node:assert/strict';
import test from 'node:test';
import {{ roundTrip }} from './{main_file}';

test('cryptographic round trip', () => {{
  assert.equal(roundTrip(), true);
}});
""",
        "package.json": f"""{{
  "name": "pqc-arcade-example",
  "private": true,
  "type": "module",
  "engines": {{ "node": ">=22.18.0" }},
  "scripts": {{ "start": "node {main_file}", "test": "node --test {test_file}" }},
  "dependencies": {{ "@noble/post-quantum": "0.7.1" }}
}}
""",
        "README.md": f"""# {label} in {language.title()}

Use Node.js 22.18 or newer. Run `npm install`, `npm start` and `npm test`.
The package uses the public API of noble-post-quantum. Check the library's
algorithm parameters for public key, ciphertext and signature sizes.

Use a reviewed protocol, authenticate public keys and keep private keys out of
logs. Evaluate the runtime and library for side channels on the target platform.
For hybrid TLS, use RFC 10024 support in the TLS stack.
""",
    }
