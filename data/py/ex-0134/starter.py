class Member:
    def __init__(self, name, email):
        self.name = name
        self.email = email

    def update_email_domain(self, new_domain):
        old_domain = self.email.split("@")[1]
        self.email = self.email.replace(old_domain, new_domain)

class Rider(Member):
    def __init__(self, name, email, bike):
        super().__init__(name, email)
        self.bike = bike

class Mechanic(Member):
    def __init__(self, name, email, shop):
        super().__init__(name, email)
        self.shop = shop

ada = Rider("Ada Rider", "ada@example.com", "steel tourer")
ada.update_email_domain("example.edu")
print(ada.email, ada.bike)

lee = Mechanic("Lee Spanner", "lee@example.fi", "North workshop")
lee.update_email_domain("example.ex")
print(lee.email, lee.shop)
