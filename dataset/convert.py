#!/usr/bin/env python3
"""Meta-search dataset builder + format converter (stdlib only).

Canonical record: {id, type, prompt, answer, fields{...}}
Formats: text, openai (ChatGPT chat JSONL), anthropic (Messages JSONL),
gemini (contents JSONL), sharegpt (conversations JSON).
Usage:
  convert.py to <fmt> in.jsonl out   # canonical -> fmt
  convert.py from <fmt> in out.jsonl # fmt -> canonical (prompt/answer)
"""
import csv, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SYSTEM = ("You are a meta-search assistant. Search returns addresses, "
          "not documents: answer with the address/record, the matched "
          "term and layer when relevant.")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(\+81|0)\d{1,4}-\d{1,4}-\d{4}")

def anonymize(s):
    return PHONE.sub("[phone]", EMAIL.sub("[email]", s))

def to_text(recs):
    out = []
    for r in recs:
        out.append("### %s [%s]\nQ: %s\nA: %s\n" %
                   (r["id"], r["type"], r["prompt"], r["answer"]))
    return "\n".join(out)

def to_openai(recs):
    return "\n".join(json.dumps({"messages": [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": r["prompt"]},
        {"role": "assistant", "content": r["answer"]}]},
        ensure_ascii=False) for r in recs) + "\n"

def to_anthropic(recs):
    return "\n".join(json.dumps({"system": SYSTEM, "messages": [
        {"role": "user",
         "content": [{"type": "text", "text": r["prompt"]}]},
        {"role": "assistant",
         "content": [{"type": "text", "text": r["answer"]}]}]},
        ensure_ascii=False) for r in recs) + "\n"

def to_gemini(recs):
    return "\n".join(json.dumps({"systemInstruction":
        {"parts": [{"text": SYSTEM}]}, "contents": [
        {"role": "user", "parts": [{"text": r["prompt"]}]},
        {"role": "model", "parts": [{"text": r["answer"]}]}]},
        ensure_ascii=False) for r in recs) + "\n"

def to_sharegpt(recs):
    return json.dumps([{"id": r["id"], "conversations": [
        {"from": "system", "value": SYSTEM},
        {"from": "human", "value": r["prompt"]},
        {"from": "gpt", "value": r["answer"]}]} for r in recs],
        ensure_ascii=False, indent=1) + "\n"

FORMATS = {"text": ("dataset.txt", to_text),
           "openai": ("openai_chat.jsonl", to_openai),
           "anthropic": ("anthropic_messages.jsonl", to_anthropic),
           "gemini": ("gemini_contents.jsonl", to_gemini),
           "sharegpt": ("sharegpt.json", to_sharegpt)}

def from_format(fmt, text):
    recs = []
    if fmt == "sharegpt":
        for item in json.loads(text):
            conv = {c["from"]: c["value"] for c in item["conversations"]}
            recs.append({"id": item.get("id", ""), "type": "chat",
                         "prompt": conv.get("human", ""),
                         "answer": conv.get("gpt", ""), "fields": {}})
        return recs
    for line in text.splitlines():
        if not line.strip():
            continue
        obj = json.loads(line)
        if fmt == "openai":
            m = {x["role"]: x["content"] for x in obj["messages"]}
            p, a = m.get("user", ""), m.get("assistant", "")
        elif fmt == "anthropic":
            m = {x["role"]: x["content"][0]["text"]
                 for x in obj["messages"]}
            p, a = m.get("user", ""), m.get("assistant", "")
        elif fmt == "gemini":
            m = {x["role"]: x["parts"][0]["text"]
                 for x in obj["contents"]}
            p, a = m.get("user", ""), m.get("model", "")
        else:
            raise SystemExit("unknown format: " + fmt)
        recs.append({"id": "", "type": "chat", "prompt": p,
                     "answer": a, "fields": {}})
    return recs

def main(argv):
    if argv[1] == "to":
        fmt, src, dst = argv[2], argv[3], argv[4]
        recs = [json.loads(l) for l in open(src, encoding="utf-8")
                if l.strip()]
        open(dst, "w", encoding="utf-8").write(FORMATS[fmt][1](recs))
    elif argv[1] == "from":
        fmt, src, dst = argv[2], argv[3], argv[4]
        recs = from_format(fmt, open(src, encoding="utf-8").read())
        open(dst, "w", encoding="utf-8").write(
            "\n".join(json.dumps(r, ensure_ascii=False)
                      for r in recs) + "\n")
    else:
        raise SystemExit(__doc__)

if __name__ == "__main__":
    main(sys.argv)
