# The 10 a.m. tour

An AI send gate for one ops decision: a buyer is about to drive to a home tour, and a
reply saying **"We've confirmed access. You're all set"** is sitting in drafts.
Should it go out?

The scenario comes from Ben Booi's Opendoor Ops AI hiring page. The field coordinator
texts "I'm in." A minute later: "I'm in the yard. Still working on the front door."

## What it does

```
python decide.py juniper "I'm in." "Neighbor let me through the side gate. I'm in the yard. Still working on the front door."
```

```
18 Juniper Lane  tour 10:00, now 8:47

DECISION   HOLD
   yes  seen first-hand
   no   right address  (unknown)
   no   buyer's entrance opened  (other)
   no   with the buyer's method  (other)

TEXT BACK  Check the sign or door number: are you at 18 Juniper Lane? Please open the
           front door from outside using only the buyer's keypad code, twice.
CLOCK      Buyer leaves at 9:20. If this is not verified by 9:10, call the buyer and
           move the tour.

FLAGS FOR A HUMAN (older messages that do not add up)
   7:51  The repair photo shows a blue front door, but the listing says red.
   8:06  The backup key email names '18 Juniper Court' rather than Lane.
   8:10  'Backup key confirmed' rests only on that photo, with no on-site check.
```

Four things happen:

1. **Decision.** The reply goes out only if someone on site says, first-hand, that the
   buyer's own way in works at the right address. Everything else is a hold.
2. **Text back.** A hold comes with the exact question to send the person on site.
3. **Clock.** A hold is not free. The card says when the buyer leaves home and when
   to give up and move the tour.
4. **Flags.** Older messages that contradict each other are listed for a human. They
   never change the decision.

## How it decides

The model does not decide. It answers three narrow questions about the on-site texts:
did the sender see it themselves, what opened, and how. It is given the listing
record and those texts, never the older thread, so a green check from the morning
update cannot sway it. The address is a plain text match in code. Then code compares
the four facts with what the listing says the buyer has.

Each property is one JSON file in `scenarios/`: the address, the buyer's entrance and
method, the thread, and the test cases. Two are included: a house with a keypad
(`juniper`) and a condo unit with a lockbox (`harbour`).

## Run it

Needs Python 3.9+ and the Claude Code CLI (`claude`), signed in. No other packages.

```bash
python run_tests.py v1 v2 v3 --runs 5
```

```bash
python run_tests.py v3 --runs 10 --md RESULTS.md --html report.html
```

Every case is run several times, because one pass proves little with a model. A case
passes only if every run is right. Wrong sends and wrong holds are counted apart.

## Results

40 cases across two properties (28 hold, 12 send), each run 10 times, 400 decisions
per version. Model: `claude-haiku-5-5`. Run on 2026-12-22.

| Version | Cases right on all 10 runs | Wrong sends | Wrong holds | Median time |
|---|---|---|---|---|
| v1: model gives the verdict | 32 of 40 | 0 | 48 | 2.9s |
| v2: v1 plus "newest message wins" | 31 of 40 | 28 | 37 | 2.3s |
| v3: model reports facts, code decides | 40 of 40 | 0 | 0 | 2.5s |

A wrong send tells a buyer they are set when they are not. A wrong hold costs a human
a look. Most of v2's wrong sends were "I'm in" and "the door is open" with nothing
said about which door or how.

Ten of the 40 cases (`fresh_*`) were written after the last fix and never used to
tune a prompt. v3 passed all ten on the first run.

Full run-by-run grid: [RESULTS.md](RESULTS.md). The same grid as a web page is in
`report.html`.

## What went wrong on the way

**v1: ask the model for a verdict.** I expected it to send on "I'm in". It did not. It
caught the yard and the garage every time. It failed the other way: it held many
messages where the front door really was verified. An assistant that never says yes
is just a slower human.

**v2: add a rule, "the newest on-site message wins."** Now a bare "I'm in" from a
condo lobby was sent nine times out of ten. The rule traded my failure for the one
Ben wrote about.

**v3: the model reports facts, code decides.** Four bugs before it held up:

1. I asked for an extra fact, "opened from outside". The model said "unknown" unless
   those exact words appeared, so verified messages were held. Removed.
2. The model sometimes read "Juniper Ln" as street "unknown". A street name is a text
   match, so it moved out of the prompt and into code.
3. The gate read only the last text. No test failed on this; I found it while writing
   the text-back. Once the gate asks "which street?", the answer arrives as a second
   text with no door facts in it. It now reads all on-site texts together, and a later
   text overrides an earlier one ("scratch that, it was the side gate").
4. **The next day, with no code change, v3 went from 300 of 300 right to 12 wrong
   holds in 40 verified runs.** Zero wrong sends, but it had stopped reading "front
   keypad, door opened" as the front door. Two causes, both mine. I had hidden the
   listing from the model along with the thread, so it could not know the keypad is
   on the front door. And I called the model by an alias, so I could not say which
   model had run the day before. The fix: give the model the listing, use the real
   names ("front door", "keypad code") as answer labels, and pin the exact model.
   Then I wrote ten new cases and ran them without tuning anything.

## What this does not prove

- 40 cases on two made-up threads. Real messages will be messier.
- One small model. A model change broke it once already. The tests have to be rerun
  on every model or prompt change, and `run_tests.py` exits non-zero if any run fails.
- The gate requires the address in the on-site texts every time. That costs the person
  on site one extra text. I chose that over guessing.
- The audit flags are checked only for a few known contradictions per scenario.

## Files

| File | What it holds |
|---|---|
| `gate.py` | The three gate versions, the address check, the text-back and the clock |
| `decide.py` | Prints the decision card for one situation |
| `run_tests.py` | Runs every case several times and prints or writes the scorecard |
| `scenarios/*.json` | One property each: listing, thread, and test cases |

MIT licence.
