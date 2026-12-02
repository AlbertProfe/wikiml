class Recipient:
    def __init__(self, name, email):
        self.__name = name
        if self.__check_email(email):
            self.__email = email
        else:
            raise ValueError("The email address is not valid")

    def __check_email(self, email):
        return len(email) > 5 and "." in email and "@" in email

    @property
    def email(self):
        return self.__email

    @email.setter
    def email(self, email):
        if self.__check_email(email):
            self.__email = email
        else:
            raise ValueError("The email address is not valid")

peter = Recipient("Peter Emailer", "peter@example.com")
print(peter.email)
peter.email = "peter@mooc.fi"
print(peter.email)
try:
    peter.__check_email("someone@example.com")
except AttributeError as err:
    print(err)
