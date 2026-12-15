"""小さなダミーのモデルフォルダを作る。usage: make_dummy.py DIR [--reverse] [--flip]"""
import hashlib, json, os, random, sys
from pathlib import Path

def blob(seed, size):  # 再現できる疑似乱数バイト列
    out, i = bytearray(), 0
    while len(out) < size:
        out += hashlib.sha256(f"{seed}-{i}".encode()).digest(); i += 1
    return bytes(out[:size])

FILES = {
    "config.json": json.dumps({"model_type": "dummy", "hidden_size": 64}).encode(),
    "tokenizer.json": blob("tok", 40_000),
    "model-00001-of-00002.safetensors": blob("w1", 1_200_000),
    "model-00002-of-00002.safetensors": blob("w2", 700_001),
    ".gitattributes": b"*.safetensors filter=lfs\n",
}
root = Path(sys.argv[1]); root.mkdir(parents=True)
names = sorted(FILES, reverse="--reverse" in sys.argv)  # 作成順を変える
for n in names:
    data = FILES[n]
    if "--flip" in sys.argv and n.startswith("model-00002"):
        data = data[:-1] + bytes([data[-1] ^ 1])  # 最後の1バイトだけ変える
    (root / n).write_bytes(data)
    t = random.randint(1_600_000_000, 1_800_000_000)
    os.utime(root / n, (t, t))  # mtime をばらばらにする
