# Power Grid Manager

Regional power grid simulation and energy management system.

Handles renewable integration (solar, wind), conventional plants (gas, hydro),
battery storage, demand forecasting, energy market auctions, and grid stability analysis.

## Setup

```
pip install -r requirements.txt
```

## Usage

Run a 24-hour simulation:

```
python main.py simulate --hours 24
```

Show grid status:

```
python main.py status
```

Generate reports:

```
python main.py report --output reports/
```

## Project Structure

- `core/` - Grid infrastructure (buses, lines, power flow)
- `generators/` - Power sources (solar, wind, gas, hydro)
- `storage/` - Battery and pumped hydro storage
- `demand/` - Load profiles and demand forecasting
- `weather/` - Weather data for renewable output
- `market/` - Energy pricing and auctions
- `monitoring/` - Alarms, outage detection, SCADA
- `analysis/` - Stability, carbon, efficiency metrics
- `scheduling/` - Dispatch optimization and maintenance
- `simulation/` - Time-step simulation engine
- `reporting/` - Charts and CSV/PDF export
- `cli/` - Terminal interface
