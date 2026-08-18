class Piece:
    id = 0
    size_x = 0
    size_y = 0
    rotated = False
    position_x = 0
    position_y = 0

    def __init__(self, id, size_x, size_y, rotated=False, position_x=0, position_y=0):
        self.id = id
        self.size_x = size_x
        self.size_y = size_y
        self.rotated = rotated
        self.position_x = position_x
        self.position_y = position_y

    def __str__(self):
        return f"Piece(id={self.id}, size_x={self.size_x}, size_y={self.size_y}, area={self.__area__()}, rotated={self.rotated}, position=({self.position_x}, {self.position_y}))"

    @property
    def width(self):
        # Swap these so that rotating assigns size_x to width instead of size_y
        return self.size_x if self.rotated else self.size_y

    @property
    def height(self):
        # Swap these so that rotating assigns size_y to height instead of size_x
        return self.size_y if self.rotated else self.size_x

    def __lt__(self, other):
        return self.__area__() > other.__area__()

    def __area__(self):
        return self.size_x * self.size_y

    def rotate(self):
        self.rotated = not self.rotated
        return self

    def move(self, position_x, position_y):
        self.position_x = position_x
        self.position_y = position_y

    @property
    def rotation_angle(self):
        return 90 if self.rotated else 0

    def contains_point(self, x, y):
        return (self.position_x <= x < self.position_x + self.width and
                self.position_y <= y < self.position_y + self.height)

    def get_corners(self):
        corners = []
        if not self.rotated:
            corners.append((self.position_x, self.position_y))
            corners.append((self.position_x + self.size_x, self.position_y))
            corners.append((self.position_x + self.size_x, self.position_y + self.size_y))
            corners.append((self.position_x, self.position_y + self.size_y))
        else:
            corners.append((self.position_x, self.position_y))
            corners.append((self.position_x + self.size_y, self.position_y))
            corners.append((self.position_x + self.size_y, self.position_y + self.size_x))
            corners.append((self.position_x, self.position_y + self.size_x))
        return corners


class BoardState:
    active_board = []
    pieces = []

    def __init__(self, pieces, active_board):
        self.pieces = pieces
        self.active_board = active_board
