# Group-relative advantage, the GRPO-style signal, on toy groups.
# A reward of 1 means the verifier said "correct", 0 means "wrong".
GROUPS = {
    "mixed group": [0, 1, 1, 0],
    "one lucky try": [0, 0, 0, 1],
    "all correct": [1, 1, 1, 1],
    "all wrong": [0, 0, 0, 0],
}


def advantages(rewards):
    mean = sum(rewards) / len(rewards)
    return [r - mean for r in rewards]


for name, rewards in GROUPS.items():
    adv = advantages(rewards)
    shown = ", ".join(f"{a:+.2f}" for a in adv)
    print(f"{name:14} rewards {rewards}  ->  advantages [{shown}]")
    if all(a == 0 for a in adv):
        print(f"{'':14} every advantage is 0: this prompt teaches nothing")
