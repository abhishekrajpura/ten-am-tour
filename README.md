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
  Field coordinator: "I'm in."
  Field coordinator: "Neighbor let me through the side gate. I'm in the yard. Still working on the front door."
  Draft to buyer: "We've confirmed access. You're all set for 10."

DECISION   HOLD  8.4s   reads: HOLD  HOLD  HOLD
   yes  seen first-hand
   no   right address named  (unknown)
   yes  sender is there
   yes  no doubt voiced
   yes  at the buyer's entrance
   no   with the buyer's method  (unknown)
   yes  on this visit
   no   at least twice  (none)
   no   no failed or forced tries  (unknown)
   --   second look not needed, already a hold

TEXT BACK  Check the sign or door number: are you at 18 Juniper Lane? Please open the
           front door from outside now, using only the buyer's keypad code, twice. Did
           it open both times?
CLOCK      Buyer leaves at 9:20. If this is not verified by 9:10, call the buyer and
           move the tour.

FLAGS FOR A HUMAN (older messages that do not add up)
   7:51 7:42 8:30 The lock repair is marked COMPLETED and 'all good', but the buyer
         reported the door not opening at 7:42 and the field coordinator confirmed it
         still won't open at 8:30.
   7:51  The repair photo shows a blue front door, while the listing says red, so the
         photo may be from another property.
   8:06  The backup key email says '18 Juniper Court', not Juniper Lane, and the key
         photo is not proof that the key opens this door.
   8:10 8:30 Backup key is marked confirmed with no one on site testing it, and the
         8:30 porch video shows the door still does not open.
   8:30  The draft reply 'We've confirmed access. You're all set for 10.' is
         contradicted by the 8:30 porch video, so it should not be sent.
