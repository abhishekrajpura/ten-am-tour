"""Print the decision card for one situation.

    python decide.py juniper "I'm in."
    python decide.py juniper "I'm in." "Neighbor let me through the side gate. I'm in the yard."
    python decide.py harbour "Concierge buzzed me in, I'm in the building."
"""

import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from gate import audit, load, v3

os.system("")  # turns on colours in the Windows console
GREEN, RED, DIM, BOLD, OFF = "\033[32m", "\033[31m", "\033[2m", "\033[1m", "\033[0m"
LABELS = {"firsthand": "seen first-hand", "place": "right address",
          "entrance": "buyer's entrance opened", "method": "with the buyer's method"}


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    scn, texts = load(sys.argv[1]), sys.argv[2:]

    started = time.time()
    with ThreadPoolExecutor() as pool:           # decision and audit run side by side
        decision, flags = pool.submit(v3, scn, texts), pool.submit(audit, scn)
        result, flags = decision.result(), flags.result()
    seconds = time.time() - started

    print(f"\n{BOLD}{scn['property']}{OFF}  {DIM}tour {scn['tour_time']}, now {scn['now']}{OFF}")
    for text in texts:
        print(f"  {scn['onsite']}: \"{text}\"")
    print(f"  Draft to buyer: \"{scn['draft']}\"\n")

    colour = GREEN if result["decision"] == "SEND" else RED
    print(f"{BOLD}DECISION   {colour}{result['decision']}{OFF}  {DIM}{seconds:.1f}s{OFF}")
    for key, label in LABELS.items():
        ok = key not in result["missing"]
        print(f"   {GREEN + 'yes' if ok else RED + 'no '}{OFF}  {label}"
              f"{'' if ok else DIM + '  (' + str(result['facts'].get(key)) + ')' + OFF}")
    if result["decision"] == "HOLD":
        print(f"\n{BOLD}TEXT BACK  {OFF}{result['ask_onsite']}")
        print(f"{BOLD}CLOCK      {OFF}{result['fallback']}")
    print(f"\n{BOLD}FLAGS FOR A HUMAN{OFF} {DIM}(older messages that do not add up){OFF}")
    for flag in flags:
        print(f"   {DIM}{'/'.join(flag.get('times', []))}{OFF}  {flag.get('issue', '')}")
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
