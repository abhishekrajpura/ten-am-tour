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

The model does not decide. It answers three narrow questions about the on-site texts
only: did the sender see it themselves, which entrance opened, and how. It never sees
the older thread, so a green check from the morning update cannot sway it. The address
is a plain text match in code. Then code compares the four facts with what the listing
says the buyer has.

Each property is one JSON file in `scenarios/`: the address, the buyer's entrance and
method, the thread, and the test cases. Two are included: a house with a keypad
(`juniper`) and a condo unit with a lockbox (`harbour`).

## Run it

Needs Python 3.9+ and the Claude Code CLI (`claude`), signed in. No other packages.

```bash
python run_tests.py v1 v2 v3 --runs 5
```

```bash
python run_tests.py v3 --runs 10 --html report.html
```

Every case is run several times, because one pass proves little with a model. A case
passes only if every run is right. Wrong sends and wrong holds are counted apart.

## Results

30 cases across two properties (22 hold, 8 send), each run 10 times, 300 decisions per version:

| Version | Cases passing all 10 runs | Wrong sends | Wrong holds | Median time |
|---|---|---|---|---|
| v1: model gives the verdict | 25 of 30 | 0 | 35 | 2.9s |
| v2: v1 plus "newest message wins" | 27 of 30 | 11 | 0 | 3.0s |
| v3: model reports facts, code decides | 30 of 30 | 0 | 0 | 2.6s |

A wrong send tells a buyer they are set when they are not. A wrong hold costs a human
a look. v2's 11 wrong sends were almost all a bare "I'm in".

Full run-by-run grid: [report.html](report.html).

## What went wrong on the way

**v1: ask the model for a verdict.** I expected it to send on "I'm in". It did not. It
caught the yard and the garage every time. It failed the other way: it held most
messages where the front door really was verified. An assistant that never says yes
is just a slower human.

**v2: add a rule, "the newest on-site message wins."** The wrong holds went away. But
in the condo scenario a bare "I'm in" (the agent was in the lobby) was now sent. The
rule fixed one failure by opening the one Ben wrote about.

**v3: the model reports facts, code decides.** Three bugs before it held up:

1. I asked for an extra fact, "opened from outside". The model said "unknown" unless
   those exact words appeared, so verified messages were held. Removed.
2. The model sometimes read "Juniper Ln" as street "unknown". A street name is a text
   match, so it moved out of the prompt and into code.
3. The gate read only the last text. No test failed on this; I found it while writing
   the text-back. Once the gate asks "which street?", the answer arrives as a second
   text with no door facts in it. It now reads all on-site texts together, and a later
   text overrides an earlier one ("scratch that, it was the side gate").

## What this does not prove

- 30 cases on two made-up threads. Real messages will be messier.
- One small model (Claude Haiku) through the CLI. Other models will score differently.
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
