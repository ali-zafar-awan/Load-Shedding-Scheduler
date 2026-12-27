# Load-Shedding Scheduler

Plans when to run home appliances during load-shedding, for a house with a UPS battery and a solar panel. It looks for the cheapest day on the grid without breaking any limit: the battery never runs out in an outage, the inverter and grid are never overloaded, and every appliance runs inside its time window.

The project compares three methods on the same simulator:

- **CSP:** backtracking with MRV, forward checking, least-cost ordering and branch-and-bound. If it finishes, its schedule is the cheapest one, or it has proven that no schedule exists.
- **Genetic Algorithm:** evolves a population of schedules.
- **Hill Climbing:** improves random schedules step by step, with restarts.

This is a semester project for the Artificial Intelligence course at ITU.

## Setup

You need Python 3.11 or newer.

```bash
git clone https://github.com/ali-zafar-awan/Load-Shedding-Scheduler.git
cd Load-Shedding-Scheduler
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Run every command from the project folder.

| Command | What it does |
| ------- | ------------ |
| `python main.py --algo csp` | Plans one day for the house in `data/`, prints the schedule and shows a plot. Use `ga` or `hc` for the other methods. |
| `python -m src.experiments` | Runs the full comparison and writes `results/runs.csv`. This takes a long time. Add `--smoke` for a quick check. |
| `python -m src.ablation` | Tests what each CSP technique adds and writes `results/ablation.csv`. Add `--smoke` for a quick check. |
| `python -m src.plots` | Draws the figures from the CSV files into `results/figures/`. |
| `python -m pytest` | Runs all tests. |

## Use your own house

Edit the files in `data/`. No code changes are needed.

| File | What to set |
| ---- | ----------- |
| `house.json` | Battery, inverter limit, grid limit, base load, solar panel |
| `timetable.json` | Outages, such as `["19:00", "20:00"]`. A block may pass midnight, such as `["23:00", "01:00"]`. |
| `tariff.json` | Peak and off-peak rates (Rs per kWh) and peak hours |
| `appliances.json` | Power, run time and time window of each appliance |

Times must be on the hour or half hour.

## Project structure

| Folder | Contents |
| ------ | -------- |
| `src/` | Simulator, the three solvers, experiments and plots |
| `data/` | The demo house |
| `tests/` | Automatic tests |
| `results/` | CSV files and figures |
| `report/` | Report sections |
| `docs/` | [Requirements](docs/SRS.md), [task order](docs/TASK_ORDER.md) and [Git guide](docs/GIT_GUIDE.md) |

## Team

| Member | Area |
| ------ | ---- |
| Zoha Sohail | Problem model and input data |
| Noor Fatima | Simulator and metrics |
| Ali Zafar Awan | CSP solver, ablation and integration |
| Aisha Atif | Genetic Algorithm, Hill Climbing and comparison |
