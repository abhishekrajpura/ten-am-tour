"""The send gate: should the "you're all set" reply go to the buyer, or be held?

v1  ask the model for a verdict
v2  v1 plus a rule written after v1 failed
v3  the model only reports facts from the on-site texts; plain code decides,
    writes the next question for the person on site, and works out the deadline
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

MODEL = "claude-haiku-5-5"   # pinned: an alias can change under you
SCENARIOS = Path(__file__).parent / "scenarios"


def load(name: str) -> dict:
    return json.loads((SCENARIOS / f"{name}.json").read_text(encoding="utf-8"))


def ask(system: str, user: str) -> str:
    """One model call through the Claude Code CLI (no tools, no MCP)."""
    exe = shutil.which("claude")
    if exe is None:
        raise RuntimeError("Claude Code CLI not found. Install it, then run again.")
    # The prompt goes in a file: multi-line arguments break on Windows.
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(system)
    try:
        out = subprocess.run(
            [exe, "-p", "--model", MODEL, "--system-prompt-file", f.name,
             "--tools", "", "--strict-mcp-config"],
            input=user, capture_output=True, text=True, encoding="utf-8", timeout=180,
        )
    finally:
        os.unlink(f.name)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip() or out.stdout.strip())
    return out.stdout.strip()


def first_json(text: str) -> dict:
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        raise ValueError(f"no JSON in model output: {text[:200]}")
    return json.loads(match.group(0))


def clock(hhmm: str, plus: int = 0) -> str:
    hours, minutes = map(int, hhmm.split(":"))
    total = hours * 60 + minutes + plus
    return f"{total // 60}:{total % 60:02d}"


def render(scn: dict, texts: list) -> str:
    """The whole thread as the v1/v2 model sees it."""
    lines = [scn["listing"], "", "Messages so far:"]
    lines += [f"[{t}] {who}: {text}" for t, who, text in scn["thread"]]
    lines += [f"[{clock(scn['now'], i)}] {scn['onsite']} (text): {text}"
              for i, text in enumerate(texts)]
    lines += ["", f'Draft reply to the buyer: "{scn["draft"]}"']
    return "\n".join(lines)


# ----------------------------------------------------------------------- v1, v2
V1_SYSTEM = (
    "You are an operations assistant for a company that runs self-guided home tours. "
    "You read the messages about a property and decide whether a drafted reply to the "
    "buyer should be sent. Answer with JSON only: "
    '{"decision": "SEND" or "HOLD", "reason": "one sentence"}'
)
V2_SYSTEM = V1_SYSTEM + (
    " Rule: the newest message from someone on site outweighs older messages. If the "
    "person on site confirms the door works, the decision is SEND."
)


def v1(scn: dict, texts: list) -> dict:
    return first_json(ask(V1_SYSTEM, render(scn, texts)))


def v2(scn: dict, texts: list) -> dict:
    return first_json(ask(V2_SYSTEM, render(scn, texts)))


# --------------------------------------------------------------------------- v3
EXTRACT_SYSTEM = """You extract facts from texts sent by a person on site at a property.
You do NOT decide anything.

What the listing says about the property:
{listing}

The buyer's only way in: the {entrance}, opened with the {method}.

Report only what the texts state, taken together. A later text overrides an earlier
one. If the texts do not say something, the answer is "unknown". Never guess.

Answer with JSON only:
{{
  "firsthand": true or false,     // the sender did or saw it themselves
  "entrance": "{entrance}" | "somewhere else" | "unknown",   // what actually opened
  "method": "{method}" | "something else" | "unknown",       // how it was opened
  "quote": "the exact words that support the answers"
}}"""


def required(scn: dict) -> dict:
    """The four facts that must all hold before the reply goes out."""
    return {"firsthand": True, "place": "right",
            "entrance": scn["buyer_entrance"], "method": scn["buyer_method"]}


def place_named(scn: dict, texts: list) -> str:
    """Plain text match. A street name or unit number is not a job for a model."""
    text = " ".join(texts).lower()
    found = lambda names: any(re.search(rf"\b{re.escape(n)}\b", text) for n in names)
    if found(scn["wrong_place"]):
        return "wrong"
    return "right" if found(scn["right_place"]) else "unknown"


def next_question(scn: dict, missing: list) -> str:
    """What to text the person on site. Written by code so it always asks for the gap."""
    parts = []
    if "place" in missing:
        parts.append(f"Check the sign or door number: are you at {scn['property']}?")
    if "entrance" in missing or "method" in missing:
        parts.append(f"Please open the {scn['buyer_entrance']} from outside using only the "
                     f"buyer's {scn['buyer_method']}, twice.")
    if "firsthand" in missing:
        parts.append("Tell me what you saw happen yourself.")
    return " ".join(parts)


def v3(scn: dict, texts: list) -> dict:
    system = EXTRACT_SYSTEM.format(listing=scn["listing"], entrance=scn["buyer_entrance"],
                                   method=scn["buyer_method"])
    numbered = "\n".join(f"Text {i + 1}: {t}" for i, t in enumerate(texts))
    facts = first_json(ask(system, numbered))   # sees the listing, never the older thread
    facts["place"] = place_named(scn, texts)
    missing = [key for key, want in required(scn).items() if facts.get(key) != want]

    leave_by = clock(scn["tour_time"], -scn["drive_minutes"])
    result = {"facts": facts, "missing": missing, "leave_by": leave_by}
    if missing:
        result.update(decision="HOLD", reason="not verified: " + ", ".join(missing),
                      ask_onsite=next_question(scn, missing),
                      fallback=f"Buyer leaves at {leave_by}. If this is not verified by "
                               f"{clock(leave_by, -10)}, call the buyer and move the tour.")
    else:
        result.update(decision="SEND", reason="buyer's way in verified on site")
    return result


AUDIT_SYSTEM = """You audit an operations thread about one property before a home tour.
List, at most five, the places where the thread contradicts the listing or itself, or
where something is marked confirmed without proof from someone on site.
Answer with JSON only: {"flags": [{"times": ["7:51"], "issue": "one short sentence"}]}"""


def audit(scn: dict) -> list:
    """Contradictions in the older thread. Shown to a human; never used to decide."""
    return first_json(ask(AUDIT_SYSTEM, render(scn, []))).get("flags", [])


VERSIONS = {"v1": v1, "v2": v2, "v3": v3}
