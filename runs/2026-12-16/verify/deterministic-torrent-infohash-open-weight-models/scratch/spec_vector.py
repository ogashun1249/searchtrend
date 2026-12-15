import hashlib

FILES = [(["a", "b"], b"x" * 16385), (["a.txt"], b"hello")]
NAME = "unsloth--Qwen4-35B-A3B-GGUF@3ef64303abd0"
PLEN = 256 * 1024
BLOCK = 16384
ZERO = b"\x00" * 32


def merkle(leaves, pad):
    n = 1
    while n < len(leaves):
        n *= 2
    layer = leaves + [pad] * (n - len(leaves))
    while len(layer) > 1:
        layer = [hashlib.sha256(layer[i] + layer[i + 1]).digest() for i in range(0, len(layer), 2)]
    return layer[0]


def bencode(x):
    if isinstance(x, int):
        return b"i%de" % x
    if isinstance(x, str):
        x = x.encode()
    if isinstance(x, bytes):
        return b"%d:%s" % (len(x), x)
    if isinstance(x, list):
        return b"l" + b"".join(map(bencode, x)) + b"e"
    return b"d" + b"".join(bencode(k) + bencode(x[k]) for k in sorted(x)) + b"e"


stream, files, tree = b"", [], {}
for idx, (parts, data) in enumerate(FILES, start=1):
    leaves = [hashlib.sha256(data[i : i + BLOCK]).digest() for i in range(0, len(data), BLOCK)]
    root = merkle(leaves, ZERO)
    node = tree
    for p in parts:
        node = node.setdefault(p, {})
    node[""] = {"length": len(data), "pieces root": root}
    files.append({"length": len(data), "path": parts})
    pad = -len(data) % PLEN
    stream += data + b"\x00" * pad
    if pad:
        files.append({"attr": "p", "length": pad, "path": [".pad", f"{idx}-{pad}"]})

pieces = b"".join(hashlib.sha1(stream[i : i + PLEN]).digest() for i in range(0, len(stream), PLEN))
info = {"file tree": tree, "files": files, "meta version": 2, "name": NAME, "piece length": PLEN, "pieces": pieces}
enc = bencode(info)
assert len(enc) == 477
assert hashlib.sha1(enc).hexdigest() == "74315edc8eadb7c1473b4d10134190175f932a36"
assert hashlib.sha256(enc).hexdigest() == "d0ec013e7d72f63c5e181f81e1d0defffdb2a0343fb1d72621c678af412d0815"
