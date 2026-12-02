calls = 0

def count_call():
    global calls
    calls += 1

count_call()
count_call()
print(calls)
