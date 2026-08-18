class Algorithm:
    name = ""
    id = 0
    execute = None

    def __init__(self, name: str, id: int, function):
        self.name = name
        self.id = id
        self.execute = function

    def __str__(self):
        return "[" + str(self.id) + "]: " + self.name
