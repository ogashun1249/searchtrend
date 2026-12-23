import { createServer, type ServerResponse } from "node:http";
import { users, port } from "./data";

function json(res: ServerResponse, status: number, body: unknown) {
  const s = JSON.stringify(body);
  res.writeHead(status, {
    "content-type": "application/json; charset=utf-8",
    "content-length": Buffer.byteLength(s),
  });
  res.end(s);
}
createServer((req, res) => {
  const url = req.url ?? "/";
  if (req.method === "GET" && url === "/") {
    res.writeHead(200, { "content-type": "text/plain" });
    res.end("ok");
  } else if (req.method === "GET" && url.startsWith("/users/")) {
    const user = users[Number(url.slice(7))];
    if (!user) return json(res, 404, { error: "not found" });
    json(res, 200, { ...user, score: user.name.length * 10 });
  } else if (req.method === "POST" && url === "/echo") {
    let data = "";
    req.setEncoding("utf8");
    req.on("data", (c: string) => (data += c));
    req.on("end", () => json(res, 200, { received: JSON.parse(data) }));
  } else json(res, 404, { error: "not found" });
}).listen(port, "127.0.0.1");
