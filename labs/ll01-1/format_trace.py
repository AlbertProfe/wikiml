"""Format one canned reasoning trace for Lab#LL01-1.

The shop problem is original to this lab. It is not taken from
rasbt/math_distill or from the chapter 8 notebook.
"""

from __future__ import annotations

ENTRY = {
    "problem": (
        "A shop sells pencils at 2 euros each. Maya buys 3 pencils "
        "and pays with a 10-euro note. How much change does she get?"
    ),
    "gtruth_answer": "4",
    "message_thinking": (
        "Three pencils at 2 euros each cost 6 euros. She pays with "
        "10 euros, so the change is 10 minus 6, which is 4 euros."
    ),
    "message_content": "4 euros",
}


def wrap_trace(entry: dict) -> str:
    thought = str(entry.get("message_thinking") or "").strip()
    answer = str(entry.get("message_content") or "").strip()
    if not answer:
        raise ValueError("the teacher answer is empty")
    return f"<think>{thought}</think>\n\n{answer}"


def report() -> None:
    print("problem:", ENTRY["problem"])
    print("ground truth:", ENTRY["gtruth_answer"])
    print()
    print("training text:")
    print(wrap_trace(ENTRY))


if __name__ == "__main__":
    report()
