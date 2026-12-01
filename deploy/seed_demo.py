"""Set up the hosted demo: accounts, some history for the teacher view, and a warm LLM cache.

Runs when the container starts (deploy/start.sh), before the page. Safe to run again:
existing accounts are kept, and history is added only for a student who has none.

    DEMO_TEACHER_PASSWORD=... DEMO_STUDENT_PASSWORD=... python deploy/seed_demo.py

Accounts: the teacher "teacher"; the students "demo" (for visitors; cleared at every start),
"alex" and "sam" (with a few attempts, so the teacher's view and the progress page are not empty).

With GEMINI_API_KEY set, the analyses use the LLM, as the page does. deploy/build_space.sh --warm
runs this once on your machine, so the LLM's replies are saved in .cache/llm and shipped with the
image: the container's own run, and a visitor's first try of each of the page's examples, then
need no fresh LLM calls (the cache is used because the config's temperature is 0).
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from matheasy.llm.config import load_config  # noqa: E402
from matheasy.ui.__main__ import Tutor  # noqa: E402
from matheasy.ui.db import Database  # noqa: E402

TEACHER, VISITOR = "teacher", "demo"

# The page's own examples (PROBLEMS in matheasy/ui/index.html): what a visitor tries first.
EXAMPLES = [
    ("1/2 + 1/3", "2/5"),
    ("3/4 - 1/4", "2/0"),
    ("1/2 + 1/3 + 1/6", "3/6 + 2/6 + 1/6\n6/18"),
    ("7 × 8 + 6", "60"),
    ("2(x + 3)", "2x + 3"),
    ("2x + 3 = 11", "2x = 14\nx = 7"),
    ("2x + 3 = 11", "2x = 8\nx = 4"),
    ("(x + 3)^2 - x^2", "x^2 + 9 - x^2\n9"),
]

# Two students with a short history: right and wrong answers, so mastery bars and misconceptions show.
HISTORY = {
    "alex": [("1/2 + 1/3", "2/5"), ("2(x + 3)", "2x + 3"), ("1/2 + 1/3", "5/6"), ("7 × 8 + 6", "62"),
             ("2x + 3 = 11", "2x = 8\nx = 4")],
    "sam": [("3/4 - 1/4", "2/0"), ("2(x + 3)", "2x + 6"), ("(x + 3)^2 - x^2", "x^2 + 9 - x^2\n9"),
            ("1/2 + 1/3 + 1/6", "1")],
}


def analyse(tutor: Tutor, question: str, answer: str, student: str) -> None:
    start = time.time()
    try:
        result = tutor.analyze(question, answer, student)
        note = f": {result.get('message')}" if result["kind"] in ("error", "unread") else ""
        print(f"  {student:5} {question:18} -> {result['kind']} ({time.time() - start:.1f}s){note}", flush=True)
    except Exception as e:  # one failed item must not stop the demo from starting
        print(f"  {student:5} {question:18} -> FAILED: {type(e).__name__}: {e}", flush=True)


def main() -> None:
    teacher_pw, student_pw = os.environ.get("DEMO_TEACHER_PASSWORD"), os.environ.get("DEMO_STUDENT_PASSWORD")
    if not teacher_pw or not student_pw:
        sys.exit("seed_demo: set DEMO_TEACHER_PASSWORD and DEMO_STUDENT_PASSWORD (the Space's secrets)")
    llm = bool(os.environ.get("GEMINI_API_KEY"))
    cache = load_config().cache_dir
    cached_before = sum(1 for _ in cache.rglob("*.json")) if cache.exists() else 0

    db = Database()
    accounts = [(TEACHER, teacher_pw, "teacher"), (VISITOR, student_pw, "student"),
                *((name, student_pw, "student") for name in HISTORY)]
    for name, password, role in accounts:
        if db.role(name) is None:
            db.add_user(name, password, role)
            print(f"seed_demo: created {role} {name}", flush=True)

    tutor = Tutor(llm=llm, eedi=False, db=db)
    print(f"seed_demo: LLM {'on' if llm else 'off (no GEMINI_API_KEY)'}; the page's examples:", flush=True)
    tutor.reset(VISITOR)
    for question, answer in EXAMPLES:  # each on a fresh student, as a visitor's first try is
        analyse(tutor, question, answer, VISITOR)
        tutor.reset(VISITOR)
    for name, items in HISTORY.items():
        if db.attempts(name, limit=1):
            continue
        print(f"seed_demo: history for {name}:", flush=True)
        for question, answer in items:
            analyse(tutor, question, answer, name)

    cached_after = sum(1 for _ in cache.rglob("*.json")) if cache.exists() else 0
    print(f"seed_demo: done; fresh LLM replies saved to the cache: {cached_after - cached_before}", flush=True)


if __name__ == "__main__":
    main()
