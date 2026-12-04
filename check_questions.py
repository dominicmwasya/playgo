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
        if len(entry) != 6:
            problems.append(f"{topic}: wrong shape (need question, answer, 3 wrong, explanation) -> {entry[0]}")
            continue
        question, *options, explanation = entry
        if len({o.strip().casefold() for o in options}) != 4:
            problems.append(f"{topic}: duplicate options -> {question}")
        if question in seen:
            problems.append(f"{topic}: duplicate question -> {question}")
        seen.add(question)
        if any(not o.strip() for o in options):
            problems.append(f"{topic}: empty option -> {question}")
        # The explanation is shown on a phone screen after every question, so it
        # must exist, read as a sentence, and stay short.
        if not explanation.strip():
            problems.append(f"{topic}: missing explanation -> {question}")
        elif len(explanation) > 170:
            problems.append(f"{topic}: explanation too long ({len(explanation)}) -> {question}")
        elif explanation.strip()[-1] not in ".!?":
            problems.append(f"{topic}: explanation does not end like a sentence -> {question}")

print(f"{len(KENYAN_QUESTION_BANK)} topics, {total} questions")

# The shuffle must keep the index pointing at the right answer, keep the
# explanation attached to the right question, and put the correct answer in
# all four slots over many games.
slots = Counter()
for topic, entries in KENYAN_QUESTION_BANK.items():
    answers = {e[0]: (e[1], e[5]) for e in entries}
    for _ in range(50):
        _, picked = pick_questions(topic, 20)
        for q in picked:
            correct, explanation = answers[q["question"]]
            if q["options"][q["correct_answer"]] != correct:
                problems.append(f"shuffle broke answer -> {q['question']}")
            if q["explanation"] != explanation:
                problems.append(f"explanation detached from its question -> {q['question']}")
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
    if got != expected:
        problems.append(f"resolve_topic({text!r}) = {got!r}, expected {expected!r}")

print("\nPROBLEMS:" if problems else "\nAll checks passed.")
for p in problems:
    print(" -", p)
