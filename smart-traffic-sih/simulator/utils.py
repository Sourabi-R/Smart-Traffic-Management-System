# simulator/utils.py
import random
import numpy as np

DIRECTIONS = ["north", "east", "south", "west"]

def exponential_arrivals(rate_per_minute):
    # return number of arrivals in one time-step (30s)
    lam = rate_per_minute / 2.0  # per 30s
    return np.random.poisson(lam)

def seeded_random(seed=42):
    random.seed(seed)
