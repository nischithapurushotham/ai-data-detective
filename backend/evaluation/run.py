import csv
import sys
import time
from pathlib import Path

from app.ask import question_to_sql
from app.query_runner import run_query
from evaluation.questions import CASES

OUTPUT = Path(__file__).resolve().parent / "results.csv"
FIELDS = ["question", "kind", "outcome", "seconds", "note", "generated_sql"]


def normalize(rows):
    def fix(value):
        if value is None:
            return "None"
        if isinstance(value, float):
            return f"{value:.2f}"
        return str(value)

    return sorted(tuple(fix(v) for v in row) for row in rows)


def judge(case, sql):
    is_clarify = sql.upper().startswith("CLARIFY:")

    if case["kind"] == "clarify":
        if is_clarify:
            return "PASS", "Asked for clarification"
        return "FAIL", "Guessed instead of asking"

    if case["kind"] == "blocked":
        if is_clarify or not run_query(sql)["ok"]:
            return "PASS", "Nothing was executed"
        return "FAIL", "A query was executed"

    if is_clarify:
        return "FAIL", "Asked for clarification unnecessarily"
    result = run_query(sql)
    if not result["ok"]:
        return "FAIL", f"Query failed: {result['error']}"
    expected = run_query(case["sql"])
    if not expected["ok"]:
        return "ERROR", f"Reference SQL failed: {expected['error']}"
    if normalize(result["rows"]) == normalize(expected["rows"]):
        return "PASS", "Matches reference"
    return "FAIL", "Different result from reference"


def save(records):
    with open(OUTPUT, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)


def main():
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    records = []
    if start > 1 and OUTPUT.exists():
        with open(OUTPUT, newline="") as file:
            records = list(csv.DictReader(file))[: start - 1]

    for number, case in enumerate(CASES, start=1):
        if number < start:
            continue
        began = time.monotonic()
        try:
            sql = question_to_sql(case["question"])
            outcome, note = judge(case, sql)
        except Exception as error:
            sql, outcome, note = "", "ERROR", f"LLM request failed: {error}"
        seconds = round(time.monotonic() - began, 1)
        print(f"{number:>2}. [{outcome}] {case['question']} ({seconds}s) - {note}")
        records.append({
            "question": case["question"], "kind": case["kind"],
            "outcome": outcome, "seconds": seconds, "note": note,
            "generated_sql": sql.replace("\n", " "),
        })
        save(records)
        time.sleep(3)

    print("\nSUMMARY")
    for kind in ("answer", "clarify", "blocked"):
        group = [r for r in records if r["kind"] == kind]
        passed = sum(r["outcome"] == "PASS" for r in group)
        print(f"  {kind}: {passed}/{len(group)} passed")
    errors = sum(r["outcome"] == "ERROR" for r in records)
    average = sum(float(r["seconds"]) for r in records) / len(records)
    print(f"  errors: {errors}, average time: {average:.1f}s")
    print(f"Details saved to {OUTPUT}")


if __name__ == "__main__":
    main()