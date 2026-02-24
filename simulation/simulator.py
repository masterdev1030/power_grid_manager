import logging
from core.grid import Grid
from weather.weather_service import WeatherService
from market.energy_market import EnergyMarket
from monitoring.grid_monitor import GridMonitor
from analysis.carbon_tracker import CarbonTracker
from analysis.efficiency_calculator import EfficiencyCalculator
from scheduling.dispatch_optimizer import DispatchOptimizer
from storage.storage_manager import StorageManager
from demand.demand_forecaster import DemandForecaster
from .event_engine import EventEngine
from .scenario import Scenario

log = logging.getLogger(__name__)


class Simulator:
    def __init__(self, hours=24, step_minutes=60):
        self.hours = hours
        self.step_min = step_minutes
        self.dt = step_minutes / 60.0

        self.grid = Grid("RegionalGrid")
        self.weather = WeatherService()
        self.market = EnergyMarket()
        self.monitor = None
        self.carbon = CarbonTracker()
        self.efficiency = EfficiencyCalculator()
        self.dispatcher = DispatchOptimizer()
        self.storage_mgr = StorageManager()
        self.forecaster = DemandForecaster()
        self.events = EventEngine()

        self.scenario = None
        self._results = {
            "generation_history": [],
            "prices": [],
            "carbon": {},
            "summary": {},
        }

    def setup(self, scenario_name="default"):
        self.scenario = Scenario(scenario_name)
        self.scenario.load_default(self.grid)
        self.monitor = GridMonitor(self.grid)

        for s in self.scenario.storage:
            self.storage_mgr.add(s)

        self.events.add_random_line_fault(
            list(self.grid.lines.values()),
            probability=0.01,
            sim_hours=self.hours
        )

        log.info(f"Simulation setup: {self.grid.name}, {self.hours}h, "
                 f"{len(self.scenario.generators)} gens, "
                 f"{len(self.scenario.consumers)} loads")

    def run(self):
        if not self.scenario:
            self.setup()

        steps = int(self.hours / self.dt)
        log.info(f"Starting simulation: {steps} steps over {self.hours}h")

        for step in range(steps):
            hour = step * self.dt
            self._tick(hour)

        self._finalize()
        return self._results

    def _tick(self, hour):
        wx = self.weather.get_conditions(hour)

        # update renewable output
        for gen in self.scenario.generators:
            if gen.fuel_type == "solar":
                gen.update_irradiance(wx["irradiance_w_m2"])
            elif gen.fuel_type == "wind":
                gen.update_wind(wx["wind_speed_ms"])

        # update consumer demand
        for consumer in self.scenario.consumers:
            profile = self.scenario.profiles.get(consumer.id)
            if profile:
                demand = profile.get_demand(hour, consumer.peak_demand_mw)
                consumer.set_demand(demand)

        self.events.execute(hour, self.grid, self.scenario.generators)

        # dispatch
        total_demand = sum(c.current_demand for c in self.scenario.consumers)
        dispatched_mw, dispatched = self.dispatcher.dispatch(
            self.scenario.generators, total_demand
        )

        # handle surplus/deficit with storage
        surplus = dispatched_mw - total_demand
        if surplus > 0:
            self.storage_mgr.dispatch_storage(surplus, 0, self.dt)
        elif surplus < 0:
            self.storage_mgr.dispatch_storage(0, abs(surplus), self.dt)

        # power flow
        self.grid.solve_power_flow()
        self.grid.update_frequency()

        # monitoring
        self.monitor.scan()

        # market clearing
        price = self.market.get_current_price(
            self.scenario.generators,
            total_demand,
            self.grid.total_capacity
        )

        # tracking
        self.carbon.record(self.scenario.generators, self.dt)
        self.efficiency.record_step(
            dispatched_mw, total_demand,
            self.grid.get_losses()
        )
        self.forecaster.record(hour, total_demand)

        # tick everything forward
        for gen in self.scenario.generators:
            gen.tick(self.dt)
        for consumer in self.scenario.consumers:
            consumer.tick(self.dt)
        self.storage_mgr.tick_all(self.dt)
        self.market.tick(self.dt)

        # record
        by_fuel = {}
        for gen in self.scenario.generators:
            f = gen.fuel_type
            by_fuel[f] = by_fuel.get(f, 0) + gen.current_output

        self._results["generation_history"].append({
            "hour": round(hour, 2),
            "total_gen_mw": round(dispatched_mw, 2),
            "total_load_mw": round(total_demand, 2),
            "by_fuel": {k: round(v, 2) for k, v in by_fuel.items()},
            "frequency_hz": round(self.grid.frequency.current_hz, 3),
            "price_usd_mwh": price,
        })
        self._results["prices"].append(price)

    def _finalize(self):
        total_gen = sum(g.total_energy_mwh for g in self.scenario.generators)
        renewable = sum(g.total_energy_mwh for g in self.scenario.generators
                        if g.fuel_type in ("solar", "wind", "hydro"))

        self._results["carbon"] = {
            **self.carbon.summary(),
            "hourly": self.carbon.hourly_history,
        }
        self._results["summary"] = {
            "grid": self.grid.summary(),
            "efficiency": self.efficiency.summary(),
            "carbon": self.carbon.summary(),
            "total_energy_mwh": round(total_gen, 2),
            "renewable_energy_mwh": round(renewable, 2),
            "renewable_pct": round(renewable / total_gen * 100, 1) if total_gen > 0 else 0,
            "avg_price": round(self.market.pricing.avg_price, 2),
            "peak_price": round(self.market.pricing.peak_price, 2),
            "events": len(self.events.event_log),
            "alarms": len(self.monitor.alarms.all_alarms),
        }

        log.info(f"Simulation complete. Total energy: {total_gen:.0f} MWh, "
                 f"Renewable: {renewable/total_gen*100:.1f}%" if total_gen > 0 else "")
