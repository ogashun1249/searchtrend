// バンドルせず node_modules をそのまま読む、ふつうの Node.js の動かし方
import express from "express";
const users = Array.from({ length: 100 }, (_, i) => ({ id: i, name: `user-${i}`, tags: ["a", "b", `t${i % 7}`] }));
const app = express();
app.use(express.json());
app.get("/", (_req, res) => { res.type("text").send("ok"); });
app.get("/users/:id", (req, res) => {
  const user = users[Number(req.params.id)];
  if (!user) { res.status(404).json({ error: "not found" }); return; }
  res.json({ ...user, score: user.name.length * 10 });
});
app.post("/echo", (req, res) => { res.json({ received: req.body }); });
app.listen(Number(process.env.PORT), "127.0.0.1");
