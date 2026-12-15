import io
from pirateface.seed import hybrid
MiB = 1 << 20
print("== piece_length の境界（仕様の表と照合）")
for total in [0, 524_288_000, 524_288_001, 1_048_576_000, 1_048_576_001, 8_388_608_001,
              67_108_864_000, 67_108_864_001, 3_825_205_248_000, 3_825_205_248_001,
              7_650_410_496_001, 70 * 10**12]:
    print(f"{total:>18,} B -> {hybrid.piece_length(total) // 1024:>7,} KiB")
print("== pad 番号: 1つ目がちょうど 256KiB（pad 不要）、2つ目 5B のとき")
srcs = [(["a.bin"], lambda: io.BytesIO(b"\1" * 262144)), (["b.txt"], lambda: io.BytesIO(b"hello"))]
import libtorrent as lt
data, v1, _ = hybrid.build_from("m", srcs, ["http://t.invalid/a"], 262144)
for f in lt.bdecode(data)[b"info"][b"files"]:
    print("   ", b"/".join(f[b"path"]).decode(), f[b"length"], f.get(b"attr", b"").decode())
print("   v1 =", v1)
print("   仕様 6章の例コード(enumerate のファイル番号)だと pad 名は .pad/2-262139 になる")
