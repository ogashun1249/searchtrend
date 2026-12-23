import express from "express";
import { users, port } from "./data";

const app = express();
app.use(express.json());
app.get("/", (_req, res) => {
  res.type("text").send("ok");
});
app.get("/users/:id", (req, res) => {
  const user = users[Number(req.params.id)];
  if (!user) {
    res.status(404).json({ error: "not found" });
    return;
  }
  res.json({ ...user, score: user.name.length * 10 });
});
app.post("/echo", (req, res) => {
  res.json({ received: req.body });
});
app.listen(port, "127.0.0.1");
