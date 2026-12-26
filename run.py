"""Ask an open model on this computer to check the 160 lines. Needs Ollama; no account and no cost.

    python run.py qwen3.5:9b
"""
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
# One line in, one answer out. Shown eight lines at a time, a small model skips some.
SHAPE = {"type": "object", "required": ["lines"], "properties": {"lines": {
    "type": "array", "minItems": 1, "maxItems": 1, "items": {
        "type": "object", "required": ["id", "ok"],
        "properties": {"id": {"type": "string"}, "ok": {"type": "boolean"}, "why": {"type": "string"}}}}}}


def ask(model, prompt):
    body = {"model": model, "stream": False, "think": False, "format": SHAPE,
            "options": {"temperature": 0, "num_ctx": 2048}, "messages": [{"role": "user", "content": prompt}]}
    request = urllib.request.Request("http://127.0.0.1:11434/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.loads(json.load(urllib.request.urlopen(request, timeout=300))["message"]["content"])["lines"][0]


def main(model):
    pairs = json.loads((HERE / "data" / "pairs.json").read_text(encoding="utf8"))
    prompt = (HERE / "prompt.md").read_text(encoding="utf8")

    def check(p):
        # Every line goes in under the same name, so the name gives nothing away.
        row = {"id": "n1", "job": p["job"], "did_it_with_others": p["shared"], "said": p["said"], "line": p["line"]}
        reply = ask(model, f"{prompt}\n<lines>{json.dumps([row], ensure_ascii=False)}</lines>")
        return {"ok": reply["ok"], "why": "" if reply["ok"] else reply.get("why", "")}

    with ThreadPoolExecutor(4) as pool:
        replies = dict(zip((p["id"] for p in pairs), pool.map(check, pairs)))
    out = HERE / "results" / (model.replace(":", "-") + ".json")
    out.write_text(json.dumps({"model": model, "lines_per_request": 1, "replies": replies}, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
    print(len(replies), "lines read by", model)


if __name__ == "__main__":
    main(sys.argv[1])
