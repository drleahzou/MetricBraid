/* The upstream server retains one token in OuraClient. Resolve a current token
 * at its fetch boundary instead, without touching MCP stdio or restarting it.
 * Uses Node built-ins only; all refresh/storage logic remains in oura_auth.py.
 */
const { execFile } = require("node:child_process");

if (process.env.OURA_MCP_AUTH_MODE === "managed") {
  const helper = process.env.OURA_MCP_AUTH_HELPER;
  const loginCommand = "python3 '" + helper.replace(/'/g, "'\\''") + "' login";
  const originalFetch = globalThis.fetch;
  if (typeof originalFetch !== "function") {
    throw new Error("Oura runtime renewal requires Node.js 18 or newer.");
  }

  function currentToken() {
    return new Promise((resolve, reject) => {
      execFile(
        process.env.OURA_MCP_PYTHON,
        [helper, "token"],
        { timeout: 120000, maxBuffer: 65536 },
        (error, stdout, stderr) => {
          if (error || !stdout.trim()) {
            // Only the helper's sanitised diagnostics are exposed, never its
            // stdout or execFile's error (which may include captured output).
            reject(new Error(stderr.trim() || `Oura credential renewal failed; run: ${loginCommand}`));
          } else {
            resolve(stdout.trim());
          }
        },
      );
    });
  }

  globalThis.fetch = async function (input, init) {
    const url = new URL(input instanceof Request ? input.url : input);
    // Leave npm traffic and every other integration unchanged. Restrict token
    // injection to the upstream client's existing HTTPS API destination.
    if (url.origin !== "https://api.ouraring.com" || !url.pathname.startsWith("/v2/usercollection/")) {
      return originalFetch(input, init);
    }
    const headers = new Headers(init?.headers ?? (input instanceof Request ? input.headers : undefined));
    headers.set("Authorization", `Bearer ${await currentToken()}`);
    // Do not forward an Oura bearer token through a redirect to another host.
    return originalFetch(input, { ...init, headers, redirect: "error" });
  };
}
