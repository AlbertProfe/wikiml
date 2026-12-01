class Stamp:
    def __init__(self, label):
        self.label = label

    def __str__(self):
        return self.label

box = []
first = Stamp("alpha")
box.append(first)
box.append(first)
box.append(Stamp("alpha"))

box[0].label = "beta"
print(box[0], box[1], box[2])
print("same object?", box[0] is box[1], box[0] is box[2])
