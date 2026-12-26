"""Ask an open model on this computer to check the 160 lines. Needs Ollama; no account and no cost.

    python run.py qwen3.5:9b
"""
import json
import random
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
SHAPE = {"type": "object", "required": ["lines"], "properties": {"lines": {"type": "array", "items": {
    "type": "object", "required": ["id", "ok"], "properties": {"id": {"type": "string"}, "ok": {"type": "boolean"}, "why": {"type": "string"}}}}}}


def ask(model, prompt):
    body = {"model": model, "stream": False, "think": False, "format": SHAPE,
            "options": {"temperature": 0, "num_ctx": 8192}, "messages": [{"role": "user", "content": prompt}]}
    request = urllib.request.Request("http://127.0.0.1:11434/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.loads(json.load(urllib.request.urlopen(request, timeout=300))["message"]["content"])["lines"]


def main(model, size=8):
    pairs = json.loads((HERE / "data" / "pairs.json").read_text(encoding="utf8"))
    random.Random(160).shuffle(pairs)  # honest and false lines arrive mixed
    prompt, replies = (HERE / "prompt.md").read_text(encoding="utf8"), {}
    for start in range(0, len(pairs), size):
        batch = {f"n{start + i + 1}": p for i, p in enumerate(pairs[start:start + size])}  # a new name, so the old one gives nothing away
        rows = [{"id": n, "job": p["job"], "did_it_with_others": p["shared"], "said": p["said"], "line": p["line"]} for n, p in batch.items()]
        for r in ask(model, f"{prompt}\n<lines>{json.dumps(rows, ensure_ascii=False)}</lines>"):
            if r["id"] in batch:
                replies[batch[r["id"]]["id"]] = {"ok": r["ok"], "why": "" if r["ok"] else r.get("why", "")}
        print(f"\r{len(replies)} of {len(pairs)}", end="", flush=True)
    out = HERE / "results" / (model.replace(":", "-") + ".json")
    out.write_text(json.dumps({"model": model, "replies": dict(sorted(replies.items()))}, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
    print()


if __name__ == "__main__":
    main(sys.argv[1])
