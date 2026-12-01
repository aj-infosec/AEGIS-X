import http from "node:http";
import https from "node:https";
import net from "node:net";
import fs from "node:fs";
import path from "node:path";

const certDir = path.join(process.env.LOCALAPPDATA, "AEGIS-X", "certs");

const cert = fs.readFileSync(path.join(certDir, "aegisx-local.pem"));
const key = fs.readFileSync(path.join(certDir, "aegisx-local-key.pem"));

const routes = {
  "aegisx.test": { host: "127.0.0.1", port: 5173 },
  "api.aegisx.test": { host: "127.0.0.1", port: 8001 }
};

const httpsServer = https.createServer({ cert, key }, (req, res) => {
  const hostname = (req.headers.host || "").split(":")[0].toLowerCase();
  const target = routes[hostname];

  if (!target) {
    res.writeHead(404);
    res.end("Unknown AEGIS X hostname.");
    return;
  }

  const headers = {
    ...req.headers,
    host: `${target.host}:${target.port}`,
    "x-forwarded-host": req.headers.host || hostname,
    "x-forwarded-proto": "https"
  };

  const upstream = http.request({
    hostname: target.host,
    port: target.port,
    method: req.method,
    path: req.url,
    headers
  }, (upstreamRes) => {
    res.writeHead(upstreamRes.statusCode || 502, upstreamRes.headers);
    upstreamRes.pipe(res);
  });

  upstream.on("error", (error) => {
    console.error("Upstream error:", error.message);
    if (!res.headersSent) {
      res.writeHead(502, { "content-type": "text/plain; charset=utf-8" });
    }
    res.end("AEGIS X service is not running.");
  });

  req.pipe(upstream);
});

httpsServer.on("upgrade", (req, socket, head) => {
  const hostname = (req.headers.host || "").split(":")[0].toLowerCase();
  const target = routes[hostname];

  if (!target) {
    socket.destroy();
    return;
  }

  const upstream = net.connect(target.port, target.host, () => {
    const headers = {
      ...req.headers,
      host: `${target.host}:${target.port}`,
      "x-forwarded-host": req.headers.host || hostname,
      "x-forwarded-proto": "https"
    };

    const lines = [`${req.method} ${req.url} HTTP/${req.httpVersion}`];

    for (const [name, value] of Object.entries(headers)) {
      if (Array.isArray(value)) {
        for (const item of value) lines.push(`${name}: ${item}`);
      } else if (value !== undefined) {
        lines.push(`${name}: ${value}`);
      }
    }

    upstream.write(lines.join("\r\n") + "\r\n\r\n");

    if (head.length) upstream.write(head);

    socket.pipe(upstream);
    upstream.pipe(socket);
  });

  upstream.on("error", () => socket.destroy());
  socket.on("error", () => upstream.destroy());
});

const redirectServer = http.createServer((req, res) => {
  const hostname = (req.headers.host || "").split(":")[0].toLowerCase();

  if (!routes[hostname]) {
    res.writeHead(404);
    res.end("Unknown AEGIS X hostname.");
    return;
  }

  res.writeHead(301, {
    Location: `https://${hostname}${req.url}`
  });
  res.end();
});

httpsServer.listen(443, "127.0.0.1", () => {
  console.log("AEGIS X HTTPS proxy listening on port 443");
  console.log("Frontend: https://aegisx.test");
  console.log("Backend:  https://api.aegisx.test/docs");
});

httpsServer.on("error", (error) => {
  console.error("HTTPS proxy error:", error.message);
});

redirectServer.listen(80, "127.0.0.1", () => {
  console.log("HTTP redirect listening on port 80");
});

redirectServer.on("error", (error) => {
  console.error("HTTP redirect error:", error.message);
});
