"""Print the decision card for one situation.

    python decide.py juniper "I'm in."
    python decide.py juniper "I'm in." "Neighbor let me through the side gate. I'm in the yard."
    python decide.py harbour "Concierge buzzed me in, I'm in the building."
"""

import os
import sys
import textwrap
import time
from concurrent.futures import ThreadPoolExecutor

from gate import audit, load, v3, verdict

os.system("")  # turns on colours in the Windows console
GREEN, RED, DIM, BOLD, OFF = "\033[32m", "\033[31m", "\033[2m", "\033[1m", "\033[0m"
LABELS = {"firsthand": "seen first-hand", "place": "right address named",
          "sender_at": "sender is there", "doubt": "no doubt voiced",
          "entrance": "at the buyer's entrance", "method": "with the buyer's method",
          "when": "on this visit", "tries": "at least twice", "trouble": "no failed or forced tries",
          "second_look": "second look finds no problem"}


def wrapped(label: str, text: str) -> str:
    """A bold label, then the text wrapped under itself."""
    lines = textwrap.wrap(text, 76) or [""]
    return f"{BOLD}{label:<11}{OFF}" + ("\n" + " " * 11).join(lines)


def attempt(fn, *args):
    """A failed model call must not crash the card: it becomes a HOLD or an empty list."""
    try:
        return fn(*args), ""
    except Exception as e:
        return None, str(e).strip().splitlines()[0][:100] if str(e).strip() else type(e).__name__


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    try:
        scn, texts = load(sys.argv[1]), sys.argv[2:]
    except FileNotFoundError:
        print(f"No scenario called {sys.argv[1]!r}. Try juniper or harbour.")
        return 2

    started = time.time()
    with ThreadPoolExecutor() as pool:           # decision and audit run side by side
        decision, flags = pool.submit(attempt, v3, scn, texts), pool.submit(attempt, audit, scn)
        (result, error), (flags, audit_error) = decision.result(), flags.result()
    if result is None:                           # no facts, so every fact is missing
        result = verdict(scn, {})
    seconds = time.time() - started

    print(f"\n{BOLD}{scn['property']}{OFF}  {DIM}tour {scn['tour_time']}, now {scn['now']}{OFF}")
    for text in texts:
        print(f"  {scn['onsite']}: \"{text}\"")
    print(f"  Draft to buyer: \"{scn['draft']}\"\n")

    colour = GREEN if result["decision"] == "SEND" else RED
    reads = "  ".join(result.get("reads", []))
    print(f"{BOLD}DECISION   {colour}{result['decision']}{OFF}  {DIM}{seconds:.1f}s"
          f"{'   reads: ' + reads if reads else ''}{OFF}")
    for key, label in LABELS.items():
        got = str(result["facts"].get(key, "no answer"))
        if key == "second_look" and got in ("not asked", "no answer"):
            print(f"   {DIM}--   second look not needed, already a hold{OFF}")
        elif key not in result["missing"]:
            print(f"   {GREEN}yes{OFF}  {label}")
        else:
            why = textwrap.fill(f"({got})", 78, initial_indent=" " * len(label) + "  ",
                                subsequent_indent=" " * 8).lstrip()
            print(f"   {RED}no {OFF}  {label}  {DIM}{why}{OFF}")
    if error:
        print(f"   {RED}model call failed, nothing verified:{OFF} {error}")
    if result["decision"] == "HOLD":
        print("\n" + wrapped("TEXT BACK", result["ask_onsite"]))
        print(wrapped("CLOCK", result["fallback"]))
    print(f"\n{BOLD}FLAGS FOR A HUMAN{OFF} {DIM}(older messages that do not add up){OFF}")
    if audit_error:
        print(f"   {RED}could not check the older messages:{OFF} {audit_error}")
    for flag in flags or []:
        when = " ".join(flag.get("times", []))
        lines = textwrap.wrap(f"{when:<5} {flag.get('issue', '')}", 84, subsequent_indent=" " * 6)
        print("\n".join("   " + line for line in lines or [""]))
    print()
    return 1 if error else 0


if __name__ == "__main__":
    sys.exit(main())
