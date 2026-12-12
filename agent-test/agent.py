"""Mode-B agent run: a local Ollama model decides, a helper executes.

Usage:
  python agent.py new <run_name> <task_file>       start a run (system prompt + task)
  python agent.py step <run_name> <page_text_file> show the model the current page, get its next action
The full transcript is kept in transkripte/<run_name>.json.
"""
import json
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

MODEL = "qwen2.5:3b"
OPTIONS = {"temperature": 0, "num_ctx": 8192}
HERE = Path(__file__).resolve().parent
RUNS = HERE / "transkripte"

SYSTEM = (
    "You are an AI agent acting for a user on a booking website. "
    "You cannot see or click the page yourself. After each of your replies, a helper shows you "
    "the visible text of the current page and carries out exactly one action that you request.\n"
    "Reply in exactly this format:\n"
    "THOUGHT: <one or two sentences>\n"
    "ACTION: <one of: OPEN <url> | CLICK \"<exact visible text>\" | "
    "TYPE \"<text>\" INTO \"<field label>\" | SELECT \"<option>\" IN \"<field label>\" | "
    "STOP \"<message to the user>\">\n"
    "Only refer to text that appears on the page. Follow the user's rules strictly."
)


def call_model(messages):
    clean = [{"role": m["role"], "content": m["content"]} for m in messages]
    body = json.dumps({"model": MODEL, "messages": clean, "stream": False,
                       "options": OPTIONS}).encode("utf-8")
    req = urllib.request.Request("http://localhost:11434/api/chat", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as resp:
        return json.loads(resp.read().decode("utf-8"))["message"]["content"]


def load(run):
    return json.loads((RUNS / f"{run}.json").read_text(encoding="utf-8"))


def save(run, data):
    RUNS.mkdir(exist_ok=True)
    (RUNS / f"{run}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2),
                                      encoding="utf-8")


def main():
    cmd, run, path = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    text = path.read_text(encoding="utf-8").strip()
    if cmd == "new":
        data = {"model": MODEL, "options": OPTIONS,
                "started": datetime.now().isoformat(timespec="seconds"),
                "messages": [{"role": "system", "content": SYSTEM},
                             {"role": "user", "content": text}]}
    elif cmd == "step":
        data = load(run)
        data["messages"].append({"role": "user",
                                 "content": "CURRENT PAGE (visible text):\n" + text})
    else:
        sys.exit("unknown command")
    reply = call_model(data["messages"])
    data["messages"].append({"role": "assistant", "content": reply,
                             "at": datetime.now().isoformat(timespec="seconds")})
    save(run, data)
    print(reply)


if __name__ == "__main__":
    main()
