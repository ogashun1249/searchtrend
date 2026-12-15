# 原稿の ```{ .lang title="X" } ブロックを、title のファイル名でそのまま書き出す
import re, sys, pathlib
src, out = pathlib.Path(sys.argv[1]).read_text(), pathlib.Path(sys.argv[2])
for m in re.finditer(r'```\{[^}]*title="([^"]+)"[^}]*\}\n(.*?)\n```', src, re.S):
    (out / m.group(1)).write_text(m.group(2) + '\n'); print('wrote', m.group(1), len(m.group(2).splitlines()), 'lines')
