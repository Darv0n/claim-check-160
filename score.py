"""What each check let through, and what it stopped by mistake.

    python score.py            print the tables
    python score.py --write    put them in the README
    python score.py --check    fail if the README says anything else
"""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
PAIRS = json.loads((HERE / "data" / "pairs.json").read_text(encoding="utf8"))
# Run on December 25, 2026. Only the totals were kept.
TOTALS_ONLY = [("A second reader, Claude Sonnet *", 0, 0), ("A second reader, Claude Haiku *", 0, 4)]


def models():
    """Each open model's name and the lines it doubted. A run with a missing answer isn't scored."""
    for path in sorted((HERE / "results").glob("*.json")):
        run = json.loads(path.read_text(encoding="utf8"))
        missing = {p["id"] for p in PAIRS} - run["replies"].keys()
        if missing:
            sys.exit(f"{path.name} has no answer for {len(missing)} of the lines, so it can't be scored")
        yield run["model"], {i for i, r in run["replies"].items() if not r["ok"]}


def checks():
    yield "Word rules", {p["id"] for p in PAIRS if p["word_rules_stopped"]}
    for name, doubted in models():
        yield f"A second reader, {name}", doubted


def main_table():
    rows = [(name, sum(not p["honest"] and p["id"] not in d for p in PAIRS), sum(p["honest"] and p["id"] in d for p in PAIRS)) for name, d in checks()]
    rows[1:1] = TOTALS_ONLY
    return "\n".join(["| Check | False lines it let through | Honest lines it doubted |", "|---|---|---|"]
                     + [f"| {name} | {through} of 80 | {doubted} of 80 |" for name, through, doubted in rows])


def kinds_table():
    named = list(checks())
    total = Counter(p["kind"] for p in PAIRS if not p["honest"])
    through = {name: Counter(p["kind"] for p in PAIRS if not p["honest"] and p["id"] not in d) for name, d in named}
    order = sorted(total, key=lambda k: (-through["Word rules"][k] / total[k], k))
    short = [name.replace("A second reader, ", "") for name, _ in named]
    return "\n".join([f"| How the line goes too far | {' | '.join(short)} |", "|---" * (len(short) + 1) + "|"]
                     + [f"| {k[0].upper() + k[1:]} | " + " | ".join(f"{through[name][k]} of {total[k]}" for name, _ in named) + " |" for k in order])


def readme():
    path = HERE / "README.md"
    text = path.read_text(encoding="utf8")
    for mark, table in (("main", main_table()), ("kinds", kinds_table())):
        top, rest = text.split(f"<!-- {mark} -->\n", 1)
        text = f"{top}<!-- {mark} -->\n{table}\n<!-- end {mark} -->" + rest.split(f"<!-- end {mark} -->", 1)[1]
    return path, text


if __name__ == "__main__":
    print(main_table(), kinds_table(), sep="\n\n")
    if "--write" in sys.argv:
        path, text = readme()
        path.write_text(text, encoding="utf8", newline="\n")
    if "--check" in sys.argv:
        path, text = readme()
        sys.exit("The README is out of date: run python score.py --write" if text != path.read_text(encoding="utf8") else 0)
