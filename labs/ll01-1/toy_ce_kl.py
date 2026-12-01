"""Tiny CE versus KL toy for Lab#LL01-1.

Plain Python, no PyTorch. A teacher and a student each score three tokens.
We compare a hard target (the teacher's top token) with a soft target
(the teacher's full distribution).

Original teaching code for the ML wiki; not copied from
rasbt/reasoning-from-scratch.
"""

from __future__ import annotations

import math

VOCAB = ("yes", "no", "maybe")

# Unnormalised scores, before softmax.
TEACHER_LOGITS = (2.4, 0.6, -0.4)
STUDENT_LOGITS = (0.8, 1.1, 0.3)


def softmax(logits: tuple[float, ...]) -> list[float]:
    peak = max(logits)
    exps = [math.exp(z - peak) for z in logits]
    total = sum(exps)
    return [value / total for value in exps]


def cross_entropy(target_index: int, student_probs: list[float]) -> float:
    return -math.log(student_probs[target_index])


def kl_divergence(teacher_probs: list[float], student_probs: list[float]) -> float:
    loss = 0.0
    for p_teacher, p_student in zip(teacher_probs, student_probs):
        if p_teacher == 0:
            continue
        loss += p_teacher * math.log(p_teacher / p_student)
    return loss


def report() -> None:
    p_teacher = softmax(TEACHER_LOGITS)
    p_student = softmax(STUDENT_LOGITS)
    hard = p_teacher.index(max(p_teacher))
    print("token     teacher   student")
    for name, p_t, p_s in zip(VOCAB, p_teacher, p_student):
        mark = "  <-- hard target" if name == VOCAB[hard] else ""
        print(f"{name:8} {p_t:7.3f}  {p_s:7.3f}{mark}")
    print(f"hard CE (on '{VOCAB[hard]}'): {cross_entropy(hard, p_student):.3f}")
    print(f"soft KL (teacher || student): {kl_divergence(p_teacher, p_student):.3f}")
    print("CE only cares that the student put mass on the winning token.")
    print("KL cares about the whole shape of the teacher's distribution.")


if __name__ == "__main__":
    report()
