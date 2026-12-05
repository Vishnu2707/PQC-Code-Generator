(() => {
  const el = (id) => document.getElementById(id);
  const endpoints = JSON.parse(el("api-endpoints").textContent);
  const presets = JSON.parse(el("api-presets").textContent);
  const buttons = [...document.querySelectorAll(".endpoint-btn")];
  const editor = el("requestBody");
  const send = el("sendBtn");
  let endpoint;
  let pending = false;

  function update() {
    const post = endpoint.method === "POST";
    const url = JSON.stringify(location.origin + endpoint.path);
    const raw = editor.value;
    let valid = true;
    try {
      if (post) {
        const data = JSON.parse(raw);
        valid = data !== null && typeof data === "object" && !Array.isArray(data);
      }
    } catch {
      valid = false;
    }
    el("jsonStatus").textContent = post ? (valid ? "Valid JSON object" : "Enter a JSON object") : "No request body";
    editor.classList.toggle("border-red-500", !valid);
    send.disabled = pending || !valid;
    const shellBody = "'" + raw.replaceAll("'", "'\"'\"'") + "'";
    el("curlExample").textContent = post
      ? `curl -i ${url} -H 'Content-Type: application/json' --data-binary ${shellBody}`
      : `curl -i ${url}`;
    el("pythonExample").textContent = `from urllib.request import Request, urlopen

request = Request(${url}, method="${endpoint.method}"${post
      ? `,\n                  data=${JSON.stringify(raw)}.encode("utf-8"),\n                  headers={"Content-Type": "application/json"}`
      : ""})
with urlopen(request, timeout=15) as response:
    print(response.status, response.read().decode())
`;
    el("jsExample").textContent = `const response = await fetch(${url}${post
      ? `, {\n  method: "POST",\n  headers: {"Content-Type": "application/json"},\n  body: ${JSON.stringify(raw)}\n}`
      : ""});
console.log(response.status, await response.text());`;
    el("goExample").textContent = `package main

import (
    "fmt"
    "io"
    "log"
    "net/http"${post ? '\n    "strings"' : ''}
    "time"
)

func main() {
    client := &http.Client{Timeout: 15 * time.Second}
    response, err := client.${post
      ? `Post(${url}, "application/json", strings.NewReader(${JSON.stringify(raw)}))`
      : `Get(${url})`}
    if err != nil {
        log.Fatal(err)
    }
    defer response.Body.Close()
    body, err := io.ReadAll(response.Body)
    if err != nil {
        log.Fatal(err)
    }
    fmt.Println(response.Status, string(body))
}`;
  }

  function select(index, body = endpoints[index].body) {
    endpoint = endpoints[index];
    editor.disabled = endpoint.method === "GET";
    editor.value = body ? JSON.stringify(body, null, 2) : "";
    buttons.forEach((button, i) => {
      button.classList.toggle("active-endpoint", index === i);
      button.setAttribute("aria-pressed", String(index === i));
    });
    update();
  }

  buttons.forEach((button, index) => button.addEventListener("click", () => select(index)));
  document.querySelectorAll(".preset-btn").forEach((button, index) => {
    const preset = presets[index];
    button.addEventListener("click", () => select(preset.index, preset.body));
  });
  editor.addEventListener("input", update);
  select(0);

  send.addEventListener("click", async () => {
    const options = {method: endpoint.method};
    if (endpoint.method === "POST") {
      options.headers = {"Content-Type": "application/json"};
      options.body = editor.value;
    }
    pending = true;
    update();
    el("responseBox").textContent = "Sending request…";
    el("httpStatus").textContent = "STATUS: sending";
    const start = performance.now();
    try {
      const response = await fetch(endpoint.path, options);
      const body = await response.text();
      el("httpStatus").textContent = "STATUS: " + response.status;
      el("responseBox").textContent = body;
      if (response.headers.get("Content-Type")?.startsWith("application/json")) {
        el("responseBox").textContent = JSON.stringify(JSON.parse(body), null, 2);
      }
    } catch (error) {
      el("httpStatus").textContent = "STATUS: error";
      el("responseBox").textContent = String(error);
    } finally {
      el("latencyBox").textContent = "LATENCY: " + Math.round(performance.now() - start) + " ms";
      pending = false;
      update();
    }
  });

  el("copyCurl").dataset.copy = "curlExample";
  el("copyPython").dataset.copy = "pythonExample";
  document.querySelectorAll("[data-copy]").forEach((button) => {
    button.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(el(button.dataset.copy).textContent);
        el("jsonStatus").textContent = "Example copied";
      } catch {
        el("jsonStatus").textContent = "Clipboard unavailable";
      }
    });
  });
})();
