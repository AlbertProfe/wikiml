# Correctness reward minus a linear token cost, with an effort budget.
# Each rollout is (correct?, tokens used). Price per token = kappa / budget.
BUDGETS = {"low": 2000, "high": 8000}
ROLLOUTS = [
    ("short, correct", True, 900),
    ("long, correct", True, 1900),
    ("short, wrong", False, 400),
    ("very long, correct", True, 2600),
]


def shaped_reward(correct, tokens, budget, kappa):
    if tokens > budget:
        return 0.0 - kappa  # stopped at the budget: no correctness reward
    price = kappa / budget
    return (1.0 if correct else 0.0) - price * tokens


def table(effort, kappa):
    budget = BUDGETS[effort]
    rewards = [shaped_reward(c, t, budget, kappa) for _, c, t in ROLLOUTS]
    mean = sum(rewards) / len(rewards)
    print(f"effort={effort} (budget {budget}), kappa={kappa}")
    for (name, _, tokens), r in zip(ROLLOUTS, rewards):
        print(f"  {name:18} {tokens:5d} tokens  reward {r:+.3f}  advantage {r - mean:+.3f}")
    print()


table("low", 0.2)
table("low", 1.5)
table("high", 1.5)
