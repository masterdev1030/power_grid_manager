import numpy as np
import logging

log = logging.getLogger(__name__)


class PowerFlowSolver:
    """DC power flow. Good enough for dispatch studies, fast to solve."""

    def __init__(self, buses, lines, base_mva=100.0):
        self.buses = buses
        self.lines = lines
        self.base_mva = base_mva
        self._converged = False

    def build_b_matrix(self):
        n = len(self.buses)
        bus_idx = {b.id: i for i, b in enumerate(self.buses)}
        B = np.zeros((n, n))

        for line in self.lines:
            if not line.in_service:
                continue
            i = bus_idx[line.from_bus]
            j = bus_idx[line.to_bus]
            bij = 1.0 / line.x
            B[i, i] += bij
            B[j, j] += bij
            B[i, j] -= bij
            B[j, i] -= bij

        return B, bus_idx

    def solve(self):
        for bus in self.buses:
            bus.update_injections()

        B, bus_idx = self.build_b_matrix()

        slack_idx = None
        for bus in self.buses:
            if bus.bus_type == "slack":
                slack_idx = bus_idx[bus.id]
                break

        if slack_idx is None:
            log.warning("No slack bus found, using first bus")
            slack_idx = 0

        n = len(self.buses)
        p_inject = np.zeros(n)
        for bus in self.buses:
            i = bus_idx[bus.id]
            p_inject[i] = (bus.p_gen - bus.p_load) / self.base_mva

        # remove slack row/col, solve B' * theta' = P'
        keep = [i for i in range(n) if i != slack_idx]
        B_red = B[np.ix_(keep, keep)]
        P_red = p_inject[keep]

        try:
            theta_red = np.linalg.solve(B_red, P_red)
        except np.linalg.LinAlgError:
            log.error("Singular B matrix, power flow did not converge")
            self._converged = False
            return False

        theta = np.zeros(n)
        for idx, k in enumerate(keep):
            theta[k] = theta_red[idx]

        for bus in self.buses:
            i = bus_idx[bus.id]
            bus.angle_deg = np.degrees(theta[i])

        for line in self.lines:
            i_from = bus_idx[line.from_bus]
            i_to = bus_idx[line.to_bus]
            line.compute_flow(
                np.degrees(theta[i_from]),
                np.degrees(theta[i_to]),
                self.base_mva
            )

        self._converged = True
        return True

    @property
    def converged(self):
        return self._converged

    def get_total_losses(self):
        return sum(l.losses_mw for l in self.lines if l.in_service)
