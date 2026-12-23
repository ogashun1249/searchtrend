export type User = { id: number; name: string; tags: string[] };
export const users: User[] = Array.from({ length: 100 }, (_, i) => ({
  id: i,
  name: `user-${i}`,
  tags: ["a", "b", `t${i % 7}`],
}));
export const port = Number(process.env.PORT ?? 3000);
