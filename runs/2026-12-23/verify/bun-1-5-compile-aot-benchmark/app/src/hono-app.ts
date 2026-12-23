import { Hono } from "hono";
import { users } from "./data";

export const app = new Hono();
app.get("/", (c) => c.text("ok"));
app.get("/users/:id", (c) => {
  const user = users[Number(c.req.param("id"))];
  if (!user) return c.json({ error: "not found" }, 404);
  return c.json({ ...user, score: user.name.length * 10 });
});
app.post("/echo", async (c) => c.json({ received: await c.req.json() }));
