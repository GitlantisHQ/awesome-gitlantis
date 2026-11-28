"""Generate README.md and categories/<key>.md from data/tools.toml.

    python scripts/build.py

The README stays short however many tools there are: the categories with counts and the most recently tested
tools. Each category gets its own page with the full table. Run after every change to data/tools.toml.
"""
from __future__ import annotations

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_URL = "https://github.com/GitlantisHQ/awesome-gitlantis"
CHANNEL = "https://www.youtube.com/@Gitlantis"
VERDICTS = {"treasure": "**Treasure**", "good": "**Good**", "skip": "Skip"}
ORDER = {"treasure": 0, "good": 1, "skip": 2}
RECENT = 10


def cell(text: str) -> str:
    return text.replace("|", "\\|")


def code(text: str) -> str:
    return ", ".join(f"`{part.strip()}`" for part in text.split(",")) if text else ""


def row(t: dict) -> str:
    return (f"| [{t['name']}](https://github.com/{t['repo']}) | {cell(code(t.get('replaces', '')))} | {cell(t['best_for'])} "
            f"| {t['language']} | {t['license']} | {VERDICTS[t['verdict']]} | [▶ video]({t['video']}) |")


HEADER = "| Tool | Replaces | Best for | Language | License | Verdict | Video |\n|---|---|---|---|---|---|---|"

INTRO = f"""Open-source tools we actually installed and tested on **[Gitlantis]({CHANNEL})**, the YouTube channel that
dives into GitHub so you don't have to.

Every tool on this list was run by us on a real task, side by side with what it replaces, and each one links to the
exact moment in the video where we test it. Licenses are checked on the day we write the video. Verdicts:

- **Treasure**: install it today.
- **Good**: worth a try if it fits how you work.
- Skip: we tried it so you don't have to.
"""

FOOTER = f"""## Suggest a tool

Know an open-source project we should test? [Open an issue]({REPO_URL}/issues/new) with a link and what it replaces.
We add a tool here only after we have tested it in a video.

## License

[CC0 1.0](LICENSE): use this list however you like. The tools themselves keep their own licenses.
"""


def main() -> None:
    data = tomllib.loads((ROOT / "data" / "tools.toml").read_text(encoding="utf-8"))
    categories: dict[str, str] = data["categories"]
    tools: list[dict] = data.get("tool", [])
    for t in tools:
        assert t["category"] in categories, f"unknown category {t['category']!r} for {t['name']}"
        assert t["verdict"] in VERDICTS, f"unknown verdict {t['verdict']!r} for {t['name']}"

    pages = ROOT / "categories"
    pages.mkdir(exist_ok=True)
    for old in pages.glob("*.md"):
        old.unlink()

    toc = []
    for key, title in categories.items():
        items = sorted((t for t in tools if t["category"] == key), key=lambda t: (ORDER[t["verdict"]], t["name"].lower()))
        if not items:
            continue
        toc.append(f"- [{title}](categories/{key}.md) ({len(items)})")
        body = "\n".join(row(t) for t in items)
        (pages / f"{key}.md").write_text(
            f"# {title}\n\n[← All categories](../README.md)\n\n{HEADER}\n{body}\n", encoding="utf-8", newline="\n")

    # newest test date first; on the same date, the tool added last to tools.toml first
    recent = [t for _, t in sorted(enumerate(tools), key=lambda it: (it[1]["tested"], it[0]), reverse=True)][:RECENT]
    readme = "\n".join([
        "# Awesome Gitlantis", "", INTRO,
        f"## Categories\n\n{len(tools)} tools so far.\n", "\n".join(toc), "",
        "## Recently tested\n", HEADER, "\n".join(row(t) for t in recent), "",
        FOOTER,
    ])
    (ROOT / "README.md").write_text(readme, encoding="utf-8", newline="\n")
    print(f"{len(tools)} tools, {len(toc)} category pages")


if __name__ == "__main__":
    main()
