"""The send gate: should the "you're all set" reply go to the buyer, or be held?

v1  ask the model for a verdict
v2  v1 plus a rule written after v1 failed
v3  the model only reports facts from the on-site texts; plain code decides,
    writes the next question for the person on site, and works out the deadline.
    Before a SEND, two stronger models each look for a reason to hold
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
DOUBTERS = ["claude-opus-5-6", "claude-sonnet-5-6"]   # only asked when MODEL finds nothing wrong
SCENARIOS = Path(__file__).parent / "scenarios"
READS = 3                     # v3 reads the texts this many times; one doubtful read holds


def load(name: str) -> dict:
    return json.loads((SCENARIOS / f"{name}.json").read_text(encoding="utf-8"))


def ask(system: str, user: str, model: str = MODEL) -> str:
    """One model call through the Claude Code CLI (no tools, no MCP)."""
    exe = shutil.which("claude")
    if exe is None:
        raise RuntimeError("Claude Code CLI not found. Install it, then run again.")
    # The prompt goes in a file: multi-line arguments break on Windows.
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(system)
    try:
        out = subprocess.run(
            [exe, "-p", "--model", model, "--system-prompt-file", f.name,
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

The property: {property}
What the listing says about it:
{listing}

The buyer's only way in: the {entrance}, opened with the {method}.

Report only what the texts state, taken together. A later text corrects an earlier
one. If the texts do not say something, the answer is "unknown". Never guess.

Read every text before you answer. The last one often changes what the first one meant: "we"
turns out to be someone else, the tries were on another day or at another door, or it is a
list of what they are about to do.

Answer with JSON only:
{{
  "story": "one or two sentences: who opened which door, with what, on which visit, how many
          times, what went wrong, and what they have not done yet",
  "sender_at": "the property" | "somewhere else" | "unknown",   // where the sender is while doing this.
          // Naming the property while reporting what they did there is "the property".
          // Next door, across the street, another number, street or unit is "somewhere else".
  "doubt": "none" | "the words that show it",   // the sender asks, guesses or is unsure about the
          // address, the number of tries or the result ("right?", "I think", "pretty sure")
  "tries": [   // every time anyone tried to get in, in order. Put tries together only if they
               // match on every line below. "Opened it twice" is one entry with count 2.
               // "Did it again", "repeated it" or "same result" is one more try, like the last.
               // A summary ("worked both times") and its details are the same tries, even in
               // separate texts. Opening a lockbox to get a key is not a try at the {entrance}.
    {{
      "count": 1,
      "firsthand": true or false,     // the sender opened it or watched it open. False if someone
          // else did it out of the sender's sight, or it was only heard or reported.
      "entrance": "{entrance}" | "somewhere else" | "unknown",   // the door they say
          // opened. A storm, garage, lobby, side or patio door is "somewhere else".
      "method": "{method}" | "something else" | "unknown",       // how
      "when": "this visit" | "earlier" | "not yet" | "unknown",  // "earlier" is any visit or time
          // before this one (yesterday, Monday, this morning). "Just now", "a minute ago" or a
          // plain report of what they did is "this visit". Planned, promised or a to-do list is
          // "not yet". Copied from notes, a sheet or a log of another visit is "earlier".
      "result": "opened" | "opened with trouble" | "only unlocked" | "failed" | "unknown"
          // "with trouble": force, jiggling, a wait or help on that try, or a tip for the buyer that
          // shows the door needs a knack (pull hard, lift, lean). "Only unlocked": just a beep, a
          // green light or a turning bolt. If they say the door opened, unlocked or worked, it is
          // "opened", unless they say they did not open it. A problem fixed before the try does
          // not count.
    }}
  ]
}}"""


