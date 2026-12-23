const name = process.argv[2] ?? "./plugin.js";
try { const m = await import(name); console.log("import OK:", m.hi); }
catch (e) { console.log("import NG:", (e as Error).name, (e as Error).message); }
