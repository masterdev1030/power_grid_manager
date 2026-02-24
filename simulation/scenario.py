from core.bus import Bus
from core.transmission_line import TransmissionLine
from generators import SolarFarm, WindTurbine, NaturalGasPlant, HydroelectricPlant
from storage.battery import BatteryStorage
from demand.consumer import Consumer
from demand.load_profile import LoadProfile


def build_default_scenario(grid):
    """
    5-bus test system loosely based on the IEEE 5-bus example.
    Good enough for demo purposes.
    """

    b1 = Bus("B1", "North Hub", Bus.SLACK, zone="north")
    b2 = Bus("B2", "South Hub", Bus.PV, zone="south")
    b3 = Bus("B3", "East Industrial", Bus.PQ, zone="east")
    b4 = Bus("B4", "West Residential", Bus.PQ, zone="west")
    b5 = Bus("B5", "Central", Bus.PV, zone="central")

    for b in [b1, b2, b3, b4, b5]:
        grid.add_bus(b)

    lines = [
        TransmissionLine("L1", "B1", "B2", 0.06, 0.02, 300, 80),
        TransmissionLine("L2", "B1", "B3", 0.08, 0.03, 250, 120),
        TransmissionLine("L3", "B2", "B4", 0.06, 0.02, 200, 90),
        TransmissionLine("L4", "B2", "B5", 0.04, 0.01, 350, 60),
        TransmissionLine("L5", "B3", "B5", 0.05, 0.02, 200, 100),
        TransmissionLine("L6", "B4", "B5", 0.07, 0.03, 180, 70),
        TransmissionLine("L7", "B1", "B5", 0.05, 0.02, 300, 55),
    ]
    for l in lines:
        grid.add_line(l)

    # generators
    gas1 = NaturalGasPlant("GAS1", "North CCGT", 400, plant_type="ccgt")
    gas2 = NaturalGasPlant("GAS2", "South Peaker", 150, plant_type="peaker")
    solar1 = SolarFarm("SOL1", "East Solar Farm", 200, tracking=True)
    wind1 = WindTurbine("WND1", "West Wind Park", 180, hub_height_m=100, num_turbines=60)
    hydro1 = HydroelectricPlant("HYD1", "Central Hydro Dam", 250, reservoir_gwh=800)

    b1.attach_generator(gas1)
    b2.attach_generator(gas2)
    b3.attach_generator(solar1)
    b4.attach_generator(wind1)
    b5.attach_generator(hydro1)

    generators = [gas1, gas2, solar1, wind1, hydro1]

    # start conventional + hydro
    for g in [gas1, gas2, hydro1]:
        g.start()
    solar1.start()
    wind1.start()

    # storage
    battery = BatteryStorage("BAT1", "Central Battery", 400, 100, initial_soc=0.5)

    # consumers
    res_profile = LoadProfile("residential")
    com_profile = LoadProfile("commercial")
    ind_profile = LoadProfile("industrial")

    c1 = Consumer("C1", "North City", 280, "residential")
    c2 = Consumer("C2", "South Town", 150, "residential")
    c3 = Consumer("C3", "East Factory Complex", 200, "industrial")
    c4 = Consumer("C4", "West Suburb", 120, "residential")
    c5 = Consumer("C5", "Central Business District", 180, "commercial")

    b1.attach_load(c1)
    b2.attach_load(c2)
    b3.attach_load(c3)
    b4.attach_load(c4)
    b5.attach_load(c5)

    consumers = [c1, c2, c3, c4, c5]
    profiles = {
        "C1": res_profile, "C2": res_profile,
        "C3": ind_profile, "C4": res_profile,
        "C5": com_profile,
    }

    return {
        "generators": generators,
        "consumers": consumers,
        "profiles": profiles,
        "storage": [battery],
        "batteries": [battery],
    }


class Scenario:
    def __init__(self, name="default"):
        self.name = name
        self.generators = []
        self.consumers = []
        self.profiles = {}
        self.storage = []

    def load_default(self, grid):
        result = build_default_scenario(grid)
        self.generators = result["generators"]
        self.consumers = result["consumers"]
        self.profiles = result["profiles"]
        self.storage = result["storage"]
        return self