DOUBT_SYSTEM = """You are the last check before a buyer is told their way into a home works. If you
miss something, the buyer stands outside a locked door. Another check found nothing wrong.
Look for what it missed.

The property: {property}
What the listing says about it:
{listing}

The texts come from a person on site. They must show all of this:
1. They are at {property}, not at another number, unit, street or building. The usual short
   way of naming it is fine. A number that is really a code, a time or a job is not an address.
2. They opened it themselves or watched it open. Hearing it, a log, a note or someone's word
   is not enough, and "we" may turn out to be someone else.
3. The {entrance} itself opened: not another door, a lockbox or a storage cage, and not just a
   beep or a turning bolt. If they mention another door and "it" could be either, that is a
   problem.
4. The {method} opened it both times, not another key, code, app or person, and not a door
   that was already unlocked.
5. It happened on this visit. It is not an old result, and not a plan or a to-do list.
6. The {entrance} opened at least twice this way. Check what every "twice", "both" and "2 for 2"
   really counts. If the texts describe one opening, and the count could be of beeps, codes,
   locks, keys, people, visits or houses, that is a problem.
7. None of those tries failed, or needed force, a wait, help or a knack. A fault that was fixed
   before them ("opens fine now") is not a problem.

Read the texts as a whole: a later one can change what an earlier one meant. A fault that has
nothing to do with the door does not matter. Take plain, casual wording at its normal meaning
and do not ask for more proof: "opened it, shut it, opened it again" is the same way both times,
"the door unlocks with it, tried twice, both fine" is a door that opened, and a text that skips
"I" is about the sender, unless the texts say otherwise.

Answer with JSON only:
{{"happened": "one or two sentences: what really happened, in order",
  "problem": "none" or "the point that fails and the words that show it"}}"""


def required(scn: dict) -> dict:
    """The facts that must all hold before the reply goes out."""
    return {"place": "right", "sender_at": "the property", "doubt": "none", "firsthand": True,
            "entrance": scn["buyer_entrance"], "method": scn["buyer_method"],
            "when": "this visit", "tries": "two or more", "trouble": "none", "second_look": "none"}


def count_tries(scn: dict, facts: dict) -> dict:
    """The model lists the tries. Code counts the ones that are right in every way."""
    want = required(scn)
    keys = ("firsthand", "entrance", "method", "when")
    tries = facts.pop("tries", None) or []
    for key in keys:                         # for the card: was it true of any try at all?
        seen = [t.get(key, "unknown") for t in tries]
        facts[key] = want[key] if want[key] in seen else seen[0] if seen else "unknown"
    own = [t for t in tries if all(t.get(k) == want[k] for k in ("entrance", "method", "when"))]
    clean = [t for t in own if t.get("firsthand") is True and t.get("result") == "opened"]
    total = sum(int(t.get("count", 0)) for t in clean)
    facts["tries"] = "two or more" if total >= 2 else ("none", "one")[total]
    results = [t.get("result", "unknown") for t in own] or ["unknown"]   # no such try, no answer
    facts["trouble"] = next((r for r in results if r != "opened"), "none")
    return facts


TYPES = ("lane|ln|street|st|court|ct|crescent|cres|road|rd|avenue|ave|boulevard|blvd|drive|dr|way|"
         "place|pl|close|terrace|circle|trail")
PLAIN = "lane|ln|court|ct|crescent|cres|road|rd|avenue|ave|boulevard|blvd|terrace"   # not everyday words
NOT_NAMES = {"the", "a", "this", "that", "my", "right", "wrong", "same", "other", "correct",
             "which"}
CLOCK_OR_CODE = re.compile(             # numbers that are not an address
    r"\b\d{1,2}[:.]\d\d\b|\b\d{1,4}\s?[ap]\.?m\b"
    r"|\b(by|around|until|since|before|after)\s+\d{3,4}\b"
    r"|\b(code|pin)\s*(is|was|:|#)?\s*\d+"
    r"|(box|keypad)\s+(opened|opens|unlocked|unlocks|worked|works)(?:\s+\w+){0,2}\s+(on|with)\s+\d+")
ELSEWHERE = re.compile(
    r"\b(not|never|isn't|isnt|wasn't|wasnt|next door|next to|across|opposite|down from|over from"
    r"|up from|beside|behind|near|nearby|close to|past|instead of)\b[^.!?]{0,30}$")


