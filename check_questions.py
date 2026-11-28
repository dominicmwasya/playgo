"""Sanity checks for the question bank. Run: python check_questions.py"""

from collections import Counter
from kenya_questions import KENYAN_QUESTION_BANK, pick_questions, resolve_topic

problems = []
total = 0

for topic, entries in KENYAN_QUESTION_BANK.items():
    total += len(entries)
    if len(entries) != 20:
        problems.append(f"{topic}: {len(entries)} questions, expected 20")

    seen = set()
    for entry in entries:
        if len(entry) != 5:
            problems.append(f"{topic}: wrong shape -> {entry[0]}")
            continue
        question, *options = entry
        if len({o.strip().casefold() for o in options}) != 4:
            problems.append(f"{topic}: duplicate options -> {question}")
        if question in seen:
            problems.append(f"{topic}: duplicate question -> {question}")
        seen.add(question)
        if any(not o.strip() for o in options):
            problems.append(f"{topic}: empty option -> {question}")

print(f"{len(KENYAN_QUESTION_BANK)} topics, {total} questions")

# The shuffle must keep the index pointing at the right answer, and the
# correct answer should land in all four slots over many games.
slots = Counter()
for topic, entries in KENYAN_QUESTION_BANK.items():
    answers = {e[0]: e[1] for e in entries}
    for _ in range(50):
        _, picked = pick_questions(topic, 20)
        for q in picked:
            if q["options"][q["correct_answer"]] != answers[q["question"]]:
                problems.append(f"shuffle broke answer -> {q['question']}")
            slots[q["correct_answer"]] += 1
print("correct-answer slot spread (0-3):", dict(sorted(slots.items())))

cases = {
    "Football": "Football", "kenyan football": "Football", "SOCCER": "Football",
    "Kenyan history": "History", "maths": "Mathematics", "AI": "Artificial Intelligence",
    "ML": "Machine Learning", "space": "Space and Astronomy", "Kenya": "General Knowledge",
    "bongo flava music": "Music", "Cooking": None, "html basics": None, "movies": "Movies",
}
for text, expected in cases.items():
    got = resolve_topic(text)
    flag = "ok " if got == expected else "BAD"
    if got != expected:
        problems.append(f"resolve_topic({text!r}) = {got!r}, expected {expected!r}")
    print(f"  {flag} {text!r:22} -> {got}")

matched, qs = pick_questions("Cooking", 8)
print("unknown topic gives a mix of", len(qs), "questions, matched =", matched)
matched, qs = pick_questions("Football", 50)
print("asking for 50 football questions gives", len(qs))

print("\nPROBLEMS:" if problems else "\nAll checks passed.")
for p in problems:
    print(" -", p)