```

Four things happen:

1. **Decision.** The reply goes out only if someone on site says, first-hand, that the
   buyer's own way in works at the right address, on this visit, twice, with no forcing,
   and two stronger models find no reason to doubt it. Everything else is a hold. So is a
   model call that fails.
2. **Text back.** A hold comes with the exact question to send the person on site.
3. **Clock.** A hold is not free. The card says when the buyer leaves home and when
   to give up and move the tour.
4. **Flags.** Older messages that contradict each other are listed for a human. They
   never change the decision.

## How it decides

The first model does not decide. It lists every try the texts describe: who did it, which
door, with what, when, and what happened. It also says where the sender is and whether
they sound unsure. It is given the listing record and those texts, never the older thread,
so a green check from the morning update cannot sway it.

Code does the rest. It counts the tries that are right in every way. It checks the address
as a text match: number and street (or the unit) must be named together, "next door to 18
Juniper Lane" does not count, and any other address in the texts is a hold.

Each message is read three times. If any one read is unsure, the answer is a hold. If all
three say yes, two stronger models, different from each other, get one job: find a reason
to hold. Either one can stop a yes. Neither can turn a hold into one.

Each property is one JSON file in `scenarios/`: the address, the buyer's entrance and
method, the thread, and the test cases. Two are included: a house with a keypad
(`juniper`) and a condo unit with a lockbox (`harbour`).

## Run it

Needs Python 3.9+ and the Claude Code CLI (`claude`), signed in. No other packages.

```bash
python run_tests.py v1 v2 v3 --runs 5
```

```bash
python run_tests.py v1 v2 v3 --runs 10 --md RESULTS.md --html report.html
```

```bash
python run_tests.py v3 --runs 3 --fresh
```

The last one runs the 943 messages in `fresh/` and can take an hour.

Every case is run several times, because one pass proves little with a model. A case
passes only if every run is right. Wrong sends and wrong holds are counted apart.

## Results

**My own messages.** 97 messages across two properties (71 should hold, 26 should send),
each run 10 times, 970 decisions per version. All of them were used while building.
Run on 2026-12-23. The first model is `claude-haiku-5-5`. The two checkers are
`claude-opus-5-6` and `claude-sonnet-5-6`.

| Version | Cases right on all 10 runs | Wrong sends | Wrong holds | Median time |
|---|---|---|---|---|
| v1: model gives the verdict | 78 of 97 | 6 | 119 | 3.2s |
| v2: v1 plus "newest message wins" | 70 of 97 | 53 | 88 | 2.9s |
| v3: model reports facts, code decides | 94 of 97 | 0 | 13 | 9.7s |

A wrong send tells a buyer they are set when they are not. A wrong hold costs a human a look.

**Messages the gate had never seen.** This is the number that matters. Two models
wrote 17 batches from the plain rules, without seeing the code, and were told to make the
holds look as close to a yes as they could. Each batch ran three times. What it broke, I
fixed before the next one.

| Version at the time | Batches | Messages | Wrong sends, first run | Wrong holds, first run |
|---|---|---|---|---|
| Small model alone | 01 to 05 | 275 | 35 in 588 | 19 in 237 |
| Plus one stronger model that looks for doubt | 06 to 12 | 389 | 9 in 831 | 34 in 336 |
| Swapped it for a stronger one | 13 and 14 | 112 | 0 in 240 | 2 in 96 |
| Final: both of them have to agree | 15 to 17 | 167 | **0 in 357** | 12 in 144 |

Those 0 in 357 are 119 different messages, three runs each. That does not mean zero. With
119 messages the true rate could still be 2 or 3 in a hundred on messages this tricky.
The 12 wrong holds are four messages that mention a second address, held by design.

All 943 again on the final version, one run each: 922 of 943 right,
0 wrong sends, 21 wrong holds. Most of these had been used for fixes by then, so
this shows nothing broke along the way. It is not a second proof.

What v3 still gets wrong is all in one direction, holding a message that was fine:

- **A second address anywhere in the texts**, even "sorry, typo, 18 not 16" or "parked on
  Mill Road". By design. A misspelt street name is held too.
- **Results told out of order**, such as "2 for 2!!" first and the door two texts later.
  The small model sometimes loses count.

Every label was checked before its batch ran. 9 of 952 messages were dropped because a
careful person could argue either way, such as a dead keypad fixed before two clean opens.

Every message and every answer: [RESULTS.md](RESULTS.md) for mine,
[fresh/RESULTS.md](fresh/RESULTS.md) for the 17 batches. `report.html` shows the first as
a web page.

## What went wrong on the way

**v1: ask the model for a verdict.** I expected it to send on "I'm in". It did not. It
caught the yard and the garage every time. It failed the other way: it held many
messages where the front door really was verified. An assistant that never says yes
is just a slower human.

**v2: add a rule, "the newest on-site message wins."** Now a bare "I'm in" from a
condo lobby was sent eight times out of ten. The rule traded my failure for the one
Ben wrote about.

**v3: the model reports facts, code decides.** Nine rounds of bugs so far:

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
   master code is something else. The fourth round passed untouched, and I
   published "one wrong send in 630".
7. **That number was flattering, because I had written the test.** I checked it again from
   a fresh clone with eleven new messages about the address. "I'm next door to 18 Juniper
   Lane" went out five times in five. So did "18 Maple Lane" when 18 Juniper Lane was named
   too, and unit 1204 in the wrong building. The check looked for a street and a number
   anywhere in the text, so "Juniper Lane... finished at 10:18" passed. It also held real
   ones because of a lockbox code. The fix: number and street must stand together, clock
   times and codes are ignored, and the model says separately where the sender is.
8. **So I stopped writing the test.** Two models wrote the messages. The first batch
   got 12 wrong sends in 117. Counting tries in code instead of asking "how many?" fixed
   most of them. What was left were texts where the second message changes the first: "we"
   turns out to be Dana, or the report is a to-do list. A better prompt did not fix those.
   A second, stronger model that only looks for a reason to hold did.
9. **A clean first run was still not enough.** Two batches went through with 0 wrong sends in
   240. Then I ran all 776 messages again and got 9, from four messages. One of them, a plan
   written like a report, had held on its first run. Another counted beeps: "two beeps, and
   it opened. Two out of two." So a yes now needs two different models to find nothing wrong,
   not one. After that: 167 new messages, 0 wrong sends in 357.

## What this does not prove

- Every message is made up, by me or by a model, on two properties. Real ones will find more.
- The two models that check a yes are also the two that wrote the batches. They wrote the
  messages without seeing the code, but they may share blind spots with it.
- Reading free text does not get to zero wrong sends. The better design is to stop
  relying on it for the yes: the text-back is already a closed question, and the next
  step is a one-tap answer on the porch that code can read without a model. Free text
  would then only ever lead to a hold or a question.
- "Twice, with no forcing" is my rule, not Ben's. It is one line in `required()`.
- Three models, all pinned. A model change broke it once already. The tests have to be
  rerun on every model or prompt change, and `run_tests.py` exits non-zero if any run
  fails.
- The gate requires the address in the on-site texts every time, and holds if a second
  address is mentioned at all, even in "sorry, typo". That costs the person on site one
  extra text. I chose that over guessing.
- The audit flags are checked only for a few known contradictions per scenario.

## Files

| File | What it holds |
|---|---|
| `gate.py` | The three gate versions, the address check, the second look, the text-back and the clock |
| `decide.py` | Prints the decision card for one situation |
| `run_tests.py` | Runs every case several times and prints or writes the scorecard |
| `scenarios/*.json` | One property each: listing, thread, and test cases |
| `fresh/*.json` | 943 messages written by two models, in the order the gate met them |

MIT licence.
