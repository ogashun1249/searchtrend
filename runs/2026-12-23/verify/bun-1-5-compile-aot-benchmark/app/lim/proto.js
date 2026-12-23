const orig = Array.prototype.push;
try { Array.prototype.push = function (...a) { return orig.apply(this, a); }; const x = []; x.push(1); console.log("patched OK", x); }
catch (e) { console.log("patch NG:", e.name, e.message); }
