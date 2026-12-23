import { app } from "./hono-app";
import { port } from "./data";
Bun.serve({ port, hostname: "127.0.0.1", fetch: app.fetch });
