import matplotlib.patches as patches
import matplotlib.pyplot as plt

from config import visual_refresh_rate


class PlotConflictError(Exception):
    pass


class DraggableRectangle:
    def __init__(self, rect, text=None, piece=None, controller=None):
        self.rect = rect
        self.text = text
        self.piece = piece
        self.controller = controller
        self.press = None
        self.canvas = rect.figure.canvas
        self.cid_press = self.canvas.mpl_connect('button_press_event', self.on_press)
        self.cid_release = self.canvas.mpl_connect('button_release_event', self.on_release)
        self.cid_motion = self.canvas.mpl_connect('motion_notify_event', self.on_motion)

    def on_press(self, event):
        if event.inaxes != self.rect.axes:
            return
        contains, _ = self.rect.contains(event)
        if not contains:
            return

        x0, y0 = self.rect.get_xy()
        self.press = (x0, y0, event.xdata, event.ydata)

    def on_motion(self, event):
        if self.press is None or event.inaxes != self.rect.axes:
            return
        x0, y0, xpress, ypress = self.press
        dx = event.xdata - xpress
        dy = event.ydata - ypress
        new_x = x0 + dx
        new_y = y0 + dy

        if self.controller and not self.controller.is_position_valid(self.piece, new_x, new_y):
            return

        self.rect.set_xy((new_x, new_y))

        if self.text is not None:
            self.text.set_position((new_x + self.rect.get_width() / 2,
                                    new_y + self.rect.get_height() / 2))

        if self.piece is not None:
            self.piece.move(new_x, new_y)

        self.canvas.draw_idle()

    def on_release(self, event):
        self.press = None


class PlotController:
    def __init__(self, pieces, container_width=50, container_height=50):
        self.pieces = {piece.id: piece for piece in pieces}
        self.placed_ids = set()
        self.container_width = container_width
        self.container_height = container_height
        self.figure = None
        self.axes = None
        self.draggables = []
        self.color_map = plt.get_cmap('tab20')

    def get_piece(self, piece_id):
        try:
            return self.pieces[piece_id]
        except KeyError as exc:
            raise KeyError(f"Piece ID {piece_id} not found") from exc

    def piece_color(self, piece_id):
        palette_index = hash(piece_id) % self.color_map.N
        return self.color_map(palette_index)

    def piece_dimensions(self, piece):
        return piece.width, piece.height

    def is_piece_placed(self, piece):
        return piece.id in self.placed_ids

    def is_point_occupied(self, x, y):
        return self.piece_at_point(x, y) is not None

    def piece_at_point(self, x, y):
        for piece_id in self.placed_ids:
            piece = self.pieces[piece_id]
            width, height = self.piece_dimensions(piece)
            if self._point_in_rectangle(x, y, piece.position_x, piece.position_y, width, height):
                return piece
        return None

    def pieces_at_point(self, x, y):
        matches = []
        for piece_id in self.placed_ids:
            piece = self.pieces[piece_id]
            width, height = self.piece_dimensions(piece)
            if self._point_in_rectangle(x, y, piece.position_x, piece.position_y, width, height):
                matches.append(piece)
        return matches

    def can_place_piece(self, piece_id, x, y):
        piece = self.get_piece(piece_id)
        return self.is_position_valid(piece, x, y)

    def is_position_valid(self, piece, x, y):
        width, height = self.piece_dimensions(piece)
        if x < 0 or y < 0 or x + width > self.container_width or y + height > self.container_height:
            return False

        for other_id in self.placed_ids:
            if other_id == piece.id:
                continue
            other = self.pieces[other_id]
            other_width, other_height = self.piece_dimensions(other)
            if self._rectangles_overlap(x, y, width, height,
                                        other.position_x, other.position_y,
                                        other_width, other_height):
                return False
        return True

    @staticmethod
    def _rectangles_overlap(x1, y1, w1, h1, x2, y2, w2, h2):
        return not (x1 + w1 <= x2 or x2 + w2 <= x1 or y1 + h1 <= y2 or y2 + h2 <= y1)

    @staticmethod
    def _point_in_rectangle(x, y, rect_x, rect_y, width, height):
        return rect_x <= x < rect_x + width and rect_y <= y < rect_y + height

    def place_piece(self, piece_id, x, y):
        piece = self.get_piece(piece_id)
        if not self.is_position_valid(piece, x, y):
            raise PlotConflictError(f"Cannot place piece {piece_id} at ({x}, {y}) due to conflict or bounds violation")
        piece.move(x, y)
        self.placed_ids.add(piece_id)
        return piece

    def remove_piece(self, piece_id):
        if piece_id not in self.placed_ids:
            raise KeyError(f"Piece ID {piece_id} is not currently placed")
        self.placed_ids.remove(piece_id)

    def remove_all(self):
        self.placed_ids.clear()

    def draw(self):
        # 1. Turn on interactive mode so windows don't block code execution
        plt.ion()

        # 2. Reuse the figure/axes if they exist; clear them instead of creating new ones
        if self.figure is None or not plt.fignum_exists(self.figure.number):
            self.figure, self.axes = plt.subplots(figsize=(8, 8))
        else:
            self.axes.clear()

        self.draggables.clear()

        for piece_id in sorted(self.placed_ids):
            piece = self.pieces[piece_id]
            width, height = self.piece_dimensions(piece)
            rect = patches.Rectangle(
                (piece.position_x, piece.position_y),
                width,
                height,
                linewidth=1.5,
                edgecolor='black',
                facecolor=self.piece_color(piece_id),
                alpha=0.6
            )
            self.axes.add_patch(rect)

            label_x = piece.position_x + (width / 2)
            label_y = piece.position_y + (height / 2)
            text = self.axes.text(
                label_x,
                label_y,
                f"ID:{piece.id}\n{width}x{height}\n{piece.rotation_angle}°",
                ha='center', va='center', fontsize=9, weight='bold'
            )

            self.draggables.append(DraggableRectangle(rect, text=text, piece=piece, controller=self))

        self.axes.set_xlim(0, self.container_width)
        self.axes.set_ylim(self.container_height, 0)  # 👈 Swap these limits to invert the Y-axis!
        self.axes.set_aspect('equal')
        self.axes.grid(True, linestyle='--', alpha=0.5)

        plt.xlabel("X Position")
        plt.ylabel("Y Position")
        plt.title("Calibron 12 Piece Placement")

        # 3. Force Matplotlib to process GUI events and render without blocking
        plt.draw()
        plt.pause(visual_refresh_rate)


def create_controller(pieces, container_width=50, container_height=50):
    return PlotController(pieces, container_width, container_height)
