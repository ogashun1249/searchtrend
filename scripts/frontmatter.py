"""記事 Markdown の frontmatter を読む小さなパーサー（PyYAML 不要）。

対応する書き方:
  key: value
  tags: [a, b, c]
  sources:
    - https://...
"""
from pathlib import Path


def parse(text: str) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    head, body = text[4:end], text[end + 5:]
    meta: dict = {}
    current_list = None
    for raw in head.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.lstrip().startswith("- ") and current_list is not None:
            meta[current_list].append(_clean(line.lstrip()[2:]))
            continue
        key, _, value = line.partition(":")
        key, value = key.strip(), value.strip()
        if not value:
            meta[key] = []
            current_list = key
            continue
        current_list = None
        if value.startswith("[") and value.endswith("]"):
            meta[key] = [_clean(v) for v in value[1:-1].split(",") if v.strip()]
        else:
            meta[key] = _clean(value)
    return meta, body.lstrip("\n")


def _clean(v: str) -> str:
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        v = v[1:-1]
    return v


def read(path: Path) -> tuple[dict, str]:
    return parse(Path(path).read_text(encoding="utf-8"))
