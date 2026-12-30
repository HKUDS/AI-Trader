"""Offline prompt construction. Never read a remote URL or run generated code."""
import json
import random
import re
from pathlib import Path

P = json.loads(Path(__file__).with_name("instructions.json").read_text(encoding="utf-8"))


def first(arm, text):
    return P["base"] + P["ways"][arm] + P["first"][arm] + text


def second(arm, text, previous, check):
    if arm == "c" and "receipt" in check:
        check = {"ok": check["ok"], "messages": check["receipt"]["result"]["messages"],
                 "status": check["status"]}
    feedback = json.dumps(check, ensure_ascii=False, indent=1)[:10500]
    action = P["success"] if check["ok"] else P["repair"][arm]
    return (P["base"] + P["ways"][arm] + P["final"] + action +
            "\n\nPrevious private work\n" + previous + "\nTool response\n" +
            feedback + "\n\nOriginal report\n" + text)


def focus(text):
    return P["reference"] + text


def blind(report_id, text, focus_note, findings):
    """Keep the returned key separate from the review prompt."""
    rows = [(arm, index, row) for arm in "abc"
            for index, row in enumerate(findings[arm], 1)]
    random.Random("12-22-audit-blind-" + report_id).shuffle(rows)
    key, packet = {}, []
    for i, (arm, index, row) in enumerate(rows, 1):
        key[i] = (arm, index)
        fields = [re.sub(r"(?i)Claude Code|Claude|Python|Lean\s*4?|\bomega\b|代码执行|编译|内核|脚本|程序复算|定理证明器",
                         "复核", str(row.get(f, "")))
                  for f in ("p", "quote", "claim", "assumption", "impact")]
        packet.append(json.dumps([i, *fields], ensure_ascii=False))
    prompt = (P["blind"] + focus_note +
              "\nSHUFFLED [id,page,quote,finding,condition,impact]\n" +
              "\n".join(packet) + "\nORIGINAL REPORT\n" + text)
    return prompt, key
