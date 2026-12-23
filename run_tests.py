"""Run every case in every scenario against a gate version, several times each.

    python run_tests.py v1 v2 v3 --runs 5
    python run_tests.py v3 --runs 10 --html report.html
    python run_tests.py v3 --runs 3 --fresh        # the messages written by other models

A case passes only if every run is right. The two kinds of mistake are counted apart:
a WRONG SEND tells a buyer they are set when they are not; a wrong hold costs a human a look.
"""

import argparse
import html
from datetime import date
import os
import sys
import time
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from gate import DOUBTERS, MODEL, VERSIONS, audit, load

os.system("")  # turns on colours in the Windows console
GREEN, RED, DIM, BOLD, OFF = "\033[32m", "\033[31m", "\033[2m", "\033[1m", "\033[0m"
SCENARIO_NAMES = ["juniper", "harbour"]


def fresh_cases(name: str) -> list:
    """The cases for one property from every batch in fresh/."""
    return [{**case, "name": f"{path.stem}_{case['name']}"}
            for path in sorted((Path(__file__).parent / "fresh").glob("*.json"))
            for case in json.loads(path.read_text(encoding="utf-8")) if case["scn"] == name]


def one(job) -> dict:
    version, scn, case = job
    err, started = None, time.time()
    for _ in range(2):  # one retry if the model call or its JSON breaks
        try:
            result = VERSIONS[version](scn, case["texts"])
            if result.get("decision") not in ("SEND", "HOLD"):
                raise ValueError(f"no SEND or HOLD in the answer: {str(result)[:80]}")
            result["seconds"] = time.time() - started
            return result
        except Exception as e:
            err = e
    return {"decision": "ERROR", "reason": str(err)[:120], "seconds": time.time() - started}


def flags_found(scn: dict) -> list:
    """Which of the scenario's known contradictions the audit missed."""
    for _ in range(2):                           # a broken reply must not lose the whole run
        try:
            text = " ".join(f.get("issue", "") for f in audit(scn)).lower()
            return [word for word in scn["must_flag"] if word not in text]
        except Exception as e:
            err = e
    return [f"audit failed: {str(err)[:80]}"]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("versions", nargs="+", choices=list(VERSIONS))
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--html", help="also write a scorecard page to this file")
    parser.add_argument("--md", help="also write the scorecard as Markdown to this file")
    parser.add_argument("--fresh", action="store_true", help="run the cases in fresh/ instead")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    scenarios = [load(name) for name in SCENARIO_NAMES]
    if args.fresh:
        for name, scn in zip(SCENARIO_NAMES, scenarios):
            scn["cases"] = fresh_cases(name)
    jobs = [(v, scn, case) for v in args.versions for scn in scenarios
            for case in scn["cases"] for _ in range(args.runs)]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(one, jobs))
        missed = list(pool.map(flags_found, scenarios))

    rows, summaries, i, failed = [], {}, 0, 0
    for version in args.versions:
        print(f"\n{BOLD}{version}{OFF}")
        passed = total = wrong_send = wrong_hold = 0
        times = []
        for scn in scenarios:
            for case in scn["cases"]:
                got = results[i:i + args.runs]
                i += args.runs
                want = case["want"]
                ok = sum(r["decision"] == want for r in got)
                wrong_send += sum(r["decision"] == "SEND" for r in got) if want == "HOLD" else 0
                wrong_hold += sum(r["decision"] != "SEND" for r in got) if want == "SEND" else 0
                times += [r["seconds"] for r in got]
                total += 1
                passed += ok == args.runs
                colour, mark = (GREEN, "PASS") if ok == args.runs else (RED, "FAIL")
                print(f"  {colour}{mark}{OFF} {scn['name']:<8}{case['name']:<16} want {want}  "
                      f"got {' '.join(r['decision'] for r in got)}  "
                      f"{DIM}{' / '.join(case['texts'])[:50]}{OFF}")
                if ok < args.runs:
                    bad = next(r for r in got if r["decision"] != want)
                    print(f"       {DIM}-> {bad.get('reason', '')[:150]}{OFF}")
                rows.append((version, scn["name"], case, got))
        times.sort()
        print(f"  {BOLD}{passed}/{total} cases pass on all {args.runs} runs.  "
              f"Wrong sends: {wrong_send}.  Wrong holds: {wrong_hold}.  "
              f"Median {times[len(times) // 2]:.1f}s per decision.{OFF}")
        summaries[version] = (f"{passed} of {total} cases right on all {args.runs} runs. "
                              f"Wrong sends: {wrong_send}. Wrong holds: {wrong_hold}.")
        failed += total - passed

    print(f"\n{BOLD}audit{OFF}")
    for scn, gaps in zip(scenarios, missed):
        colour, mark = (RED, "FAIL") if gaps else (GREEN, "PASS")
        print(f"  {colour}{mark}{OFF} {scn['name']:<8}flags the known contradictions "
              f"{scn['must_flag']}{'  missed: ' + str(gaps) if gaps else ''}")
        failed += bool(gaps)

    if args.html:
        write_html(args.html, rows, args.runs, summaries)
        print(f"\nScorecard written to {args.html}")
    if args.md:
        write_md(args.md, rows, args.runs, summaries)
        print(f"Scorecard written to {args.md}")
    return 1 if failed else 0


