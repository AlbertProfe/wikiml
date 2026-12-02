class Registration:
    def __init__(self, owner, plate):
        self.owner = owner
        self.license_plate = plate

    @property
    def license_plate(self):
        return self.__plate

    @license_plate.setter
    def license_plate(self, plate):
        if Registration.plate_valid(plate):
            self.__plate = plate
        else:
            raise ValueError("The license plate is not valid")

    @classmethod
    def plate_valid(cls, plate):
        if len(plate) < 3 or "-" not in plate:
            return False
        letters, numbers = plate.split("-", 1)
        return letters.isalpha() and numbers.isdigit()

print(Registration.plate_valid("abc-123"))
print(Registration.plate_valid("xx"))
car = Registration("Mary Motorist", "abc-123")
print(car.owner, car.license_plate)
