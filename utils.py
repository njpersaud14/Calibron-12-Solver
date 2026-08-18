import config
from Plotter import PlotConflictError

rows, cols = 56, 56
board = [[0 for _ in range(cols)] for _ in range(rows)]
render_counter = 0
times = []


def is_open(piece, x, y):
    x_lim = x + piece.width
    y_lim = y + piece.height

    # 1. Boundary Check
    if x_lim > cols or y_lim > rows:
        return False

    # 2. Standard Overlap Check
    for col_x in range(x, x_lim):
        for row_y in range(y, y_lim):
            if board[row_y][col_x] == 1:
                return False

    # 3. LOOK-AHEAD CHECK: Prevent trapping empty pockets on the left edge
    # If we aren't flush against the left wall (x > 0), check the column to our left
    if x > 0:
        left_col = x - 1
        for row_y in range(y, y_lim):
            # If there's an empty cell directly to our left...
            if board[row_y][left_col] == 0:
                # ...check if that empty cell is isolated on its top/left/bottom.
                # If it is trapped, placing this piece seals its fate!
                is_trapped = True

                # Check above the empty cell
                if row_y > 0 and board[row_y - 1][left_col] == 0:
                    is_trapped = False
                # Check left of the empty cell
                if left_col > 0 and board[row_y][left_col - 1] == 0:
                    is_trapped = False
                # Check below the empty cell
                if row_y < rows - 1 and board[row_y + 1][left_col] == 0:
                    is_trapped = False

                if is_trapped:
                    return False  # Prune this path! It creates an unfillable hole.

    return True


def place_piece(controller, piece, x, y):
    global render_counter
    x_lim = x + piece.width
    y_lim = y + piece.height

    if x_lim > cols or y_lim > rows:
        return False

    for col_x in range(x, x_lim):
        for row_y in range(y, y_lim):
            board[row_y][col_x] = 1

    if config.enable_visualization:
        try:
            controller.place_piece(piece.id, x, y)
            render_counter += 1
            if render_counter % config.visual_step_rate == 0:
                controller.draw()
        except PlotConflictError:
            print(f"Piece {piece.id} already occupied visually at ({x}, {y})")


def remove_piece(controller, piece, x, y):
    x_lim = min(x + piece.width, cols)
    y_lim = min(y + piece.height, rows)

    for col_x in range(x, x_lim):
        for row_y in range(y, y_lim):
            board[row_y][col_x] = 0

    if config.enable_visualization:
        try:
            controller.remove_piece(piece.id)
        except KeyError:
            pass


def find_first_empty(origin_x=0, origin_y=0):
    for h in range(origin_y, rows):
        start_col = origin_x if h == origin_y else 0
        for k in range(start_col, cols):
            if board[h][k] == 0:
                return k, h
    return None
