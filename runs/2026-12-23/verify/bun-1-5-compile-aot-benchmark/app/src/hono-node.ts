import { serve } from "@hono/node-server";
import { app } from "./hono-app";
import { port } from "./data";
serve({ fetch: app.fetch, port, hostname: "127.0.0.1" });