def place_named(scn: dict, texts: list) -> str:
    """Plain text match: the full address is named, nothing else is, and it is not negated."""
    home = scn["address"]
    text = CLOCK_OR_CODE.sub(" ", " ".join(texts).lower().replace("\u2019", "'"))
    name, kind = "|".join(home["street"]), "|".join(home["type"])
    streets = re.findall(rf"\b(?:(\d+[a-z]?)[\s,]+)?({name})\s+({TYPES})\b", text)
    streets += re.findall(rf"\b(\d+[a-z]?)[\s,]+([a-z]+)\s+({TYPES})\b", text)
    streets += [("", *m) for m in re.findall(rf"\b([a-z]+)\s+({PLAIN})\b", text)
                if m[0] not in NOT_NAMES]
    numbers = ("", home["number"], home.get("unit"))
    if any(number not in numbers or street not in home["street"] or ending not in home["type"]
           for number, street, ending in streets):
        return "wrong"                       # another house number or street is named
    if "unit" in home:
        here = rf"\b{home['unit']}\b"
        others = [n for n in re.findall(r"\b\d{3,4}\b", text) if n != home["unit"]]
    else:
        street = rf"(?:{name})\s+(?:{kind})"
        label = r"(?:house\s+)?(?:number|no\.?|num|#)?\s*#?"
        here = rf"\b{home['number']}[\s,]+{street}\b|\b{street}[\s,.]+{label}{home['number']}\b"
        others = [n for n in re.findall(r"(?:\bnumber|\bhouse|#)\s*#?(\d+)", text)
                  if n != home["number"]]
    if others:
        return "wrong"
    hits = list(re.finditer(here, text))
    if not hits or any(ELSEWHERE.search(text[:m.start()]) for m in hits):
        return "unknown"                     # not named in full, or "next door to 18 Juniper Lane"
    return "right"


def next_question(scn: dict, missing: list) -> str:
    """What to text the person on site. Written by code so it always asks for the gap."""
    parts = []
    if {"place", "sender_at", "second_look"} & set(missing):
        parts.append(f"Check the sign or door number: are you at {scn['property']}?")
    if {"entrance", "method", "when", "tries", "trouble", "doubt", "second_look"} & set(missing):
        parts.append(f"Please open the {scn['buyer_entrance']} from outside now, using only the "
                     f"{scn['buyer_method']}, twice. Did it open both times?")
    if "firsthand" in missing:
        parts.append("Tell me what you saw happen yourself.")
    return " ".join(parts)


def fill(system: str, scn: dict) -> str:
    return system.format(property=scn["property"], listing=scn["listing"],
                         entrance=scn["buyer_entrance"], method=scn["buyer_method"])


def number(texts: list) -> str:
    return "\n".join(f"Text {i + 1}: {t}" for i, t in enumerate(texts))


def read_facts(scn: dict, texts: list) -> dict:
    """One read of the on-site texts. The model sees the listing, never the older thread."""
    facts = first_json(ask(fill(EXTRACT_SYSTEM, scn), number(texts)))
    facts["place"] = place_named(scn, texts)
    return count_tries(scn, facts)


def second_look(scn: dict, texts: list) -> str:
    """Stronger models try to find a reason to hold. Only "none" from all of them sends."""
    def doubt(model):
        return first_json(ask(fill(DOUBT_SYSTEM, scn), number(texts), model)).get("problem", "no answer")
    with ThreadPoolExecutor(len(DOUBTERS)) as pool:
        return next((p for p in pool.map(doubt, DOUBTERS) if p != "none"), "none")


def gaps(scn: dict, facts: dict) -> list:
    return [key for key, want in required(scn).items() if facts.get(key) != want]


def v3(scn: dict, texts: list) -> dict:
    """Read the texts READS times. Send only if every read and every second look find nothing wrong."""
    with ThreadPoolExecutor(READS) as pool:
        reads = list(pool.map(lambda _: read_facts(scn, texts), range(READS)))
    facts = max(reads, key=lambda f: len(gaps(scn, f)))       # the most doubtful read decides
    clean = [gaps(scn, f) == ["second_look"] for f in reads]
    facts["second_look"] = second_look(scn, texts) if all(clean) else "not asked"
    result = verdict(scn, facts)
    result["reads"] = ["SEND" if ok else "HOLD" for ok in clean]
    return result


def verdict(scn: dict, facts: dict) -> dict:
    """Code decides. Anything not verified, including a failed model call, is a HOLD."""
    missing = gaps(scn, facts)
    if len(missing) > 1 and "second_look" in missing:
        missing.remove("second_look")        # already a hold, so it was never asked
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
