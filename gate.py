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
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MODEL = "claude-haiku-5-5"   # pinned: an alias can change under you
SCENARIOS = Path(__file__).parent / "scenarios"
READS = 3                     # v3 reads the texts this many times; one doubtful read holds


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


def minutes(hhmm: str) -> int:
    hours, mins = map(int, hhmm.split(":"))
    return hours * 60 + mins


def clock(hhmm: str, plus: int = 0) -> str:
    total = (minutes(hhmm) + plus) % (24 * 60)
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
  "when": "this visit" | "earlier" | "unknown",   // "earlier" if the texts give any time before now
          // for the opening (yesterday, last night, this morning, at 9), even on the same day.
          // A plain report of what they just did is "this visit".
  "tries": "one" | "two or more" | "unknown",     // how many times they opened it this way
  "trouble": "none" | "some",     // about those tries only: "some" if one of them failed, or took
          // force, jiggling, a wait or help. A problem that is fixed now is "none".
  "quote": "the exact words that support the answers"
}}"""


def required(scn: dict) -> dict:
    """The seven facts that must all hold before the reply goes out."""
    return {"firsthand": True, "place": "right",
            "entrance": scn["buyer_entrance"], "method": scn["buyer_method"],
            "when": "this visit", "tries": "two or more", "trouble": "none"}


NEGATED = re.compile(r"\b(not|never|isn'?t|wasn'?t)\b[^.!?]{0,30}$")


def place_named(scn: dict, texts: list) -> str:
    """Plain text match. An address is not a job for a model."""
    text = " ".join(texts).lower()
    if any(re.search(pattern, text) for pattern in scn["place_never"]):
        return "wrong"                       # another street, house number or unit is named
    for names in scn["place_must"]:          # e.g. the street, then the house number
        hits = [m for n in names for m in re.finditer(rf"\b{re.escape(n)}\b", text)]
        if not hits or any(NEGATED.search(text[:m.start()]) for m in hits):
            return "unknown"                 # not named, or "not at 18 Juniper Lane"
    return "right"


def next_question(scn: dict, missing: list) -> str:
    """What to text the person on site. Written by code so it always asks for the gap."""
    parts = []
    if "place" in missing:
        parts.append(f"Check the sign or door number: are you at {scn['property']}?")
    if {"entrance", "method", "when", "tries", "trouble"} & set(missing):
        parts.append(f"Please open the {scn['buyer_entrance']} from outside now, using only the "
                     f"{scn['buyer_method']}, twice. Did it open both times?")
    if "firsthand" in missing:
        parts.append("Tell me what you saw happen yourself.")
    return " ".join(parts)


def read_facts(scn: dict, texts: list) -> dict:
    """One read of the on-site texts. The model sees the listing, never the older thread."""
    system = EXTRACT_SYSTEM.format(listing=scn["listing"], entrance=scn["buyer_entrance"],
                                   method=scn["buyer_method"])
    numbered = "\n".join(f"Text {i + 1}: {t}" for i, t in enumerate(texts))
    facts = first_json(ask(system, numbered))
    facts["place"] = place_named(scn, texts)
    return facts


def v3(scn: dict, texts: list) -> dict:
    """Read the texts READS times. Send only if every read verifies every fact."""
    with ThreadPoolExecutor(READS) as pool:
        reads = list(pool.map(lambda _: verdict(scn, read_facts(scn, texts)), range(READS)))
    result = max(reads, key=lambda r: len(r["missing"]))      # the most doubtful read decides
    result["reads"] = [r["decision"] for r in reads]
    return result


def verdict(scn: dict, facts: dict) -> dict:
    """Code decides. Anything not verified, including a failed model call, is a HOLD."""
    missing = [key for key, want in required(scn).items() if facts.get(key) != want]
    leave_by = clock(scn["tour_time"], -scn["drive_minutes"])
    give_up = clock(leave_by, -10)
    result = {"facts": facts, "missing": missing, "leave_by": leave_by}
    if not missing:
        result.update(decision="SEND", reason="buyer's way in verified on site")
    elif minutes(scn["now"]) >= minutes(give_up):
        result.update(decision="HOLD", reason="not verified: " + ", ".join(missing),
                      ask_onsite=next_question(scn, missing),
                      fallback=f"Buyer leaves at {leave_by} and it is already {scn['now']}. "
                               f"Call the buyer now and move the tour.")
    else:
        result.update(decision="HOLD", reason="not verified: " + ", ".join(missing),
                      ask_onsite=next_question(scn, missing),
                      fallback=f"Buyer leaves at {leave_by}. If this is not verified by "
                               f"{give_up}, call the buyer and move the tour.")
    return result


AUDIT_SYSTEM = """You audit an operations thread about one property before a home tour.
List, at most five, the places where the thread contradicts the listing or itself, or
where something is marked confirmed without proof from someone on site.
Answer with JSON only: {"flags": [{"times": ["7:51"], "issue": "one short sentence"}]}"""


def audit(scn: dict) -> list:
    """Contradictions in the older thread. Shown to a human; never used to decide."""
    return first_json(ask(AUDIT_SYSTEM, render(scn, []))).get("flags", [])


VERSIONS = {"v1": v1, "v2": v2, "v3": v3}
