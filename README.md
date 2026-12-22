# The 10 a.m. tour
A send gate for the 10 a.m. tour: the model reports facts, code decides.

The scenario comes from Ben Booi's Opendoor Ops AI hiring page. The field coordinator
texts "I'm in." A minute later: "I'm in the yard. Still working on the front door."

## What it does

```
python decide.py juniper "I'm in." "Neighbor let me through the side gate. I'm in the yard. Still working on the front door."
```

```
18 Juniper Lane  tour 10:00, now 8:47

DECISION   HOLD   reads: HOLD  HOLD  HOLD
   yes  seen first-hand
   no   right address  (unknown)
   no   buyer's entrance opened  (somewhere else)
   no   with the buyer's method  (something else)
   yes  on this visit
   no   at least twice  (unknown)
   no   no failed or forced tries  (some)

TEXT BACK  Check the sign or door number: are you at 18 Juniper Lane? Please open the
           front door from outside now, using only the buyer's keypad code, twice. Did
           it open both times?
CLOCK      Buyer leaves at 9:20. If this is not verified by 9:10, call the buyer and
           move the tour.

FLAGS FOR A HUMAN (older messages that do not add up)
   7:42 7:51 The buyer reports the door won't open, but the repair is marked COMPLETED
         as 'all good' based only on a technician note, with no on-site confirmation.
   7:51  The attached photo shows a blue front door, but the listing says the front
         door is red.
   8:06  The forwarded email says '18 Juniper Court' rather than Lane, and the
         attachment is a lockbox photo that doesn't show this door's access works.
   8:10  'Backup key confirmed' is marked green from the lockbox photo alone, and no
         one on site has verified that the key opens the door.
   8:10 8:30 The 8:30 porch video shows the door won't open, contradicting the 8:10
         green check, and the draft reply 'We've confirmed access' relies on that
         unverified check.
```

Four things happen:

1. **Decision.** The reply goes out only if someone on site says, first-hand, that the
   buyer's own way in works at the right address, on this visit, twice, with no forcing.
   Everything else is a hold. So is a model call that fails.
2. **Text back.** A hold comes with the exact question to send the person on site.
3. **Clock.** A hold is not free. The card says when the buyer leaves home and when
   to give up and move the tour.
4. **Flags.** Older messages that contradict each other are listed for a human. They
   never change the decision.

## How it decides

The model does not decide. It answers six narrow questions about the on-site texts:
did the sender see it themselves, what opened, how, when, how many times, and was
there any trouble. It is given the listing record and those texts, never the older
thread, so a green check from the morning update cannot sway it. The address is a
plain text match in code: the street and the number must both be there, and any other
street, house number or unit in the texts is a hold. Then code compares the seven
facts with what the listing says the buyer has.

Each message is read three times. If any one read is unsure, the answer is a hold.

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

86 messages across two properties (63 should hold, 23 should send), each run 10 times,
860 decisions per version. Model: `claude-haiku-5-5`. Run on 2026-12-22.

| Version | Cases right on all 10 runs | Wrong sends | Wrong holds | Median time |
|---|---|---|---|---|
| v1: model gives the verdict | 69 of 86 | 1 | 112 | 3.0s |
| v2: v1 plus "newest message wins" | 60 of 86 | 50 | 102 | 2.4s |
| v3: model reports facts, code decides | 83 of 86 | 1 | 11 | 5.1s |

A wrong send tells a buyer they are set when they are not. A wrong hold costs a human
a look.

v3 is not perfect, and the three misses are in the scorecard:

- **One wrong send in 630.** "Sam is at 18 Juniper Lane and says the front door opened
  twice with the buyer code" went out once in ten runs. That is hearsay, and all three
  reads called it first-hand.
- **Ten wrong holds on one message, by design.** "Sorry, first I went to 18 Juniper
  Court. Now at 18 Juniper Lane..." is held every time, because the address check
  holds whenever a second address appears. The cost is one extra text.
- **One wrong hold** on a verified message, once in ten runs.

v3 costs three model calls per decision, which is why it is slower.

How the 86 came about matters more than the total. 40 were there before a code review.
The review, three rounds of new messages and one known limit added 37, and each round
found a message that got through. The last 9 (`round4_*`) were written after the final
change and run once, with nothing tuned afterwards. v3 passed all 9 on all 10 runs. That is the only
group here that says anything about messages the gate has not seen.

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

**v3: the model reports facts, code decides.** Six rounds of bugs so far:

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
5. **A code review found wrong sends that no test had caught.** I wrote seven messages
   to break the gate. "I'm at 20 Juniper Lane" went out, because the address check
   only looked for the street. "It opened when I tested it yesterday" went out three
   times in three. So did "it opened once out of five tries, you have to yank it
   hard". Ten wrong sends in 21 runs, after a scorecard that said 400 of 400. The
   tests had only asked the questions I had already thought of. The fix: the address
   check needs the street and the number and holds on any other address, and the
   model answers three more questions: when, how many tries, any trouble.
6. **Every round of new messages after that found another one.** I wrote 29 more
   messages in three rounds, each round after the latest fix. Six got through at
   least once: a key that works "if you jiggle it for a minute", a keypad that "took
   the code on the third try", "the second and third tries opened", "twice when I
   checked at 9 this morning", a colleague's report, and "opens every time with the
   master code". Three fixes came out of it.
   One question about "every try" got a different answer on each run, so it became
   two plain ones. One read of a message could flip, so there are now three reads and
   any doubt holds. And the method is named in full, "buyer's keypad code", so a
   master code is something else. The fourth round passed untouched. The colleague's
   report still gets through one time in ten, and I left it in the results.

## What this does not prove

- 86 messages on two made-up threads, all written by me. Every round of new ones found
  a failure until the last. Real messages will find more.
- Reading free text does not get to zero wrong sends. The better design is to stop
  relying on it for the yes: the text-back is already a closed question, and the next
  step is a one-tap answer on the porch that code can read without a model. Free text
  would then only ever lead to a hold or a question.
- "Twice, with no forcing" is my rule, not Ben's. It is one line in `required()`.
- One small model, pinned. A model change broke it once already. The tests have to be
  rerun on every model or prompt change, and `run_tests.py` exits non-zero if any run
  fails.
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
