def add_bonus_in_place(scores):
    for i in range(len(scores)):
        scores[i] += 1          # edits the caller's list

def with_bonus(scores):
    result = []
    for s in scores:
        result.append(s + 1)    # builds a new list
    return result

marks = [5, 7, 9]
new_marks = with_bonus(marks)
print(marks, new_marks)

add_bonus_in_place(marks)
print(marks)
