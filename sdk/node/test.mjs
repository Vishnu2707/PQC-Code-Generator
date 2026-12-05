import assert from "node:assert/strict";
import {PQCArcadeClient} from "./pqc_arcade.js";

const client = new PQCArcadeClient(process.env.PQC_ARCADE_URL);
for (const algorithm of ["ml-kem-768", "kyber768"]) {
  const result = await client.generateCode(algorithm, "python", "key_exchange");
  assert.equal(result.config.algorithm, algorithm);
  assert.ok(result.files["main.py"]);
}
assert.ok((await client.algorithms()).demos.kem.includes("ml-kem-768"));
assert.equal((await client.kemDemo("ml-kem-768")).verified, true);
assert.equal((await client.signDemo("ml-dsa-44", "SDK smoke test")).verified, true);
assert.equal((await client.schema()).openapi, "3.1.0");
console.log("Node SDK passed");
