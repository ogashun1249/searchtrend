console.log("eval:", eval("1 + 2"));
const f = new Function("a", "b", "return a * b");
console.log("new Function:", f(6, 7));
