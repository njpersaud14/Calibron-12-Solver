import utils
from Algorithm import Algorithm
from config import enable_visualization
from utils import is_open, place_piece, rows, cols, find_first_empty, remove_piece


def algorithm1(controller, pieces):
    for current_y in range(rows):
        for current_x in range(cols):
            for i, piece in enumerate(pieces[:]):
                if is_open(piece, current_x, current_y):
                    place_piece(controller, piece, current_x, current_y)
                    pieces.remove(piece)
                    break


def algorithm2(controller, pieces, fx=0, fy=0):
    # if enable_visualization:
    #     if len(pieces) == 1:
    #         final_piece = pieces[0]
    #
    #         # --- GUARD 1 ---
    #         empty_space = find_first_empty(fx, fy)
    #         if empty_space is None:
    #             return False
    #
    #         x, y = empty_space
    #
    #         if is_open(final_piece, x, y):
    #             place_piece(controller, final_piece, x, y)
    #             controller.draw()
    #             return True
    #
    #         final_piece.rotate()
    #         if is_open(final_piece, x, y):
    #             place_piece(controller, final_piece, x, y)
    #             controller.draw()
    #             return True
    #         else:
    #             final_piece.rotate()
    #
    #         return False

    if len(pieces) == 0:
        # Count how many total pixels are filled on the board
        total_filled_pixels = sum(row.count(1) for row in utils.board)
        expected_pixels = rows * cols  # 56 * 56 = 3136

        if total_filled_pixels == expected_pixels:
            # print("⭐ Genuinely Solved! All 3,136 pixels are tightly packed with no gaps.")
            return True
        else:
            return False

    # --- GUARD 2 ---
    empty_space = find_first_empty(fx, fy)
    if empty_space is None:
        return False

    x, y = empty_space

    # Iterate over a clean list cast so index tracking is perfectly immutable
    for i, piece in enumerate(list(pieces)):

        # Create isolated subsets for child recursion without mutating 'pieces' or shifting indices
        remaining = pieces[:i] + pieces[i + 1:]

        # --- TRY ORIGINAL ---
        if is_open(piece, x, y):
            place_piece(controller, piece, x, y)

            if algorithm2(controller, remaining, x, y):
                return True

            remove_piece(controller, piece, x, y)

        # --- TRY ROTATED ---
        if not (piece.width == piece.height):
            piece.rotate()
            if is_open(piece, x, y):
                place_piece(controller, piece, x, y)

                if algorithm2(controller, remaining, x, y):
                    return True

                remove_piece(controller, piece, x, y)

            piece.rotate()

    return False


def algorithm3(controller, pieces):
    num_pieces = len(pieces)  # Cache the length once

    if enable_visualization:
        if num_pieces == 1:
            final_piece = pieces[0]
            x, y = find_first_empty()

            if is_open(final_piece, x, y):
                place_piece(controller, final_piece, x, y)
                controller.draw()
                return True

            final_piece.rotate()
            if is_open(final_piece, x, y):
                place_piece(controller, final_piece, x, y)
                controller.draw()
                return True
            else:
                final_piece.rotate()

            return False

    if num_pieces == 0:
        return True

    x, y = find_first_empty()

    # Iterate by index range to completely eliminate the pieces[:] memory copy
    for i in range(num_pieces):
        piece = pieces[i]

        # Pull attributes into local variables for faster Python lookups
        p_w, p_h = piece.width, piece.height

        # --- TRY ORIGINAL ---
        if is_open(piece, x, y):
            place_piece(controller, piece, x, y)
            pieces.pop(i)  # Faster than .remove(piece) because it drops by index

            if algorithm2(controller, pieces):
                return True

            remove_piece(controller, piece, x, y)
            pieces.insert(i, piece)

        if p_w != p_h:
            piece.rotate()
            if is_open(piece, x, y):
                place_piece(controller, piece, x, y)
                pieces.pop(i)

                if algorithm2(controller, pieces):
                    return True

                remove_piece(controller, piece, x, y)
                pieces.insert(i, piece)

            piece.rotate()

    return False


algorithms = [
    Algorithm("linear_solve", 1, algorithm1),
    Algorithm("recursive_solve", 2, algorithm2),
    Algorithm("recursive_solve2", 3, algorithm3),
]
