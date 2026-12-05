/** PQC Arcade API client for Node.js 22+. */
export class PQCArcadeClient {
  constructor(baseUrl = "http://127.0.0.1:8000") {
    this.baseUrl = baseUrl.replace(/\/+$/, "");
  }

  async #request(path, payload) {
    const options = {signal: AbortSignal.timeout(15000)};
    if (payload !== undefined) {
      options.method = "POST";
      options.headers = {"Content-Type": "application/json"};
      options.body = JSON.stringify(payload);
    }
    const response = await fetch(this.baseUrl + path, options);
    if (!response.ok) {
      throw new Error(`API error ${response.status}: ${await response.text()}`);
    }
    return response.json();
  }

  generateCode(algorithm, language, useCase) {
    return this.#request("/api/generate/", {algorithm, language, use_case: useCase});
  }

  algorithms() {
    return this.#request("/api/algorithms/");
  }

  kemDemo(algorithm) {
    return this.#request("/api/kem/demo", {algorithm});
  }

  signDemo(algorithm, message) {
    return this.#request("/api/sign/demo", {algorithm, message});
  }

  schema() {
    return this.#request("/api/schema/");
  }
}
