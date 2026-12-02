class TaskList:
    def __init__(self):
        self.tasks = []

    def add_task(self, name, priority):
        self.tasks.append((priority, name))

    def get_next(self):
        self.tasks.sort()
        task = self.tasks.pop()
        return task[1]

    def number_of_tasks(self):
        return len(self.tasks)

    def clear_tasks(self):
        self.tasks = []

tasks = TaskList()
tasks.add_task("studying", 50)
tasks.add_task("exercise", 60)
tasks.add_task("cleaning", 10)
print(tasks.number_of_tasks())
print(tasks.get_next())
tasks.add_task("date", 100)
print(tasks.get_next())
print(tasks.get_next())
print(tasks.number_of_tasks())
