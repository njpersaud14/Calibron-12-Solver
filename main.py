import csv
import gc
import time
from datetime import datetime

import config
import utils
from Piece import Piece
from Plotter import create_controller
from config import default_trials, default_algorithm, enable_visualization
from solve_algorithms import algorithms
from utils import cols, rows, times

original_pieces = [
    Piece(id=1, size_x=4, size_y=14),
    Piece(id=2, size_x=6, size_y=28),
    Piece(id=3, size_x=7, size_y=10),
    Piece(id=4, size_x=7, size_y=28),
    Piece(id=5, size_x=10, size_y=32),
    Piece(id=6, size_x=11, size_y=32),
    Piece(id=7, size_x=14, size_y=17),
    Piece(id=8, size_x=14, size_y=21),
    Piece(id=9, size_x=14, size_y=21),
    Piece(id=10, size_x=14, size_y=28),
    Piece(id=11, size_x=18, size_y=21),
    Piece(id=12, size_x=21, size_y=18),
]
pieces = list(original_pieces)

controller = create_controller(pieces, 56, 56)


def main():
    global pieces
    pieces.sort()

    print("Pieces:")
    for k, v in enumerate(pieces):
        print(k, v.id, v.__area__())

    num_trials = input(f"Enter the number of trials to run. Default is {str(default_trials)}.")

    num_trials = int(num_trials) if num_trials.isdigit() else 1

    for index, algorithm in enumerate(algorithms):
        print(algorithm)

    algorithm_num = input(f'Enter the algorithm number to run. Default is {str(default_algorithm)}. ')
    algorithm_num = int(algorithm_num) if algorithm_num.isdigit() and len(algorithms) >= 1 else default_algorithm

    final_algorithm = algorithms[int(algorithm_num) - 1].execute

    testeval = input("Will these trials be for testing (t) or evaluation (e)?")
    testeval.lower()
    if testeval == "t":
        config.enable_visualization = True
    elif testeval == "e":
        config.enable_visualization = False
    else:
        print("Invalid input. Visualization will be set to the default.")

    input("Press Enter to start the trials...")

    gc.disable()

    trial_start_time = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    csv_filename = f"trial_results_{trial_start_time}.csv"

    with open(csv_filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "algorithm", "time_ns", "time_ms", "success"])

    for t in range(num_trials):
        trial_start = time.perf_counter_ns()

        result = final_algorithm(controller, pieces)

        trial_end = time.perf_counter_ns()

        print(f"Trial {t + 1}: {result}")

        # for row in utils.board:
        #     print(*row)

        time_delta = trial_end - trial_start
        times.append(time_delta)

        with open(csv_filename, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                trial_start_time,
                algorithms[algorithm_num - 1].name,  # or .id or .label
                time_delta,
                time_delta * 1e-6,
                result
            ])

        pieces = list(original_pieces)
        pieces.sort()
        utils.board = [[0 for _ in range(cols)] for _ in range(rows)]

        print(f"Trial {t + 1} completed in {time_delta} nanoseconds ({time_delta * 1e-6:.2f} milliseconds)")

        if enable_visualization:
            controller.remove_all()

    gc.enable()

    total_time = sum(times)

    print(f"Total of {num_trials} trials completed in {total_time} nanoseconds")

    input("Press enter to quit.")


main()
