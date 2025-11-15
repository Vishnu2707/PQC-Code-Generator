// sdk/node/quardian.js
import fetch from "node-fetch";

export class QuardianPQCClient {
  /**
   * @param {string} baseUrl - e.g. "http://127.0.0.1:8000"
   */
  constructor(baseUrl = "http://127.0.0.1:8000") {
    this.baseUrl = baseUrl.replace(/\/+$/, ""); // remove trailing slash
  }

  /**
   * Call the /api/generate/ endpoint.
   *
   * @param {string} algorithm - e.g. "kyber512"
   * @param {string} language  - e.g. "python"
   * @param {string} useCase   - e.g. "key_exchange"
   * @returns {Promise<{config: object, files: object}>}
   */
  async generateCode(algorithm, language, useCase) {
    const url = `${this.baseUrl}/api/generate/`;

    const payload = {
      algorithm,
      language,
      use_case: useCase,
    };

    const resp = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!resp.ok) {
      const text = await resp.text();
      throw new Error(`API error ${resp.status}: ${text}`);
    }

    return await resp.json();
  }
}