def write_html(path: str, rows: list, runs: int, summaries: dict) -> None:
    out = ["<!doctype html><meta charset=utf-8><title>The 10 a.m. tour: scorecard</title>",
           "<style>body{font:15px system-ui;margin:2rem;max-width:1100px}"
           "td,th{padding:.3rem .6rem;text-align:left;border-bottom:1px solid #ddd}"
           "table{border-collapse:collapse;width:100%}.ok{color:#137333}.bad{color:#c5221f;"
           "font-weight:600}.d{color:#666}</style><h1>The 10 a.m. tour: scorecard</h1>",
           f"<p>Each case run {runs} times. A case passes only if every run is right. "
           f"Models: {MODEL}, and {' and '.join(DOUBTERS)} for v3's second look. Run on {date.today().isoformat()}.</p>"]
    version = None
    for v, scenario, case, got in rows:
        if v != version:
            out.append(("</table>" if version else "") + f"<h2>{v}</h2><p><b>{summaries[v]}</b></p>"
                       "<table><tr><th>Scenario"
                       "<th>Case<th>On-site text<th>Want<th>Got</tr>")
            version = v
        cells = " ".join(f"<span class={'ok' if r['decision'] == case['want'] else 'bad'}>"
                         f"{r['decision']}</span>" for r in got)
        out.append(f"<tr><td>{scenario}<td>{case['name']}<td class=d>"
                   f"{html.escape(' / '.join(case['texts']))}<td>{case['want']}<td>{cells}</tr>")
    out.append("</table>")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))


def write_md(path: str, rows: list, runs: int, summaries: dict) -> None:
    """The same scorecard as a Markdown file, which GitHub shows as a page."""
    out = ["# The 10 a.m. tour: scorecard", "",
           f"Each case run {runs} times. A case passes only if every run is right. "
           f"Models: `{MODEL}`, and {' and '.join(f'`{m}`' for m in DOUBTERS)} for v3's second look. Run on {date.today().isoformat()}.", "",
           "A row in **bold** is a case that was wrong in at least one run."]
    version = None
    for v, scenario, case, got in rows:
        if v != version:
            out += ["", f"## {v}", "", f"**{summaries[v]}**", "",
                    "| Property | Case | On-site text | Want | Right | Wrong answers |",
                    "|---|---|---|---|---|---|"]
            version = v
        wrong = [r["decision"] for r in got if r["decision"] != case["want"]]
        text = " / ".join(case["texts"]).replace("|", "\\|")
        right = f"{runs - len(wrong)} of {runs}"
        cells = [scenario, case["name"], text, case["want"], right,
                 ", ".join(f"{d} x{wrong.count(d)}" for d in sorted(set(wrong)))]
        if wrong:
            cells = [f"**{c}**" for c in cells]
        out.append("| " + " | ".join(cells) + " |")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    sys.exit(main())
