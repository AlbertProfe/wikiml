class Score:
    def __init__(self, points=0):
        self.points = points

    @property
    def points(self):
        return self.__points

    @points.setter
    def points(self, value):
        if value >= 0:
            self.__points = value
        else:
            raise ValueError("points must not be below zero")

score = Score(10)
print(score.points)
score.points = 25
print(score.points)
try:
    score.points = -3
except ValueError as err:
    print(err)
print(score.points)
