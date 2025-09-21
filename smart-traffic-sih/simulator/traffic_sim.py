# simulator/traffic_sim.py
import numpy as np

class CitySimulator:
    def __init__(self, num_intersections=2):
        """
        Simple traffic simulator.
        Each intersection has 4 lanes: north, east, south, west.
        Vehicle counts update stochastically at every step.
        """
        self.num_intersections = num_intersections
        self.intersections = {}

        directions = ["north", "east", "south", "west"]
        for i in range(num_intersections):
            inter_id = f"{i}_0"
            # Start with random initial counts
            self.intersections[inter_id] = {
                d: np.random.randint(5, 15) for d in directions
            }

    def step(self):
        """
        Advance the simulation by one step:
        - Vehicles randomly arrive or depart
        - Counts stay >= 0
        """
        for inter, lanes in self.intersections.items():
            for d in lanes.keys():
                delta = np.random.randint(-2, 6)  # arrivals - departures
                self.intersections[inter][d] = max(0, lanes[d] + delta)

    def get_lane_counts(self):
        """
        Returns the current vehicle counts per lane for all intersections.
        Example:
        {
            "0_0": {"north": 12, "east": 8, "south": 5, "west": 10},
            "1_0": {"north": 7, "east": 4, "south": 9, "west": 6}
        }
        """
        return self.intersections
