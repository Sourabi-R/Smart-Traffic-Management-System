# models/optimizer.py
import random

def baseline_controller(cur_counts):
    """
    Baseline: round-robin green signals.
    Always gives green to one lane at each intersection in sequence.
    """
    signals = {}
    for inter, lanes in cur_counts.items():
        signals[inter] = {}
        # Pick one random lane green, rest red
        green_lane = random.choice(list(lanes.keys()))
        for d in lanes:
            signals[inter][d] = "green" if d == green_lane else "red"
    return signals


def adaptive_controller(cur_counts, preds):
    """
    Adaptive: give green to the lane with highest predicted congestion.
    """
    signals = {}
    for inter, lanes in cur_counts.items():
        signals[inter] = {}
        # Find lane with max predicted count
        pred_lane = max(preds[inter], key=preds[inter].get)
        for d in lanes:
            signals[inter][d] = "green" if d == pred_lane else "red"
    return signals


def coordinated_green_wave(cur_counts, preds):
    """
    Coordinated strategy: try to align green lights across intersections
    in the same direction (e.g. favor 'north' if busy).
    """
    signals = {}
    # Step 1: find global busiest direction
    dir_loads = {}
    for inter, lanes in preds.items():
        for d, val in lanes.items():
            dir_loads[d] = dir_loads.get(d, 0) + val
    busiest_dir = max(dir_loads, key=dir_loads.get)

    # Step 2: give priority to that direction across intersections
    for inter, lanes in cur_counts.items():
        signals[inter] = {}
        for d in lanes:
            signals[inter][d] = "green" if d == busiest_dir else "red"
    return signals
