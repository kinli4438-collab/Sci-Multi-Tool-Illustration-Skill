"""Read only selected sections in the bundled drawing references. No dependencies."""
import argparse
import re
from pathlib import Path

LIB = Path(__file__).resolve().parent.parent / "references"


def select(spec):
    key, _, query = spec.partition(":")
    options = [p for p in sorted(LIB.glob("*.md"))
               if p.stem == key or p.stem.split("-")[0] == key]
    if len(options) != 1:
        raise ValueError("可用文档 " + ", ".join(p.stem for p in sorted(LIB.glob("*.md"))))
    path = options[0]
    lines = path.read_text(encoding="utf-8").splitlines()
    titles = []
    fenced = False
    for n, line in enumerate(lines):
        if line.strip().startswith(("```", "~~~")):
            fenced = not fenced
        m = re.match(r"^(#{1,6})\s+(.+)$", line)
        if m and not fenced:
            titles.append((n, len(m[1]), m[2].strip()))
    if not query:
        return path.name, "\n".join(t[2] for t in titles)
    found = [t for t in titles if query == t[2]] or [t for t in titles if query in t[2]]
    if len(found) != 1:
        raise ValueError(f"{spec} 匹配 {len(found)} 处，请具体指定。候选 " +
                         " | ".join(t[2] for t in (found or titles)))
    start, level, _ = found[0]
    end = next((n for n, h, _ in titles if n > start and h <= level), len(lines))
    return path.name, "\n".join(lines[start:end]).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("items", nargs="+", help="06 列目录，06:位图试色与定稿 读小节。可一次列出多个。")
    args = parser.parse_args()
    seen = set()
    for name in args.items:
        try:
            doc, part = select(name)
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        if (doc, part) not in seen:
            print(f"[{doc}]\n{part}")
            seen.add((doc, part))


if __name__ == "__main__":
    main()
