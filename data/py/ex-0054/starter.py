def grade(points: int) -> int:
    if points < 15:
        return 0
    if points < 20:
        return 1
    return 2

def statistics(all_points: list):
    average = sum(all_points) / len(all_points)
    passed = 0
    for p in all_points:
        if p >= 15:
            passed += 1
    return average, passed

def main():
    all_points = [12, 18, 25, 15, 9]
    average, passed = statistics(all_points)
    print(f"Average: {average:.1f}")
    print(f"Passed: {passed} of {len(all_points)}")
    for p in all_points:
        print(p, "->", grade(p))

main()
