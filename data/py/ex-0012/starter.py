class Task:
    def __init__(self, title):
        self.title = title

    def __str__(self):
        return self.title

class DeadlineTask(Task):
    def __init__(self, title, due):
        super().__init__(title)
        self.due = due

    def __str__(self):
        return f"{self.title} (due {self.due})"

print(Task("buy milk"))
print(DeadlineTask("return books", "Friday"))
