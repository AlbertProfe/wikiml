goals_home = 2  # preset (no input() in the browser)
goals_away = 1  # preset (no input() in the browser)
print("Home goals scored:", goals_home)
print("Away goals scored:", goals_away)

if goals_home > goals_away:
    print("The home team won!")
elif goals_away > goals_home:
    print("The away team won!")
else:
    print("It's a tie!")
