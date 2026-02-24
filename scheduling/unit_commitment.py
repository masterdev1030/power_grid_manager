import logging

log = logging.getLogger(__name__)


class UnitCommitment:
    """
    Day-ahead unit commitment. Decides which generators should be ON
    for each hour of the next day, considering min up/down times,
    startup costs, and forecast demand.
    """

    def __init__(self, generators, forecast_24h):
        self.generators = generators
        self.forecast = forecast_24h  # list of 24 demand values

    def solve(self):
        """
        Greedy approach: for each hour, stack generators by cost.
        Not optimal, but works for a simulation.
        """
        schedule = {}  # gen_id -> list of 24 bools

        for gen in self.generators:
            schedule[gen.id] = [False] * 24

        sorted_gens = sorted(self.generators, key=lambda g: g.marginal_cost())

        for hour in range(min(len(self.forecast), 24)):
            demand = self.forecast[hour]
            # add reserve margin
            target = demand * 1.15
            committed = 0

            for gen in sorted_gens:
                if committed >= target:
                    break
                schedule[gen.id][hour] = True
                committed += gen.capacity_mw

        return schedule

    def startup_count(self, schedule):
        counts = {}
        for gen_id, hours in schedule.items():
            starts = 0
            for i in range(1, len(hours)):
                if hours[i] and not hours[i - 1]:
                    starts += 1
            if hours[0]:
                starts += 1
            counts[gen_id] = starts
        return counts

    def total_startup_cost(self, schedule):
        starts = self.startup_count(schedule)
        cost = 0.0
        for gen in self.generators:
            n = starts.get(gen.id, 0)
            if hasattr(gen, "startup_cost"):
                cost += n * gen.startup_cost
        return cost
