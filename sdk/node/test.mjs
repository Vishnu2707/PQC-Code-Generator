// sdk/node/test.mjs
import { QuardianPQCClient } from "./quardian.js";

async function main() {
  const client = new QuardianPQCClient("http://127.0.0.1:8000");

  const res = await client.generateCode("kyber512", "python", "key_exchange");

  console.log("Config:", res.config);
  console.log("\nFiles returned:");
  for (const name of Object.keys(res.files)) {
    console.log(" -", name);
  }

  console.log("\nREADME.md preview:\n");
  console.log(res.files["README.md"].slice(0, 400));
}

main().catch((err) => {
  console.error("Error:", err);
});
