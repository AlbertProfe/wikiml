class Player:
    def __init__(self, name, goals):
        self.name = name
        self.goals = goals

    def __str__(self):
        return f"{self.name} ({self.goals} goals)"

class Team:
    def __init__(self, name):
        self.name = name
        self.players = []

    def add_player(self, player):
        self.players.append(player)

    def summary(self):
        goals = [player.goals for player in self.players]
        print("Team:", self.name)
        print("Players:", len(self.players))
        print("Goals:", goals)

    def find_player(self, name):
        for player in self.players:
            if player.name == name:
                return player
        return None

team = Team("Campus Allstars")
team.add_player(Player("Eric", 10))
team.add_player(Player("Emily", 22))
team.add_player(Player("Andy", 1))
team.summary()

found = team.find_player("Andy")
print(found)
missing = team.find_player("Charlie")
if missing is not None:
    print(missing.goals)
else:
    print("Charlie is not in this team")
