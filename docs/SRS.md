# Software Requirements Specification (SRS)

## Load-Shedding-Aware Solar/UPS Appliance Scheduler

| Item | Detail |
| ---- | ------ |
| University | Information Technology University (ITU), Lahore |
| Degree | BS Computer Science, Semester III |
| Course | Artificial Intelligence |
| Group | Group 16 (BSCS) |
| Document version | 1.0 (draft for team review) |
| Last updated | 17 December 2026 |
| Project length | At most 7 days (Day 1 to Day 7) |

### Group Members

| Member (from work distribution PDF) | Name | Roll No. | Area |
| ----------------------------------- | ---- | -------- | ---- |
| Member 1 | Zoha Sohail | BSCS25020 | Area 1: Problem Model & Input Data |
| Member 2 | Noor Fatima | BSCS25006 | Area 2: Shared Simulator |
| Member 3 | Ali Zafar Awan | BSCS25042 | Area 3: CSP Algorithm (also Integration Lead) |
| Member 4 | Aisha Atif | BSCS25110 | Area 4: Genetic Algorithm, Hill Climbing & Comparison |

### Related Documents

| Document | What it contains |
| -------- | ---------------- |
| [Task Order & Dependencies](TASK_ORDER.md) | Who does what, in which order, and who waits for whom |
| [Git Team Guide](../GIT_GUIDE.md) | Branches, pull requests, reviews, integration and release |
| [Project Brief (PDF)](../Load-Shedding-Aware%20Solar%20UPS%20Appliance%20Scheduler.pdf) | The project idea, constraints, algorithms and measures |
| [Implementation Guide (PDF)](../Load-Shedding-Aware%20Solar%20UPS%20Appliance%20Scheduler%20%E2%80%94%20Implementation%20Guide.pdf) | The model, reference code, experiments and report plan |
| [Equal Work Distribution (PDF)](../AI_Project_Equal_Work_Distribution.pdf) | The four member parts and their files |

> **Source of truth.** The three PDFs above are the source of truth. When this SRS says **"proposed"**, the item is not in the PDFs. The team must confirm it on Day 1 (see [Section 15: Open Decisions](#15-open-decisions)).

---

## 1. Introduction

### 1.1 Purpose

This document describes what our system must do and how we will build it. It is the shared plan for all four members. It also tells each member what to build, what to test and what to write in the report.

### 1.2 Problem Statement

Many homes in Pakistan face daily load-shedding. These homes often have a UPS battery and a small solar panel.

Running appliances in such a home is hard:

- Heavy loads like the AC and the iron cannot run on the UPS. They are above the inverter limit.
- The fridge is essential. It must keep running through every outage.
- The battery must not drain below its minimum charge.
- Grid power costs more at peak hours.
- Some appliances must run in a set order. For example, the washing machine runs after the water pump.

People usually decide appliance timings by guesswork. This can cause essential loads to cut out and bills to rise.

### 1.3 Proposed Solution

We build a **scheduler** that decides **when each appliance run should start**.

- The day is split into **48 half-hour slots**.
- The only decision is **the start slot of each appliance run** (called a *task*).
- Every schedule must satisfy the **hard constraints** (essential loads never cut out, inverter limit, battery minimum, grid limit, time windows, order).
- Among valid schedules, we want the **lowest grid cost in Rs per day**.

We solve the same problem in **three ways** and compare them fairly:

1. **CSP solver (main method):** backtracking with MRV, degree tie-break, forward checking, least-cost value ordering and branch-and-bound.
2. **Genetic Algorithm:** evolves whole schedules; constraint violations become penalties.
3. **Hill Climbing with random restarts (baseline):** moves one task at a time to a better slot.

All three use **one shared simulator**. The simulator plays a schedule through the day slot by slot (solar first, then battery or grid). It returns the cost and any violations. Because every algorithm is scored by the same simulator on the same instances, the comparison is fair.

### 1.4 Real-life Example

A house in Lahore in November has:

- A 3.6 kWh lead-acid UPS battery (2 × 12 V 150 Ah), minimum charge 50 %, and a 1,000 W inverter.
- A 1 kW solar panel.
- Load-shedding for one hour at 06:00, 10:00, 15:00, 19:00 and 23:00.
- A fridge, a water pump, an iron (only 07:00–09:00), an AC (two 2-hour runs between 12:00 and 24:00) and a washing machine (after the pump).

The scheduler will typically produce a schedule like this (from Implementation Guide §4.4):

- The **iron** is placed first because it has the fewest legal start slots.
- **AC runs** are kept out of outage hours, because 1,200 W is above the 1,000 W inverter limit.
- The **water pump** runs around midday, when solar power is free.
- **Fridge runs** are moved to just before each outage, so the battery only carries the base load.

> All values above are example values from the Implementation Guide. They are kept in config files so the team can swap in a real house's numbers.

### 1.5 Definitions

| Term | Meaning |
| ---- | ------- |
| Load-shedding | Planned power cuts from the grid at known times. |
| UPS | Battery plus inverter that powers the house during an outage. |
| Inverter limit | The most power (W) the UPS can supply at one time. |
| SOC | State of charge. How full the battery is, from 0 to 1. |
| Slot | One 30-minute part of the day. Slot 0 is 00:00–00:30. There are 48 slots. |
| Task | One run of one appliance, with a fixed length in slots. |
| Domain | All legal start slots of a task. |
| Instance | One full problem: tasks, solar, outages, prices, battery and limits. |
| Schedule (assignment) | A start slot for each task, stored as `{task_index: start_slot}`. |
| Hard constraint | A rule that must never be broken. |
| Unserved energy | Energy (Wh) the battery could not supply during an outage, so a load cut out. |
| Feasible | A schedule with zero hard-constraint violations. |

More terms are in the [Glossary](#16-glossary).

---

## 2. Project Overview

### 2.1 Vision

A household with a UPS and solar panel should be able to enter its timetable, tariff and appliances. It should get a daily schedule that keeps essential loads running and keeps the bill low. Our study also shows which AI search method works best as the house gets bigger.

### 2.2 Goals

| ID | Goal |
| -- | ---- |
| G-01 | Model one day as 48 slots and every appliance run as a task with a domain of start slots. |
| G-02 | Build one shared simulator that gives the cost and violations of any schedule. |
| G-03 | Build a CSP solver that never breaks a hard constraint and finds the cheapest schedule (or proves none exists). |
| G-04 | Build a Genetic Algorithm and Hill Climbing as comparison methods. |
| G-05 | Compare all three on the same generated houses with 4 to 20 appliances. |
| G-06 | Report grid cost, constraint violations, runtime/search effort and feasibility rate. |
| G-07 | Show what each CSP technique adds through an ablation study. |
| G-08 | Deliver working code, tests, a report, slides and a live demo. |

### 2.3 Non-Goals

These are **not** part of the core project:

- Controlling real appliances or hardware.
- Reading a live load-shedding feed. The timetable is given in advance.
- Battery ageing or changing efficiency. Efficiency is fixed.
- Making battery charge/discharge a decision. The battery follows a fixed rule (Implementation Guide §1.6). This is only an optional extension.
- A web or mobile app. A Streamlit demo is only an optional extension.
- Exact real-world bills. Tariff values are placeholders until we enter real DISCO rates.

### 2.4 Tools and Technologies

| Tool | Use |
| ---- | --- |
| Python 3.11 or newer | Main language |
| NumPy | Fast arrays (simulator speed-ups) |
| pandas | Reading and summarising result CSV files |
| matplotlib | Plots and the example-day figure |
| pytest | Unit and integration tests |
| `multiprocessing` (standard library) | Running experiments on all CPU cores |
| `dataclasses`, `json`, `csv`, `random`, `time` (standard library) | Data model, input files, output files, seeds, timing |
| Git and GitHub | Version control and pull requests |
| VS Code | Editor |
| PuLP with CBC (optional) | Independent check of CSP optimality |
| Streamlit (optional) | Demo app |

No solver library is used for the core algorithms. We write them ourselves.

### 2.5 AI Techniques and Algorithms Used

| Technique | Where it is used |
| --------- | ---------------- |
| Constraint Satisfaction Problem (CSP) formulation | Variables = task start slots, domains = legal slots, hard constraints |
| Backtracking search | CSP solver |
| MRV (minimum remaining values) with degree tie-break | CSP: picks the next task |
| Forward checking | CSP: removes bad slots from other tasks early |
| Least-cost value ordering | CSP: tries cheap slots first |
| Branch-and-bound | CSP: finds the cheapest schedule, prunes expensive branches |
| Genetic Algorithm (selection, crossover, mutation, elitism) | GA solver |
| Penalty functions for constraints | GA and Hill Climbing fitness |
| Greedy initial solutions | GA seeds |
| Local search: Hill Climbing with random restarts | Baseline solver |
| Simulated Annealing (optional) | Possible fourth method |

---

## 3. Users and Scenarios

### 3.1 Intended Users

| User | Need |
| ---- | ---- |
| Household with UPS and solar | Knows when to run each appliance |
| Project team (4 members) | Builds, tests and compares the three algorithms |
| Course instructor and examiners | Check that the AI methods are correct, understood and fairly compared |

### 3.2 User Stories

| ID | As a... | I want to... | So that... |
| -- | ------- | ------------ | ---------- |
| US-01 | household | get a start time for every appliance run | the fridge never cuts out during load-shedding |
| US-02 | household | get the cheapest valid schedule | my grid bill is as low as possible |
| US-03 | household | enter my own timetable, tariff, battery and appliances in simple files | the schedule fits my real house |
| US-04 | household | be told clearly when no valid schedule exists | I know my battery or inverter is too small for this timetable |
| US-05 | team member | run all three algorithms on the same instances with one command | the comparison is fair and repeatable |
| US-06 | team member | run all tests with one command | I know my change did not break anyone's code |
| US-07 | examiner | see an ablation table for the CSP techniques | I can see the team understands why each technique helps |
| US-08 | examiner | see one example day as a figure | I can see loads, outages, solar and battery charge together |

### 3.3 How Users Interact with the System

The system is a **command-line** program.

1. **Run one house (demo):**
   - Edit the files in `data/` (house, timetable, tariff, appliances).
   - Run `python main.py --algo csp` (or `ga`, `hc`).
   - The program prints each task's start and end time, the total cost in Rs and any violations. It can also show the example-day plot.
2. **Run the experiments:**
   - Run `python -m src.experiments`. It writes `results/runs.csv`.
   - Run `python -m src.ablation`. It writes `results/ablation.csv`.
   - Run `python -m src.plots`. It reads the CSV files and saves figures in `results/figures/`.
3. **Run the tests:**
   - Run `python -m pytest` from the project root.

> The `--algo` flag, `python -m` style commands and `results/figures/` folder are **proposed**. They are part of the Day 1 interface agreement in [Section 11.1](#111-interfaces-to-agree-on-day-1).

---

## 4. Scope and Priorities

### 4.1 Must Have

| ID | Item | Owner | Related requirements |
| -- | ---- | ----- | -------------------- |
| MH-01 | Data model (`Task`, `Battery`, `Instance`) in `model.py` | Zoha | FR-MODEL-01 to 06 |
| MH-02 | Four JSON input files and the loader in `instance.py` | Zoha | FR-INPUT-01 to 06 |
| MH-03 | Seeded instance generator (4 to 20 appliances, light and heavy outages) | Zoha | FR-GEN-01 to 05 |
| MH-04 | Shared simulator with cost and all violation types | Noor | FR-SIM-01 to 09 |
| MH-05 | Simulator unit tests, including monotonicity (GATE 1) | Noor | FR-SIM-10 |
| MH-06 | CSP solver with MRV, degree tie-break, forward checking, least-cost ordering, branch-and-bound, each as a switch | Ali | FR-CSP-01 to 10 |
| MH-07 | CSP matches brute force for n ≤ 5 (GATE 2) | Ali | FR-CSP-11 |
| MH-08 | CSP ablation (five variants, n = 4 to 12) | Ali | FR-EXP-06 |
| MH-09 | Genetic Algorithm with penalty fitness, greedy seeds and elitism | Aisha | FR-GA-01 to 12 |
| MH-10 | Hill Climbing with random restarts, using the GA's `evaluate` | Aisha | FR-HC-01 to 05 |
| MH-11 | Experiment harness that writes `results/runs.csv` (GATE 3) | Aisha | FR-EXP-01 to 05 |
| MH-12 | Metrics: feasibility rate, violations, cost, optimality gap, runtime, effort, proven-infeasible | Noor | FR-MET-01 to 07 |
| MH-13 | Five plots, including the example-day figure | Aisha (4 plots), Zoha (example day) | FR-PLOT-01 to 05 |
| MH-14 | `main.py` that runs one house and prints and plots the schedule | Zoha | FR-MAIN-01 to 03 |
| MH-15 | Report sections from every member | All | Section 11.2 |
| MH-16 | Slides, live demo and viva preparation | All | Section 11.2 |

### 4.2 Should Have

| ID | Item | Owner |
| -- | ---- | ----- |
| SH-01 | CSP speed-ups (running load array, cheap cap checks first, cached marginal costs) from Implementation Guide §4.3 | Ali |
| SH-02 | NumPy speed-up of the simulator, with a test that results do not change | Noor |
| SH-03 | GA tuning on 5 separate tuning instances (Implementation Guide §5.4) | Aisha |
| SH-04 | Integration test that runs all three solvers on one instance | Noor |
| SH-05 | Real house data (real appliance wattages, real DISCO time-of-use rates) for the demo | Zoha |
| SH-06 | 60 s time budget for n ≥ 12 (if time allows; default is 20 s for all) | Aisha |
| SH-07 | Solar factor in the experiments: 1 kW panel vs no panel (see OD-03) | Aisha, Zoha |
| SH-08 | Optional GA repair step, reported with and without repair | Aisha |

### 4.3 Could Have

From Implementation Guide §9.1. Only start these after GATE 3 passes. Pick one or two at most.

| ID | Extension | What changes | Suggested owner |
| -- | --------- | ------------ | --------------- |
| CH-01 | Simulated Annealing | Accept worse moves early in Hill Climbing; a fourth method | Aisha |
| CH-02 | MILP ground truth | Same model in PuLP with CBC to check CSP optimality | Ali |
| CH-03 | Streamlit demo app | Enter timetable and appliances, see schedule and SOC chart | Zoha |
| CH-04 | Uncertain timetable | Re-solve when an unplanned outage starts, or keep a reserve SOC | Noor |
| CH-05 | Battery dispatch as a decision | Charge/idle/discharge variable per slot | Noor |
| CH-06 | Net metering | Credit exported solar at the buy-back rate | Noor |
| CH-07 | AC comfort model | Simple room-temperature model instead of fixed AC blocks | Zoha |

---

## 5. System Design

### 5.1 Overall Architecture

The solvers only **propose start times**. The **simulator alone** decides what a schedule costs and whether anything cuts out.

```mermaid
flowchart LR
    subgraph INPUTS["Inputs: data/*.json"]
        H["house.json"]
        T["timetable.json"]
        F["tariff.json"]
        A["appliances.json"]
    end
    L["instance.py<br/>load_instance()"]
    G["instance.py<br/>generate(n, seed, pressure)"]
    I["Instance<br/>48 slots of 30 min<br/>tasks with domains"]
    subgraph SOLVERS["Three solvers"]
        C["csp.py<br/>MRV, FC, LCV, branch-and-bound"]
        GA["ga.py<br/>penalty fitness"]
        HC["hill_climb.py<br/>random restarts"]
    end
    S["simulator.py<br/>simulate(inst, assign)"]
    E["experiments.py<br/>ablation.py"]
    R["results/*.csv"]
    P["metrics.py<br/>plots.py"]
    M["main.py<br/>one house: print and plot"]

    INPUTS --> L --> I
    G --> I
    I --> C & GA & HC
    C <-->|"schedule / cost, violations"| S
    GA <-->|"schedule / cost, violations"| S
    HC <-->|"schedule / cost, violations"| S
    C & GA & HC --> E --> R --> P
    I --> M
```

### 5.2 System Workflow

1. **Load or generate** an instance. For the demo, `load_instance("data")` reads the JSON files. For experiments, `generate(n, seed, pressure)` makes a random house with a fixed seed.
2. **Turn appliances into tasks.** Each task gets a domain of legal start slots.
3. **Run a solver** (CSP, GA or Hill Climbing) with a time budget.
4. During search, the solver calls **`simulate(inst, assign)`** many times to score schedules.
5. The solver **returns a result** (schedule, cost, feasibility, runtime, effort).
6. **`main.py`** prints the schedule for one house. **`experiments.py`** saves one CSV row per run.
7. **`metrics.py`** summarises the CSV files. **`plots.py`** makes the figures.
8. The team writes the **report** and prepares **slides and the demo** from these results.

### 5.3 Input Specifications

#### 5.3.1 Time model

| Item | Value |
| ---- | ----- |
| Slots per day | `SLOTS = 48` |
| Slot length | `DT_H = 0.5` hours |
| Slot 0 | 00:00 to 00:30 |
| Clock time to slot | `slot = hours × 2 + (1 if minutes == 30 else 0)`, so `"06:00"` → 12 and `"24:00"` → 48 |

#### 5.3.2 Input files (`data/`)

| File | Contains | Example (from Implementation Guide §2.2) |
| ---- | -------- | --------------------------------------- |
| `timetable.json` | Outages as `[start, end)` clock times | `{"outages": [["06:00","07:00"], ["10:00","11:00"], ["15:00","16:00"], ["19:00","20:00"], ["23:00","24:00"]]}` |
| `tariff.json` | Off-peak and peak rates (Rs/kWh) and peak hours | `{"offpeak_rs_per_kwh": 45, "peak_rs_per_kwh": 55, "peak_hours": ["17:00","21:00"]}` (placeholder rates) |
| `appliances.json` | List of appliance templates | See below |
| `house.json` | Battery, grid limit, base load, panel size | See below (exact keys are **proposed**) |

`appliances.json` (example values from the Implementation Guide):

```json
[
  {"name": "fridge", "power_w": 150, "duration_min": 60, "essential": true, "duty_window_min": 120},
  {"name": "pump", "power_w": 750, "duration_min": 60, "window": ["05:00", "20:00"]},
  {"name": "iron", "power_w": 1000, "duration_min": 30, "window": ["07:00", "09:00"]},
  {"name": "ac", "power_w": 1200, "duration_min": 120, "runs": 2, "window": ["12:00", "24:00"]},
  {"name": "washer", "power_w": 500, "duration_min": 60, "window": ["07:00", "18:00"], "after": "pump"}
]
```

`house.json`: **proposed** keys. Values marked *agree* are not given in the PDFs. Zoha fixes them on Day 1 (OD-11).

| Key | Meaning | Example value |
| --- | ------- | ------------- |
| `battery.capacity_wh` | Battery capacity (Wh) | 3600 (2 × 12 V 150 Ah lead-acid) |
| `battery.soc0` | SOC at midnight (0 to 1) | *agree* |
| `battery.soc_min` | Minimum SOC | 0.5 |
| `battery.max_charge_w` | Maximum charging power (W) | *agree* |
| `battery.inverter_w` | Inverter limit (W) | 1000 |
| `battery.eff` | Round-trip efficiency | 0.85 |
| `grid_cap_w` | Sanctioned load (grid limit, W) | 5000 |
| `base_w` | Always-on load (lights, fans, router), W | *agree* (one number or 48 values) |
| `panel_kw` | Solar panel size (kW) | 1.0 |
| `sunrise_h`, `sunset_h`, `weather` | Solar curve settings | 6.7, 17.2, 0.8 (Lahore, November) |

#### 5.3.3 How appliances become tasks (Implementation Guide §1.2)

| Appliance | Tasks created | Why |
| --------- | ------------- | --- |
| Fridge (essential) | 12 tasks, one per 2-hour window; each is a 1-hour compressor run that must start inside its window | Models the duty cycle; lets the scheduler pre-cool before an outage |
| Water pump | 1 task, 1 hour, window 05:00–20:00 | Shiftable, one run per day |
| Iron | 1 task, 30 min, window 07:00–09:00 | Narrow window, high power |
| AC | k tasks of 2 hours (e.g. k = 2), window 12:00–24:00; runs must not overlap | Comfort load, too heavy for the inverter |
| Washing machine | 1 task, 1 hour, must start after the pump finishes | Adds a precedence constraint |

Task names follow the guide: `"ac#1"`, `"ac#2"`, `"fridge@14"`.

### 5.4 Output Specifications

| Output | Format | Produced by |
| ------ | ------ | ----------- |
| Schedule | `dict[int, int]`: `{task_index: start_slot}` | All solvers |
| Simulation result | `SimResult(cost, unserved_wh, over_inverter_w, over_grid_w, violated_slots, soc, load)` with `.feasible` | `simulator.py` |
| Solver result | `dict` with the keys in [Section 11.1](#111-interfaces-to-agree-on-day-1) | `csp.py`, `ga.py`, `hill_climb.py` |
| Printed schedule | Table: task, appliance, start time, end time, power; then total cost (Rs) and violations | `main.py` |
| Run log | `results/runs.csv`, one row per run | `experiments.py` |
| Ablation log | `results/ablation.csv` (**proposed** name) | `ablation.py` |
| Summary tables | `results/summary.csv` (**proposed** name) | `metrics.py` |
| Figures | PNG files in `results/figures/` (**proposed** folder) | `plots.py`, `main.py` |

`results/runs.csv` columns (Implementation Guide §7.2):

`n, instance, pressure, algo, seed, cost_rs, violations, feasible, runtime_s, nodes, evals, status`

### 5.5 Main Components / Modules

| Module | Owner | Responsibility |
| ------ | ----- | -------------- |
| `src/model.py` | Zoha | Constants and data classes: `SLOTS`, `DT_H`, `Task`, `Battery`, `Instance` |
| `src/instance.py` | Zoha | Load JSON, convert clock times to slots, solar curve, appliances → tasks, random generator |
| `data/*.json` | Zoha | Input files for the demo house |
| `src/simulator.py` | Noor | Load profile, slot-by-slot energy flow, cost, violations, precedence check |
| `src/metrics.py` (**proposed**) | Noor | Summary metrics from the CSV files |
| `src/csp.py` | Ali | Backtracking CSP with four switchable techniques |
| `src/ablation.py` (**proposed**) | Ali | Runs the five CSP variants and saves `results/ablation.csv` |
| `src/ga.py` | Aisha | Penalty, `evaluate`, greedy seeds, Genetic Algorithm |
| `src/hill_climb.py` | Aisha | Hill Climbing with random restarts |
| `src/experiments.py` | Aisha | Experiment grid, parallel runs, `results/runs.csv` |
| `src/plots.py` | Aisha | Runtime, feasibility, optimality-gap and ablation plots |
| `main.py` | Zoha | Run one house, print the schedule, draw the example-day figure |
| `tests/` | Each owner | Tests for their own module (see [Section 13](#13-testing-plan)) |

### 5.6 Algorithms and Their Responsibilities

| Algorithm | Role in the project | Guarantee | Expected weakness |
| --------- | ------------------- | --------- | ----------------- |
| CSP (main) | Finds the cheapest valid schedule, or proves none exists | Never returns a schedule with a hard violation; optimal when `status == "complete"` and branch-and-bound is on | Slows down sharply as appliances increase |
| Genetic Algorithm | Practical method for large houses | None; violations are only penalised | May end infeasible or above the optimum |
| Hill Climbing (baseline) | Simple, fast lower bar for comparison | None | Gets stuck in local optima |
| Simulator (not a search algorithm) | Scores every schedule for every solver | Same rules for everyone | Simplified battery model |

### 5.7 Data Flow

One experiment run:

```mermaid
sequenceDiagram
    participant X as experiments.py
    participant G as instance.generate
    participant A as Solver (CSP / GA / HC)
    participant S as simulator.simulate
    participant F as results/runs.csv
    X->>G: generate(n, seed = 1000*n + k, pressure)
    G-->>X: Instance
    X->>A: solve(inst, time budget, seed)
    loop many times during search
        A->>S: simulate(inst, assign)
        S-->>A: SimResult (cost, violations)
    end
    A-->>X: result dict
    X->>F: write one row
```

---

## 6. Functional Requirements

### 6.1 Input (`FR-INPUT`), owner: Zoha

| ID | Requirement |
| -- | ----------- |
| FR-INPUT-01 | The system shall read outages from `data/timetable.json` as `[start, end)` clock times and convert them to `outage[t]` (True/False for each of the 48 slots). |
| FR-INPUT-02 | The system shall read off-peak rate, peak rate and peak hours from `data/tariff.json` and build `price[t]` in Rs/kWh for each slot. |
| FR-INPUT-03 | The system shall read the battery (capacity, initial SOC, minimum SOC, maximum charge power, inverter limit, efficiency), grid limit, base load and panel size from `data/house.json`. |
| FR-INPUT-04 | The system shall read appliance templates from `data/appliances.json` with the fields `name`, `power_w`, `duration_min`, and optional `essential`, `duty_window_min`, `window`, `runs`, `after`. |
| FR-INPUT-05 | The system shall build `solar[t]` with `solar_profile(panel_kw, sunrise_h, sunset_h, weather)`: a sine curve between sunrise and sunset, scaled by panel size and weather. |
| FR-INPUT-06 | The system shall stop with a clear error message when an input is invalid. Examples: a time not on a 30-minute boundary, a window shorter than the run, an unknown name in `after`. (**proposed**) |

### 6.2 Problem Model (`FR-MODEL`), owner: Zoha

| ID | Requirement |
| -- | ----------- |
| FR-MODEL-01 | The system shall model one day as 48 slots of 30 minutes (`SLOTS = 48`, `DT_H = 0.5`). |
| FR-MODEL-02 | Each appliance run shall become a `Task` with `name`, `appliance`, `power_w`, `duration` (slots), `earliest`, `latest_end` (exclusive) and `essential`. |
| FR-MODEL-03 | The domain of a task shall be `earliest … latest_end − duration`, so time windows are enforced by the domain in all three algorithms. |
| FR-MODEL-04 | The fridge shall become 12 essential tasks, one per 2-hour window, each a 1-hour run. |
| FR-MODEL-05 | An appliance with `runs: k` (the AC) shall become k tasks that do not overlap. They are ordered (`ac#1` before `ac#2`) with a precedence pair. This also breaks symmetry. |
| FR-MODEL-06 | An appliance with `after` (the washer) shall create a precedence pair `(i, j)`: task j starts only after task i ends. |

### 6.3 Instance Generator (`FR-GEN`), owner: Zoha

| ID | Requirement |
| -- | ----------- |
| FR-GEN-01 | `generate(n_appliances, seed, pressure)` shall always include the fridge (essential). |
| FR-GEN-02 | It shall draw the other appliances from the template pool: pump, iron, AC, washer, microwave, water dispenser, e-bike charger, laptop, TV. |
| FR-GEN-03 | It shall give each drawn appliance a random window of 2 to 10 hours placed around its usual time of use. |
| FR-GEN-04 | It shall build the outage timetable from `pressure`: `"light"` = 3 × 1-hour outages, `"heavy"` = 4 × 2-hour outages (Implementation Guide §7.1; see OD-04). |
| FR-GEN-05 | The same `seed` shall always give exactly the same instance, so every algorithm sees the same problem. |

### 6.4 Simulator (`FR-SIM`), owner: Noor

| ID | Requirement |
| -- | ----------- |
| FR-SIM-01 | `load_profile(inst, assign)` shall return the load in W for each slot: base load plus the power of every task running in that slot. |
| FR-SIM-02 | In every slot, solar shall serve the load first. |
| FR-SIM-03 | In a **grid-on** slot, the grid shall cover the rest of the load. Surplus solar charges the battery first, then the grid tops up the battery at up to `max_charge_w`. |
| FR-SIM-04 | In an **outage** slot, the battery shall cover the rest of the load down to minimum SOC. Any shortfall shall be recorded as `unserved_wh`. Surplus solar charges the battery. |
| FR-SIM-05 | The simulator shall use one-way efficiency `eta = eff ** 0.5` for both charging and discharging. |
| FR-SIM-06 | Cost shall be the sum over slots of `price[t] × G_t × DT_H / 1000`, where `G_t` is grid power in W, including power used to recharge the UPS. |
| FR-SIM-07 | The simulator shall record `over_inverter_w` (outage load above the inverter limit), `over_grid_w` (grid-on load above the grid limit), `violated_slots`, and `soc` and `load` for every slot. `feasible` is True only when `violated_slots == 0`. |
| FR-SIM-08 | `order_violations(inst, assign)` shall count broken precedence pairs. `total_violations(inst, assign, r)` shall return `r.violated_slots + order_violations(...)`. |
| FR-SIM-09 | The simulator shall accept **partial** schedules, so the CSP can check them during search. |
| FR-SIM-10 | Tests shall show that feasibility and cost are **monotone**: adding a task never lowers cost and never removes violations. |

### 6.5 CSP Solver (`FR-CSP`), owner: Ali

| ID | Requirement |
| -- | ----------- |
| FR-CSP-01 | The solver shall assign one task's start slot at a time (backtracking) and undo the choice on failure. |
| FR-CSP-02 | `consistent(inst, assign)` shall use the shared simulator. A partial schedule is consistent when it is feasible and has no broken precedence. |
| FR-CSP-03 | With `mrv=True`, the solver shall pick the unassigned task with the fewest legal start slots. |
| FR-CSP-04 | Ties in MRV shall be broken by the most constraints: precedence links first, then highest power. |
| FR-CSP-05 | With `fc=True`, after each assignment the solver shall remove start slots that would now break a hard constraint from every unassigned task. It backtracks at once if any domain becomes empty. |
| FR-CSP-06 | With `lcv=True`, the solver shall try start slots in order of marginal grid cost (solar and off-peak slots first). |
| FR-CSP-07 | With `bnb=True`, the solver shall keep searching after the first solution and prune any branch whose partial cost is already ≥ the best complete cost. With `bnb=False`, it stops at the first solution. |
| FR-CSP-08 | The solver shall stop at `time_limit` seconds and return the best schedule found so far with `status = "timeout"`. |
| FR-CSP-09 | The solver shall return `assign`, `cost`, `status`, `runtime`, `first_solution_s`, `nodes` and `evals`. |
| FR-CSP-10 | When the search completes with no schedule (`status == "complete"` and `assign is None`), the instance shall be reported as **proven infeasible**. |
| FR-CSP-11 | For n ≤ 5, the CSP cost shall equal the brute-force optimum (GATE 2). |

### 6.6 Genetic Algorithm (`FR-GA`), owner: Aisha

| ID | Requirement |
| -- | ----------- |
| FR-GA-01 | A chromosome shall be an integer list. Gene i is the start slot of task i, taken from its domain. |
| FR-GA-02 | Fitness (to minimise) shall be `cost + LAMBDA × penalty`, computed with the shared simulator. |
| FR-GA-03 | Penalty shall be `unserved_wh / 100 + over_inverter_w / 100 + over_grid_w / 100 + 1 per broken precedence`. |
| FR-GA-04 | `LAMBDA` shall start at 1,000 and be fixed after tuning. |
| FR-GA-05 | The first population shall have 60 random schedules plus 2 greedy seeds. |
| FR-GA-06 | Selection shall be tournament selection with size 3. |
| FR-GA-07 | Crossover shall be uniform with rate 0.9. |
| FR-GA-08 | Mutation shall change each gene with probability 1/n: 70 % shift by ±1 or ±2 slots (kept inside the domain), 30 % a random slot from the domain. |
| FR-GA-09 | The best 2 schedules shall be copied unchanged to the next generation (elitism). |
| FR-GA-10 | The GA shall stop after 300 generations, or 50 generations without improvement, or at the time limit. It returns `assign`, `cost`, `violations`, `feasible`, `runtime` and `evals`. |
| FR-GA-11 | `greedy_seeds` shall build (a) a schedule that places tasks by power, highest first, each at its cheapest slot that keeps the partial schedule feasible, and (b) the same but ignoring feasibility. |
| FR-GA-12 | The same `seed` shall give the same result. |

### 6.7 Hill Climbing (`FR-HC`), owner: Aisha

| ID | Requirement |
| -- | ----------- |
| FR-HC-01 | Hill Climbing shall start from a random schedule. |
| FR-HC-02 | Neighbours of a gene shall be its start ±1, ±2 slots and 3 random values from its domain. |
| FR-HC-03 | It shall accept the first improving move, scanning tasks in random order, and stop a climb when no single move helps. |
| FR-HC-04 | It shall restart from a new random schedule until the evaluation or time budget runs out, and keep the best. |
| FR-HC-05 | It shall use exactly the GA's `evaluate`, and return `assign`, `cost`, `violations`, `feasible`, `runtime`, `evals` and `restarts`. |

### 6.8 Experiments (`FR-EXP`), owners: Aisha (sweep), Ali (ablation)

| ID | Requirement |
| -- | ----------- |
| FR-EXP-01 | The sweep shall use n ∈ {4, 6, 8, 10, 12, 15, 20} appliances (fridge always included). |
| FR-EXP-02 | It shall use 10 instances per n with seeds `1000 × n + k` (k = 0 … 9), for both `"light"` and `"heavy"` outage pressure. |
| FR-EXP-03 | The CSP shall run once per instance (it is deterministic). GA and Hill Climbing shall run with 10 seeds each. |
| FR-EXP-04 | Every algorithm shall get the same time budget per run on the same machine (default 20 s; see OD-01). |
| FR-EXP-05 | The harness shall write one row per run to `results/runs.csv` with the agreed columns, and shall use `multiprocessing.Pool` to use all CPU cores. |
| FR-EXP-06 | The ablation shall run the CSP five ways on n = 4 to 12: (1) plain backtracking, (2) + MRV, (3) + forward checking, (4) + MRV + forward checking, (5) + MRV + forward checking + least-cost ordering + branch-and-bound. It shall record nodes and runtime. |
| FR-EXP-07 | GA tuning shall use 5 separate instances that are **not** in the sweep. It shall try population {30, 60, 120}, mutation {0.5/n, 1/n, 2/n} and λ {100, 1000, 10000}. The best values are then fixed. |

### 6.9 Metrics (`FR-MET`), owner: Noor

Definitions from Implementation Guide §7.3.

| ID | Requirement |
| -- | ----------- |
| FR-MET-01 | **Feasibility rate:** % of runs with zero hard violations. |
| FR-MET-02 | **Violations:** mean violated slots plus broken precedences per run; also mean unserved Wh. |
| FR-MET-03 | **Cost:** Rs/day, for feasible runs only. |
| FR-MET-04 | **Optimality gap:** (cost − best known cost) / best known cost. Best known = CSP optimum if it completed, else the lowest cost any algorithm found. |
| FR-MET-05 | **Runtime:** wall-clock seconds; for the CSP also time to first feasible solution. |
| FR-MET-06 | **Effort:** CSP nodes expanded; GA/HC fitness evaluations. |
| FR-MET-07 | **Proven infeasible:** count of instances where the CSP completed with no solution. GA and HC results are reported as mean and spread over seeds, never the single best run. |

### 6.10 Plots (`FR-PLOT`), owners: Aisha (01 to 04), Zoha (05)

| ID | Requirement |
| -- | ----------- |
| FR-PLOT-01 | Runtime vs n, one line per algorithm, log-scale y axis, with the time budget drawn as a reference line. |
| FR-PLOT-02 | Feasibility rate vs n, one line per algorithm, light and heavy outage panels side by side. |
| FR-PLOT-03 | Optimality gap vs n for GA and Hill Climbing (median with interquartile range across seeds). |
| FR-PLOT-04 | CSP nodes expanded vs n for the five ablation variants, log scale. |
| FR-PLOT-05 | One example day: stacked appliance loads over 24 h, outage bands shaded, solar curve, and battery SOC on a second axis. |

### 6.11 Main Program (`FR-MAIN`), owner: Zoha

| ID | Requirement |
| -- | ----------- |
| FR-MAIN-01 | `main.py` shall load the house from `data/` and run the chosen algorithm. |
| FR-MAIN-02 | It shall print each task with its start and end clock time, then total cost (Rs), feasibility and violations. |
| FR-MAIN-03 | It shall draw the example-day figure (FR-PLOT-05) for the schedule. |

---

## 7. AI Algorithms and Implementation

Full reference code for each part is in the [Implementation Guide (PDF)](../Load-Shedding-Aware%20Solar%20UPS%20Appliance%20Scheduler%20%E2%80%94%20Implementation%20Guide.pdf) (Steps 1 to 7). This section explains the ideas.

### 7.1 Problem Formulation

| Part | Definition |
| ---- | ---------- |
| Variables | `x_i` = start slot of task i |
| Domains | `D_i = {earliest_i, …, latest_end_i − duration_i}` |
| Hard constraint 1: Inverter limit | In every outage slot, total load ≤ inverter limit |
| Hard constraint 2: Battery energy | In outages, battery (plus solar) must cover the load without going below minimum SOC; any shortfall is unserved energy |
| Hard constraint 3: Grid limit | In grid-on slots, total load ≤ sanctioned load |
| Hard constraint 4: Precedence | e.g. washer start ≥ pump start + pump duration |
| Hard constraint 5: No self-overlap | AC runs do not overlap; ordered `x_1 < x_2` |
| Objective | Minimise the day's grid cost |

```math
\text{Cost} = \sum_{t=0}^{47} \text{price}_t \cdot \frac{G_t \cdot \Delta t}{1000}
```

`G_t` is the power drawn from the grid in slot t (W), including power used to recharge the UPS.

**Battery policy (fixed rule, not a decision):**

- Solar serves the load first; surplus solar charges the battery.
- Grid on: the grid covers the rest, and the battery tops up from the grid at up to its max charge rate.
- Grid off: the battery covers the rest, down to minimum SOC.

**Two properties the CSP relies on (prove and test them):**

1. **Feasibility is monotone.** Adding a task only adds load. If a partial schedule already has unserved energy or an inverter overload, every completion has it too. So pruning is safe.
2. **Cost is monotone.** Extra load raises grid draw, or drains the battery so it needs more grid charging later. So the cost of a partial schedule is a valid lower bound for branch-and-bound.

### 7.2 Shared Simulator

- **Why:** It is the single judge. Every cost and violation number in the project comes from it.
- **Input:** an `Instance` and a (possibly partial) schedule `{task_index: start_slot}`.
- **Output:** `SimResult(cost, unserved_wh, over_inverter_w, over_grid_w, violated_slots, soc, load)`.

```mermaid
flowchart TD
    A["Slot t: load = base + running tasks"] --> B["net = load - solar"]
    B --> C{"Outage in slot t?"}
    C -- yes --> D{"load > inverter limit?"}
    D -- yes --> D1["add excess to over_inverter_w<br/>mark slot bad"]
    D -- no --> E{"net > 0?"}
    D1 --> E
    E -- yes --> F{"battery above min SOC<br/>can cover net?"}
    F -- yes --> F1["discharge battery"]
    F -- no --> F2["battery down to min SOC<br/>shortfall added to unserved_wh<br/>mark slot bad"]
    E -- no --> G["surplus solar charges battery"]
    C -- no --> H{"load > grid limit?"}
    H -- yes --> H1["add excess to over_grid_w<br/>mark slot bad"]
    H -- no --> I["solar charges battery first<br/>grid tops up to max charge rate"]
    H1 --> I
    I --> J["grid_w = max(net, 0) + grid charge<br/>cost += grid_w x 0.5 h / 1000 x price"]
```

Pseudocode:

```text
simulate(inst, assign):
    load = load_profile(inst, assign)
    eta  = eff ** 0.5                      # one-way efficiency
    e    = soc0 * capacity;  e_min = soc_min * capacity
    for t in 0..47:
        net = load[t] - solar[t]
        if outage[t]:
            if load[t] > inverter_w: over_inverter += excess; bad slot
            if net > 0: take net from battery; if not enough -> unserved_wh, bad slot
            else:       store surplus solar in battery
        else:
            if load[t] > grid_cap_w: over_grid += excess; bad slot
            charge battery from surplus solar, then from grid (up to max_charge_w)
            grid_w = max(net, 0) + grid_charge
            cost  += grid_w * DT_H / 1000 * price[t]
        record soc[t]
    return SimResult(...)
```

### 7.3 CSP Solver (Backtracking)

- **Why:** It is the main method. It never breaks a hard constraint. It finds the cheapest schedule or proves none exists.
- **Input:** `Instance`, `time_limit`, switches `mrv`, `fc`, `lcv`, `bnb`.
- **Output:** `{"assign", "cost", "status", "runtime", "first_solution_s", "nodes", "evals"}`.

| Technique | What it does here | Switch |
| --------- | ----------------- | ------ |
| MRV | Pick the unassigned task with the fewest legal start slots (iron and fridge windows usually go first) | `mrv=True` |
| Degree tie-break | Among ties, pick the task in most constraints (precedence links, then highest power) | part of MRV |
| Forward checking | After each assignment, delete start slots from unassigned tasks that would now break a hard constraint; backtrack at once if any domain empties | `fc=True` |
| Least-cost value ordering | Try start slots in order of marginal grid cost (solar hours and off-peak first) | `lcv=True` |
| Branch-and-bound | Keep searching after the first solution; prune branches whose partial cost ≥ best complete cost | `bnb=True` |

> **Note:** In this project, `lcv` means **least-cost** value ordering. It is not the textbook "least-constraining value". Be ready to explain the difference in the viva.

Pseudocode:

```text
backtrack(assign, domains):
    if time is up: raise Timeout
    nodes += 1
    if all tasks assigned:
        if cost(assign) < best: best = assign
        return not bnb                     # stop at first solution if no B&B
    i = pick_var(assign, domains)          # MRV + degree, or first free task
    for v in order_vals(i):                # least-cost first, or domain order
        assign[i] = v
        ok, r = consistent(inst, assign)
        if ok and (not bnb or r.cost < best.cost):
            new_domains = forward_check(assign, domains) if fc else domains
            if new_domains is not None and backtrack(assign, new_domains):
                return True
        remove assign[i]
    return False
```

How to read the result:

| Result | Meaning |
| ------ | ------- |
| `status == "complete"` and `assign` set | The schedule is optimal (with `bnb=True`) |
| `status == "complete"` and `assign is None` | Proven infeasible: no timing works for this timetable and battery |
| `status == "timeout"` | Best schedule so far, with no optimality guarantee |

**Speed-ups (Should Have, Implementation Guide §4.3), in order, re-running tests after each:**

1. Keep a running `load` array instead of rebuilding it.
2. In forward checking, test the cheap per-slot inverter and grid caps first.
3. Use NumPy arrays and simulate from the first changed slot.
4. Cache marginal costs per (task, start) while the partial load in that range is unchanged.

### 7.4 Genetic Algorithm

- **Why:** It scales well to many appliances, where the CSP times out.
- **Input:** `Instance`, GA parameters, `time_limit`, `seed`.
- **Output:** `{"assign", "cost", "violations", "feasible", "runtime", "evals"}`.

| Component | Choice | Reason |
| --------- | ------ | ------ |
| Chromosome | Integer list; gene i = start slot of task i from its domain | Time windows can never be violated |
| Fitness (minimise) | cost + λ × penalty | Same simulator as the CSP |
| Penalty | unserved Wh/100 + over-inverter W/100 + over-grid W/100 + 1 per broken precedence | Graded, so the GA can climb toward feasibility |
| λ | 1,000 (tune once, then fix) | Any violation must cost more than any realistic bill |
| Initial population | 60 random + 2 greedy seeds | Diversity plus a good start |
| Selection | Tournament, size 3 | Simple, controllable pressure |
| Crossover | Uniform, rate 0.9 | Genes are independent slots |
| Mutation | Per gene, rate 1/n: 70 % shift ±1–2 slots, 30 % random slot | Local fine-tuning plus jumps |
| Elitism | Copy best 2 unchanged | Never lose the best schedule |
| Stopping | 300 generations, or 50 with no improvement, or time budget | Comparable to the CSP time limit |
| Repair (optional) | Move a task that overloads the inverter in an outage to the nearest legal slot | Raises feasibility; report with and without |

Pseudocode:

```text
run_ga(inst):
    pop = 60 random schedules; replace first 2 with greedy seeds
    score every schedule with evaluate()  ->  cost + LAMBDA * penalty
    repeat up to 300 generations:
        next = best 2 schedules (elitism)
        while next is not full:
            p1, p2 = tournament(k=3), tournament(k=3)
            c1, c2 = uniform_crossover(p1, p2, rate=0.9)
            next += mutate(c1), mutate(c2)
        score next; keep best ever
        stop if 50 generations without improvement or time is up
    return best schedule and its simulator result
```

**Greedy seeds:** (a) sort tasks by power, highest first, and put each at the cheapest slot that keeps the partial schedule feasible; (b) the same but ignoring feasibility. Seed (a) often starts the GA already feasible. State this openly in the report.

### 7.5 Hill Climbing with Random Restarts

- **Why:** It is a simple, fast baseline. It shows what local optima look like against the CSP.
- **Input:** `Instance`, `max_evals`, `time_limit`, `seed`.
- **Output:** `{"assign", "cost", "violations", "feasible", "runtime", "evals", "restarts"}`.

```text
run_hill_climb(inst):
    while budget left:
        g = random schedule; f = evaluate(g)
        repeat:
            for task i in random order:
                for c in neighbours(i):        # ±1, ±2, 3 random domain values
                    if evaluate(g with gene i = c) < f: accept it; restart scan
        until no single move improves
        restarts += 1; keep best
    return best
```

**Why it gets stuck here:** moving the pump out of an outage may first require moving the iron that blocks the inverter. Each single move alone looks worse. This is the local-optimum behaviour we want to show against the CSP.

### 7.6 Experimental Method

| Factor | Values |
| ------ | ------ |
| Appliances n | 4, 6, 8, 10, 12, 15, 20 (fridge always included) |
| Instances per n | 10, seeds `1000·n + k` |
| Runs per instance | CSP: 1 (deterministic). GA and Hill Climbing: 10 seeds each |
| Time budget | Same for every algorithm. Guide value is 60 s; our default is 20 s because of the 7-day limit (OD-01) |
| Outage pressure | Light (3 × 1 h) and heavy (4 × 2 h) |
| Solar | 1 kW panel vs no panel (see OD-03) |

**Run-time budget:** 140 instances × 21 runs = 2,940 runs. At 20 s each, the worst case is about 16 hours on one core, or about 4 hours on 4 cores with `multiprocessing.Pool`. Start the full sweep on Day 4 evening.

**Fairness rules (Implementation Guide §7.6):**

- Same simulator, same instances, same time budget, same machine. Close other programs.
- Report mean and spread over seeds for GA and Hill Climbing, never the single best run.
- Fix GA parameters before the main runs.
- State that `simulate` dominates runtime for all three, so evaluations are a fair, hardware-independent measure of effort.

**Hypotheses (write them before running; confirm or reject with our own numbers):**

| Question | Likely pattern |
| -------- | -------------- |
| Violations | CSP: zero whenever it returns a schedule. GA and HC: mostly zero at small n, rising at large n under heavy outages |
| Cost | CSP optimal when it completes; GA within a few percent; HC worse and more variable |
| Runtime | CSP grows roughly exponentially with n and starts hitting the time limit; GA and HC grow roughly linearly per evaluation |
| Ablation | MRV + forward checking cut nodes by orders of magnitude versus plain backtracking |
| Infeasible instances | Heavy outages + small battery + fridge can be truly infeasible; only the CSP can say so |

The headline result is the **crossover point** where the GA becomes the better practical choice (CSP times out, GA still near-optimal and feasible).

---

## 8. Non-Functional Requirements

| ID | Category | Requirement |
| -- | -------- | ----------- |
| NFR-PERF-01 | Performance | Every solver run shall stop within its time budget (plus at most one in-progress evaluation). |
| NFR-PERF-02 | Performance | The full sweep shall finish within one night on one laptop, using `multiprocessing.Pool` (derived from the 7-day limit). |
| NFR-PERF-03 | Performance | Speed-ups (SH-01, SH-02) shall not change any result. A regression test compares old and new outputs. |
| NFR-REL-01 | Reliability | The same seed shall give the same instance and the same GA/HC result. |
| NFR-REL-02 | Reliability | The CSP shall never return a schedule with a hard violation. |
| NFR-REL-03 | Reliability | The harness shall write each finished run to the CSV straight away, so a crash does not lose finished rows. (**proposed**) |
| NFR-USE-01 | Usability | A user shall change the house by editing JSON files only, without changing code. |
| NFR-USE-02 | Usability | `main.py` output shall show clock times (HH:MM), not slot numbers. |
| NFR-USE-03 | Usability | Every command to run code, tests and experiments shall be a single line, listed in this SRS (Section 3.3). |
| NFR-MAIN-01 | Maintainability | Code shall follow PEP 8, with type hints and a short docstring on every public function. |
| NFR-MAIN-02 | Maintainability | Each module shall have one owner. Shared interfaces change only through the process in the [Git Team Guide](../GIT_GUIDE.md). |
| NFR-MAIN-03 | Maintainability | All tests shall run with `python -m pytest` from the project root. |
| NFR-ACC-01 | Accuracy | Simulator results shall match hand-calculated test values to within 1e-6. |
| NFR-ACC-02 | Accuracy | CSP optimal cost shall equal the brute-force optimum for n ≤ 5. |
| NFR-ACC-03 | Accuracy | Cost shall be reported for feasible runs only. |
| NFR-ERR-01 | Error handling | Invalid input shall raise `ValueError` with a message naming the file and field. (**proposed**) |
| NFR-ERR-02 | Error handling | A CSP timeout shall return the best schedule so far with `status = "timeout"`, not crash. |
| NFR-ERR-03 | Error handling | If one run fails in the harness, it shall be recorded with `status = "error"` and the sweep shall continue. (**proposed**) |
| NFR-FAIR-01 | Fairness | All algorithms shall use the same simulator, instances, time budget and machine. |

---

## 9. Technical Design

### 9.1 Programming Language and Libraries

- Python 3.11 or newer. **All four members use the same minor version** (OD-10).
- `requirements.txt` (created in A1): `numpy`, `pandas`, `matplotlib`, `pytest`.
- Optional, only if a Could Have is chosen: `pulp`, `streamlit`.

### 9.2 Development Environment

```bash
git clone https://github.com/ali-zafar-awan/Load-Shedding-Scheduler.git
cd Load-Shedding-Scheduler
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest                   # all tests
```

- Editor: VS Code with the Python extension.
- Run everything from the **project root**.
- `src/` is a package (`src/__init__.py`). Import like `from src.model import Task`.

### 9.3 Project Folder Structure

Based on Implementation Guide §2.1. Items marked ★ are **proposed** additions (OD-05) so that no two people edit the same file.

```text
Load-Shedding-Scheduler/
├── data/
│   ├── house.json            # battery, grid limit, base load, panel size     (Zoha)
│   ├── timetable.json        # outage blocks                                   (Zoha)
│   ├── tariff.json           # peak / off-peak rates                           (Zoha)
│   └── appliances.json       # appliance templates                             (Zoha)
├── src/
│   ├── __init__.py           # ★ empty, makes src a package                    (Ali)
│   ├── model.py              # Task, Battery, Instance                         (Zoha)
│   ├── instance.py           # load JSON, appliances -> tasks, generator       (Zoha)
│   ├── simulator.py          # shared evaluator                                (Noor)
│   ├── metrics.py            # ★ summary metrics from CSVs                     (Noor)
│   ├── csp.py                # CSP solver                                      (Ali)
│   ├── ablation.py           # ★ five CSP variants                             (Ali)
│   ├── ga.py                 # Genetic Algorithm                               (Aisha)
│   ├── hill_climb.py         # Hill Climbing                                   (Aisha)
│   ├── experiments.py        # experiment harness                              (Aisha)
│   └── plots.py              # result plots                                    (Aisha)
├── tests/
│   ├── test_instance.py      # ★                                               (Zoha)
│   ├── test_simulator.py     #                                                 (Noor)
│   ├── test_metrics.py       # ★                                               (Noor)
│   ├── test_integration.py   # ★                                               (Noor)
│   ├── test_csp.py           # ★ replaces the CSP part of test_solvers.py      (Ali)
│   └── test_ga_hc.py         # ★ replaces the GA/HC part of test_solvers.py    (Aisha)
├── results/
│   ├── runs.csv              # full sweep                                      (Aisha)
│   ├── ablation.csv          # ★ CSP ablation                                  (Ali)
│   ├── summary.csv           # ★ metric tables                                 (Noor)
│   └── figures/              # ★ PNG plots                                     (Aisha, Zoha)
├── docs/
│   ├── SRS.md                # this document
│   └── TASK_ORDER.md         # task order and dependencies
├── main.py                   # run one house, print + plot                     (Zoha)
├── requirements.txt          #                                                 (Ali)
├── .gitignore                #                                                 (Ali)
├── GIT_GUIDE.md              # Git workflow
└── *.pdf                     # the three source PDFs (brief, guide, distribution)
```

### 9.4 Source Code Modules

| Module | Public functions / classes (agreed names) |
| ------ | ----------------------------------------- |
| `model.py` | `SLOTS`, `DT_H`, `Task`, `Task.domain()`, `Battery`, `Instance` |
| `instance.py` | `clock_to_slot()`, `solar_profile()`, `load_instance()`, `generate()` |
| `simulator.py` | `SimResult`, `load_profile()`, `simulate()`, `order_violations()`, `total_violations()` |
| `csp.py` | `Timeout`, `consistent()`, `solve_csp()` |
| `ga.py` | `LAMBDA`, `penalty()`, `evaluate()`, `greedy_seeds()`, `run_ga()` |
| `hill_climb.py` | `run_hill_climb()` |
| `experiments.py` | `CSV_COLUMNS`, `TIME_BUDGET_S`, `ALGOS`, `main()` |
| `ablation.py` | `VARIANTS`, `main()` |
| `metrics.py` | `load_runs()`, `feasibility_rate()`, `optimality_gap()`, `summarise()` |
| `plots.py` | `plot_runtime()`, `plot_feasibility()`, `plot_gap()`, `plot_ablation()`, `main()` |
| `main.py` | `plot_example_day()`, `main()` |

Full signatures are in [Section 11.1](#111-interfaces-to-agree-on-day-1).

### 9.5 Naming Conventions

| Thing | Rule | Example |
| ----- | ---- | ------- |
| Files, functions, variables | `snake_case` | `run_hill_climb`, `grid_cap_w` |
| Classes | `PascalCase` | `SimResult` |
| Constants | `UPPER_CASE` | `SLOTS`, `LAMBDA` |
| Units in names | Suffix `_w`, `_wh`, `_rs`, `_s`, `_h`, `_kw` | `power_w`, `unserved_wh`, `runtime_s` |
| Task names | `appliance#run` or `appliance@slot` | `ac#1`, `fridge@14` |
| Slot numbers | Integers 0 to 47; `latest_end` is exclusive (can be 48) | `earliest=14` |
| Tests | `test_<what>_<expected>` | `test_ac_in_outage_is_infeasible` |
| Branches | `feature/<name>-<module>` | `feature/noor-simulator` |
| Commits | `<TASK-ID>: <what you did>` | `A3: add MRV with degree tie-break` |

### 9.6 Git Workflow

Summary (details in the [Git Team Guide](../GIT_GUIDE.md)):

- `main`: stable, final, working version. Only Ali merges `dev` into `main`, after all four agree.
- `dev`: shared integration branch. Changes arrive only through reviewed Pull Requests.
- `feature/<name>-<module>`: one branch per member per module.
- Every PR targets `dev`, needs one teammate's approval, and must pass `python -m pytest`.

---

## 10. Learning Map

### 10.1 Concepts

| # | Concept | Simple explanation | Needed most by | Resources |
| - | ------- | ------------------ | -------------- | --------- |
| 1 | Energy basics: W, Wh, SOC, efficiency | Power (W) × time (h) = energy (Wh). SOC is how full the battery is. Efficiency loses some energy on charge and discharge. | Noor, Zoha | [Implementation Guide §1, §3](../Load-Shedding-Aware%20Solar%20UPS%20Appliance%20Scheduler%20%E2%80%94%20Implementation%20Guide.pdf) |
| 2 | CSP formulation | A problem written as variables, domains and constraints. Here: start slots, legal slots, hard rules. | All | AIMA 4th ed. Ch. 6; [AIMA site](https://aima.cs.berkeley.edu/); [Berkeley CS188](https://inst.eecs.berkeley.edu/~cs188/) CSP lectures |
| 3 | Backtracking search | Assign one variable at a time; undo when a rule breaks. | Ali | AIMA Ch. 6.3 |
| 4 | MRV and degree heuristic | Choose the variable with the fewest legal values first; break ties by most constraints. Bad branches fail early. | Ali | AIMA Ch. 6.3.1 |
| 5 | Forward checking | After an assignment, remove values from other variables that can no longer work. | Ali | AIMA Ch. 6.3.2 |
| 6 | Value ordering | Try the most promising values first. Here we use least cost, not least-constraining. | Ali | AIMA Ch. 6.3.1 |
| 7 | Branch-and-bound | Keep the best solution so far; cut any branch that cannot beat it. Needs a valid lower bound (monotone cost). | Ali, Noor | [Branch and bound (Wikipedia)](https://en.wikipedia.org/wiki/Branch_and_bound) |
| 8 | Monotonicity | Adding load never helps cost or feasibility. This makes pruning safe. | Noor, Ali | Implementation Guide §3.4 |
| 9 | Local search and Hill Climbing | Start from a solution and keep making small improving moves. | Aisha | AIMA 4th ed. Ch. 4.1 |
| 10 | Local optima and random restarts | A point where no single move helps, but a better solution exists elsewhere. Restarts try new starting points. | Aisha | AIMA Ch. 4.1.1 |
| 11 | Genetic Algorithms | A population of solutions improved by selection, crossover and mutation. | Aisha | AIMA Ch. 4.1.4; [Genetic algorithm (Wikipedia)](https://en.wikipedia.org/wiki/Genetic_algorithm) |
| 12 | Penalty functions | Turn broken rules into extra cost so a search can move toward valid solutions. | Aisha | [Penalty method (Wikipedia)](https://en.wikipedia.org/wiki/Penalty_method) |
| 13 | Tournament selection and elitism | Pick the best of k random parents; always keep the top schedules. | Aisha | [Tournament selection (Wikipedia)](https://en.wikipedia.org/wiki/Tournament_selection) |
| 14 | Simulated Annealing (optional) | Hill Climbing that sometimes accepts worse moves, less often over time. | Aisha | AIMA Ch. 4.1.2 |
| 15 | Fair experiments | Same instances, seeds, budget and machine; report mean and spread. | Aisha, Noor | Implementation Guide §7.6 |
| 16 | Median and interquartile range | The middle value and the spread of the middle 50 % of results. | Noor, Aisha | [Interquartile range (Wikipedia)](https://en.wikipedia.org/wiki/Interquartile_range) |
| 17 | Python dataclasses | Short way to write classes that hold data. | Zoha | [dataclasses docs](https://docs.python.org/3/library/dataclasses.html) |
| 18 | JSON in Python | Read and write config files. | Zoha | [json docs](https://docs.python.org/3/library/json.html) |
| 19 | pytest | Write and run automatic tests. | All | [pytest docs](https://docs.pytest.org/) |
| 20 | NumPy, pandas, matplotlib | Arrays, tables, plots. | Noor, Aisha, Zoha | [NumPy beginners](https://numpy.org/doc/stable/user/absolute_beginners.html), [pandas tutorials](https://pandas.pydata.org/docs/getting_started/intro_tutorials/), [matplotlib quick start](https://matplotlib.org/stable/users/explain/quick_start.html) |
| 21 | multiprocessing | Run many experiments at once on all CPU cores. | Aisha | [multiprocessing docs](https://docs.python.org/3/library/multiprocessing.html) |
| 22 | Git and Pull Requests | Branch, commit, push, review, merge. | All | [Git Team Guide](../GIT_GUIDE.md), [Pro Git book](https://git-scm.com/book/en/v2), [GitHub PR docs](https://docs.github.com/en/pull-requests) |

AIMA = Russell & Norvig, *Artificial Intelligence: A Modern Approach*, 4th edition. Also use the course lecture slides on CSPs and local search.

### 10.2 Viva Questions Everyone Should Answer

From Implementation Guide §8.2. Every member must be able to answer all of these, not only their own area.

| Question | Short answer |
| -------- | ------------ |
| Why is pruning a partial schedule safe? | Monotone feasibility and cost: adding load never helps the battery or the bill. |
| Why does MRV help here? | Narrow-window tasks (iron, fridge runs) fail first, so bad branches die near the root. |
| What exactly does forward checking remove? | Start slots that would overload the inverter, exceed the grid limit, drain the battery below minimum SOC, or break a precedence. |
| Why a penalty instead of hard constraints in the GA? | Crossover and mutation break constraints; graded penalties guide the search toward feasibility. |
| Is the battery model realistic? | It follows the common hybrid-inverter rule. Limits: no ageing, fixed efficiency, perfect timetable knowledge. |
| What if the timetable is wrong? | Re-run when an outage starts (rolling horizon), or keep a reserve SOC. |
| Is the CSP really optimal? | Only when `status == "complete"`. We verify against brute force for n ≤ 5. |

---

## 11. Team Roles and Work Distribution

The work follows the **AI Project – Equal Work Distribution** PDF. There are **four areas**, one owner each. Every member implements, tests and documents their own area. No member does only documentation or presentation.

| Area | Owner | Main files (from the PDF) | Report section (from the PDF) |
| ---- | ----- | ------------------------- | ----------------------------- |
| Area 1: Problem Model & Input Data | **Zoha Sohail** (Member 1) | `model.py`, `instance.py`, `data/*.json` (+ `main.py`) | Project overview, problem statement, input/data explanation |
| Area 2: Shared Simulator | **Noor Fatima** (Member 2) | `simulator.py`, `tests/test_simulator.py` (+ `metrics.py`, integration test) | Simulator logic and evaluation metrics |
| Area 3: CSP Algorithm | **Ali Zafar Awan** (Member 3) | `csp.py`, CSP tests and ablation results | CSP methodology, testing and ablation |
| Area 4: GA, Hill Climbing & Comparison | **Aisha Atif** (Member 4) | `ga.py`, `hill_climb.py`, `experiments.py`, `plots.py`, `results/*.csv` and figures | GA, Hill Climbing and algorithm comparison |

Items in brackets are **small additions** so every member has coding and testing work in every phase. They match each area's purpose.

**Cross-cutting roles:**

| Role | Person | Duty |
| ---- | ------ | ---- |
| Integration Lead | Ali | Sets up the repo, runs the halfway check, merges `dev` into `main` for the release |
| Interface keepers | Zoha (`model.py`) and Noor (`simulator.py`) | Must approve any change to shared data classes or simulator outputs |
| Review pairs | Zoha ↔ Noor, Ali ↔ Aisha | Each reviews the other's Pull Requests |
| Report assembly | Zoha | Puts all sections together in the Implementation Guide §8.3 structure |
| Final submission | Ali | Uploads the final submission |

### 11.1 Interfaces to Agree on Day 1

All four members agree on everything in this section in a short meeting on **Day 1 morning**, before writing code. After the [Halfway Mark](#114-halfway-mark), changes need all four to agree.

#### 11.1.1 Constants and data classes (`src/model.py`, owner: Zoha)

```python
from dataclasses import dataclass

SLOTS = 48
DT_H = 0.5  # hours per slot

@dataclass(frozen=True)
class Task:
    name: str            # e.g. "ac#1", "fridge@14"
    appliance: str
    power_w: float
    duration: int        # slots
    earliest: int        # first allowed start slot
    latest_end: int      # must finish by this slot (exclusive)
    essential: bool = False

    def domain(self):
        return range(self.earliest, self.latest_end - self.duration + 1)

@dataclass
class Battery:
    capacity_wh: float
    soc0: float          # 0..1 at midnight
    soc_min: float       # e.g. 0.5 for lead-acid
    max_charge_w: float
    inverter_w: float
    eff: float = 0.85    # round trip

@dataclass
class Instance:
    tasks: list[Task]
    base_w: list[float]
    solar_w: list[float]
    outage: list[bool]
    price: list[float]            # Rs/kWh per slot
    grid_cap_w: float
    battery: Battery
    precedence: list[tuple[int, int]]  # (i, j): task j starts after task i ends
```

#### 11.1.2 Shared data structures

| Structure | Format | Rule |
| --------- | ------ | ---- |
| Schedule (assignment) | `dict[int, int]` = `{task_index: start_slot}` | Index into `inst.tasks`. May be partial. |
| Chromosome (GA/HC) | `list[int]`, gene i = start slot of task i | Converted with `dict(enumerate(genes))` |
| Precedence | `list[tuple[int, int]]` | Includes AC#1 before AC#2 and washer after pump |
| Lists per slot | Length 48 | `base_w`, `solar_w`, `outage`, `price`, `soc`, `load` |

#### 11.1.3 Function signatures

| Module | Signature | Returns |
| ------ | --------- | ------- |
| `instance.py` | `clock_to_slot(hhmm: str) -> int` | `"06:00"` → 12, `"24:00"` → 48 |
| `instance.py` | `solar_profile(panel_kw, sunrise_h=6.7, sunset_h=17.2, weather=0.8) -> list[float]` | 48 values in W |
| `instance.py` | `load_instance(data_dir="data") -> Instance` | The demo house |
| `instance.py` | `generate(n_appliances, seed, pressure="light", panel_kw=1.0) -> Instance` | Random house; `pressure` is `"light"` or `"heavy"`; `panel_kw` is **proposed** (for OD-03) |
| `simulator.py` | `load_profile(inst, assign) -> list[float]` | Load per slot (W) |
| `simulator.py` | `simulate(inst, assign) -> SimResult` | See below |
| `simulator.py` | `order_violations(inst, assign) -> int` | Broken precedences |
| `simulator.py` | `total_violations(inst, assign, r) -> int` | `r.violated_slots + order_violations(...)` |
| `csp.py` | `consistent(inst, assign) -> tuple[bool, SimResult]` | Feasible and no broken precedence |
| `csp.py` | `solve_csp(inst, time_limit=60.0, mrv=True, fc=True, lcv=True, bnb=True) -> dict` | See result keys |
| `ga.py` | `penalty(inst, assign, r) -> float` | Graded penalty |
| `ga.py` | `evaluate(inst, genes) -> tuple[float, SimResult]` | `(cost + LAMBDA * penalty, r)` |
| `ga.py` | `greedy_seeds(inst, doms) -> list[list[int]]` | Two seed chromosomes |
| `ga.py` | `run_ga(inst, pop_size=60, gens=300, pc=0.9, elite=2, k=3, patience=50, time_limit=None, seed=0) -> dict` | See result keys |
| `hill_climb.py` | `run_hill_climb(inst, max_evals=20000, time_limit=None, seed=0) -> dict` | See result keys |

`SimResult` (owner: Noor):

```python
@dataclass
class SimResult:
    cost: float            # Rs
    unserved_wh: float     # energy the battery could not supply in outages
    over_inverter_w: float # sum of watts above inverter limit in outage slots
    over_grid_w: float     # sum of watts above sanctioned load
    violated_slots: int    # slots with any hard violation
    soc: list[float]
    load: list[float]

    @property
    def feasible(self):
        return self.violated_slots == 0
```

#### 11.1.4 Solver result keys

| Key | CSP | GA | HC |
| --- | --- | -- | -- |
| `assign` | ✔ (None if no schedule) | ✔ | ✔ |
| `cost` | ✔ (`inf` if no schedule) | ✔ | ✔ |
| `runtime` | ✔ | ✔ | ✔ |
| `evals` | ✔ | ✔ | ✔ |
| `status` | ✔ `"complete"` / `"timeout"` | – | – |
| `first_solution_s` | ✔ | – | – |
| `nodes` | ✔ | – | – |
| `violations` | – (always 0 when `assign` is set) | ✔ | ✔ |
| `feasible` | – (`assign is not None`) | ✔ | ✔ |
| `restarts` | – | – | ✔ |

#### 11.1.5 Output files and columns

| File | Columns | Owner |
| ---- | ------- | ----- |
| `results/runs.csv` | `n, instance, pressure, algo, seed, cost_rs, violations, feasible, runtime_s, nodes, evals, status` | Aisha |
| `results/ablation.csv` (**proposed**) | `n, instance, pressure, variant, status, cost_rs, nodes, evals, runtime_s, first_solution_s` | Ali |
| `results/summary.csv` (**proposed**) | `algo, n, pressure, feasibility_rate, mean_violations, mean_unserved_wh, mean_cost_rs, median_gap, gap_q1, gap_q3, mean_runtime_s, mean_effort, proven_infeasible` | Noor |
| `results/figures/*.png` (**proposed**) | `runtime_vs_n.png`, `feasibility_vs_n.png`, `gap_vs_n.png`, `ablation_nodes.png`, `example_day.png` | Aisha, Zoha |

`algo` values: `"csp"`, `"ga"`, `"hc"`. Ablation `variant` values: `"plain"`, `"mrv"`, `"fc"`, `"mrv_fc"`, `"all"`.

#### 11.1.6 Shared settings

| Setting | Value | Where |
| ------- | ----- | ----- |
| Time budget per run | `TIME_BUDGET_S = 20` (OD-01) | `experiments.py` |
| Experiment seeds | `1000 * n + k`, k = 0 … 9 | `experiments.py` |
| GA/HC run seeds | 0 … 9 | `experiments.py` |
| GA tuning seeds | 5 seeds outside the experiment set, e.g. 90001 … 90005 (**proposed**) | GA tuning notes |
| λ | `LAMBDA = 1000.0` until tuning fixes it | `ga.py` |
| Imports | `from src.<module> import <name>` | everywhere |
| Run commands | `python main.py`, `python -m src.experiments`, `python -m src.ablation`, `python -m src.plots`, `python -m pytest` | Section 3.3 |

#### 11.1.7 Integration points and module dependencies

```mermaid
flowchart LR
    MODEL["model.py<br/>(Zoha)"] --> INST["instance.py<br/>(Zoha)"]
    MODEL --> SIM["simulator.py<br/>(Noor)"]
    SIM --> CSP["csp.py<br/>(Ali)"]
    SIM --> GA["ga.py<br/>(Aisha)"]
    GA --> HC["hill_climb.py<br/>(Aisha)"]
    INST --> EXP["experiments.py<br/>(Aisha)"]
    CSP --> EXP
    GA --> EXP
    HC --> EXP
    INST --> ABL["ablation.py<br/>(Ali)"]
    CSP --> ABL
    EXP --> MET["metrics.py<br/>(Noor)"]
    ABL --> MET
    MET --> PLOT["plots.py<br/>(Aisha)"]
    INST --> MAIN["main.py<br/>(Zoha)"]
    CSP --> MAIN
    GA --> MAIN
    HC --> MAIN
```

| Integration point | Producer | Consumer | What must match |
| ----------------- | -------- | -------- | --------------- |
| Data classes | Zoha | Everyone | Field names and types in 11.1.1 |
| `simulate()` and `SimResult` | Noor | Ali, Aisha, Zoha | Signature and field names in 11.1.3 |
| `generate()` | Zoha | Aisha, Ali, Noor | Signature, seeds, pressure values |
| `evaluate()` | Aisha | Hill Climbing (Aisha) | Same function for GA and HC |
| Solver result dicts | Ali, Aisha | `experiments.py`, `main.py`, integration test | Keys in 11.1.4 |
| `runs.csv` columns | Aisha | Noor (`metrics.py`), Aisha (`plots.py`) | Columns in 11.1.5 |
| `ablation.csv` columns | Ali | Noor, Aisha | Columns in 11.1.5 |

### 11.2 Individual Task Lists

The project lasts **at most 7 days**, so the **Week** column is replaced by **Day** (AM = morning, PM = afternoon/evening). Task IDs use a unique one-letter prefix per member: `Z` = Zoha, `N` = Noor, `A` = Ali, `S` = Aisha (A is already Ali, so Aisha uses S). Example: `A3` is Ali's third task. The same IDs are used in [TASK_ORDER.md](TASK_ORDER.md).

#### 11.2.1 Zoha Sohail

Area 1: Problem Model & Input Data. Branches: `feature/zoha-model-data`, `feature/zoha-demo`.

| Task ID | Task Description | Expected Deliverable | Est. Duration | Day |
| ------- | ---------------- | -------------------- | ------------- | --- |
| Z1 | Write `src/model.py`: `SLOTS`, `DT_H`, `Task` (with `domain()`), `Battery`, `Instance`, exactly as in 11.1.1 | `model.py` merged to `dev` | 1 h | Day 1 AM |
| Z2 | Create `data/house.json`, `timetable.json`, `tariff.json`, `appliances.json` with the guide's example values; fix the missing house values (OD-11) | Four JSON files | 1.5 h | Day 1 AM |
| Z3 | Write the loader in `src/instance.py`: `clock_to_slot()`, `solar_profile()`, `load_instance()`; expand appliances into tasks (fridge → 12 tasks, AC runs + order, washer after pump); clear errors for bad input | `load_instance("data")` returns a valid `Instance` | 4 h | Day 1 PM |
| Z4 | Write `generate(n_appliances, seed, pressure, panel_kw)`: fridge always included, template pool, random 2–10 h windows, light/heavy timetables, fixed seed | `generate()` + 5 example instances printed and checked by hand | 4 h | Day 2 |
| Z5 | Write `tests/test_instance.py` (TC-INS-01 to 08, TC-EDGE-01) | Passing tests | 2 h | Day 3 AM |
| Z6 | Write `main.py`: `--algo csp/ga/hc`, print schedule as clock times with cost and violations; `plot_example_day()` (stacked loads, outage bands, solar, SOC) | `python main.py --algo csp` works and shows the figure | 4 h | Day 3 PM |
| Z7 | Real house data: replace placeholders with one member's real appliance wattages, outage timetable and current DISCO TOU rates; note the sources | Updated `data/*.json` | 2 h | Day 4 |
| Z8 | Draft report: project overview, problem statement, input/data explanation | Report section draft | 3 h | Day 5 AM |
| Z9 | Example day: run all three algorithms on the real house; save `results/figures/example_day.png`; write 5 lines on what it shows | Figure + notes | 2 h | Day 5 PM |
| Z10 | Demo plan: exact steps for the live demo with `main.py`, a backup screenshot, and a test run on a teammate's laptop | Demo steps in slide notes, tested twice | 2 h | Day 6 AM |
| Z11 | Assemble the full report in the Implementation Guide §8.3 structure; fix headings, figure numbers and references | Full report draft | 3 h | Day 6 PM |
| Z12 | Slides for introduction, problem and model; run the live demo; full team rehearsal; viva practice | Slides + rehearsal | 4 h | Day 7 |

#### 11.2.2 Noor Fatima

Area 2: Shared Simulator. Branches: `feature/noor-simulator`, `feature/noor-metrics`, `feature/noor-integration-tests`.

| Task ID | Task Description | Expected Deliverable | Est. Duration | Day |
| ------- | ---------------- | -------------------- | ------------- | --- |
| N1 | Write the `src/simulator.py` stub: `SimResult` (with `feasible`) and signatures of `load_profile`, `simulate`, `order_violations`, `total_violations` with docstrings | Stub merged to `dev` | 1 h | Day 1 AM |
| N2 | Implement the simulator: load profile; per-slot energy flow (FR-SIM-02 to 05); cost; unserved Wh, over-inverter W, over-grid W, violated slots; SOC and load arrays; precedence check; works on partial schedules | Working `simulate()` | 4 h | Day 1 PM |
| N3 | Write `tests/test_simulator.py` (TC-SIM-01 to 08, TC-EDGE-02 to 04), including monotonicity on random partial schedules. **GATE 1** | All simulator tests pass | 3 h | Day 2 |
| N4 | Write `src/metrics.py` (FR-MET-01 to 07) and `tests/test_metrics.py` using a small hand-made CSV (TC-EXP-02) | Metric functions + passing tests | 3 h | Day 3 AM |
| N5 | Write `tests/test_integration.py` (TC-INT-01, TC-INT-02): all three solvers on one seeded instance; re-simulate each result | Passing integration test | 3 h | Day 3 PM |
| N6 | Speed up the simulator with NumPy (SH-02); regression test: old vs new on 200 random schedules, tolerance 1e-6 | Faster simulator + regression test | 3 h | Day 4 |
| N7 | Draft report: simulator logic, battery policy, the two monotone properties, evaluation metrics | Report section draft | 3 h | Day 5 AM |
| N8 | Build result tables from `runs.csv` and `ablation.csv` with `metrics.py` | `results/summary.csv` + report tables | 2.5 h | Day 5 PM |
| N9 | Final regression on `dev`: all tests, `main.py`, re-run 3 random sweep rows and confirm the same numbers (TC-SYS-03, TC-SYS-04) | Check results posted in the release PR | 2.5 h | Day 6 AM |
| N10 | Slides for simulator and metrics; check every number in the report and slides against the CSV files; rehearsal; viva practice | Slides + checked numbers | 4 h | Day 7 |

#### 11.2.3 Ali Zafar Awan

Area 3: CSP Algorithm, and Integration Lead. Branches: `feature/ali-csp`, `feature/ali-ablation` (plus `feature/ali-task-status` for daily status updates in TASK_ORDER.md).

| Task ID | Task Description | Expected Deliverable | Est. Duration | Day |
| ------- | ---------------- | -------------------- | ------------- | --- |
| A1 | Repo setup: folders, `src/__init__.py`, `requirements.txt`, `.gitignore`, `docs/`, first commit on `main`, create `dev`, branch protection; `src/csp.py` stub with `solve_csp` signature and result keys | Everyone can clone and branch from `dev` | 1.5 h | Day 1 AM |
| A2 | Plain backtracking: `consistent()`, `solve_csp()` with all switches off, `Timeout`, `nodes`/`evals`/`first_solution_s`, status and result dict | Plain backtracking runs on a hand-made 3-task instance | 3 h | Day 1 PM |
| A3 | Add MRV with degree tie-break (`mrv`) and forward checking (`fc`) | Both switches work alone and together | 4 h | Day 2 |
| A4 | Add least-cost value ordering (`lcv`) and branch-and-bound (`bnb`); speed-ups SH-01 | All four switches; faster solver | 4 h | Day 3 AM |
| A5 | Write `tests/test_csp.py`: brute-force check for n ≤ 5, infeasible case, timeout, switch combinations (TC-CSP-01 to 06). **GATE 2** | Passing CSP tests | 3 h | Day 3 PM |
| A6 | **Halfway integration check** on `dev` (Section 11.4); update statuses in TASK_ORDER.md | Halfway checklist ticked | 1.5 h | End of Day 3 |
| A7 | Write `src/ablation.py`: the five variants on n = 4 to 12 with the same instances; smoke run on n = 4 (TC-EXP-03) | Ablation script | 2.5 h | Day 4 |
| A8 | Run the full ablation; commit `results/ablation.csv` | `ablation.csv` | 2 h hands-on (+ run time) | Day 4 night – Day 5 AM |
| A9 | Report: CSP methodology, brute-force testing, ablation table and discussion, search trace for a 5-appliance instance (Implementation Guide §4.4) | Report section | 4 h | Day 5 PM |
| A10 | **Release:** PR `dev` → `main`; release checklist; approval from all three teammates; merge; tag `v1.0` | Tagged `main` | 1.5 h | Day 6 PM |
| A11 | Slides for CSP and ablation; rehearsal; viva practice; final submission upload | Slides + submission | 4 h | Day 7 |

#### 11.2.4 Aisha Atif

Area 4: GA, Hill Climbing & Comparison. Branches: `feature/aisha-ga-hc`, `feature/aisha-experiments`, `feature/aisha-plots`.

| Task ID | Task Description | Expected Deliverable | Est. Duration | Day |
| ------- | ---------------- | -------------------- | ------------- | --- |
| S1 | Write stubs: `src/ga.py` (`LAMBDA`, `penalty`, `evaluate`, `run_ga` signatures) and `CSV_COLUMNS` in `src/experiments.py` | Stubs merged to `dev` | 1 h | Day 1 AM |
| S2 | GA core: chromosome, fitness, penalty, tournament (k = 3), uniform crossover (0.9), mutation (1/n, 70/30), elitism (2), stopping rules, result dict | `run_ga()` runs | 4 h | Day 1 PM |
| S3 | `greedy_seeds()` (two seeds) and `src/hill_climb.py` with neighbourhood, first improvement and random restarts | Both work on a small instance | 4 h | Day 2 |
| S4 | Write `tests/test_ga_hc.py` (TC-GA-01 to 05, TC-HC-01 to 02) | Passing tests | 2.5 h | Day 3 AM |
| S5 | Write `src/experiments.py`: grid, seeds, same budget, `multiprocessing.Pool`, row-by-row CSV; smoke run (n = 4 and 6, 2 instances, 5 s budget) (TC-EXP-01) | Harness + smoke CSV | 4 h | Day 3 PM |
| S6 | GA tuning on 5 tuning instances: population {30, 60, 120}, mutation {0.5/n, 1/n, 2/n}, λ {100, 1000, 10000}; fix the best values | Tuned parameters + tuning table | 3 h | Day 4 |
| S7 | Write `src/plots.py` for FR-PLOT-01 to 04, using the smoke-run CSV | Four plot functions | 3 h | Day 4 |
| S8 | Run the full sweep; commit `results/runs.csv` (TC-SYS-01). **GATE 3** | `runs.csv` | 1 h hands-on (+ run time) | Day 4 night – Day 5 AM |
| S9 | Final figures from the real CSV files; comparison analysis: crossover point, hypotheses confirmed or rejected | `results/figures/*.png` + analysis notes | 3 h | Day 5 PM |
| S10 | Report: GA, Hill Climbing and algorithm comparison (using Noor's tables) | Report sections | 4 h | Day 6 AM |
| S11 | Slides for GA, Hill Climbing and comparison; rehearsal; viva practice | Slides | 4 h | Day 7 |

**Workload check:** Zoha ≈ 32.5 h, Noor ≈ 29 h, Ali ≈ 31 h (plus integration lead duties), Aisha ≈ 33.5 h. These are hands-on hours, without waiting for long runs. Every member codes, tests, writes a report section and presents.

### 11.3 Task Dependencies

The full step-by-step order is in [TASK_ORDER.md](TASK_ORDER.md). The main dependencies:

| Task | Depends on | Why |
| ---- | ---------- | --- |
| Everything | Z1, N1, S1, A1 | Data classes, stubs and repo must exist first |
| N2 (simulator) | Z1 | Uses `Task`, `Battery`, `Instance` |
| A3, S3 | N2 | The CSP and GA call the real simulator |
| A5 (GATE 2) | A4, Z4, N3 | Brute-force check needs the full CSP, generated instances and a tested simulator |
| N5 (integration test) | A4, S3, Z4, N3 | Needs all three solvers and the generator |
| Z6 (`main.py`) | Z3, A4, S3, N3 | Runs all three solvers on the demo house |
| S6 (GA tuning) | A6 | Needs a verified CSP optimum to measure the GA's gap |
| S8 (full sweep) | S5, S6, N6 | Needs the harness, fixed GA parameters and the final simulator |
| S9, N8 | S8, A8 | Need the final CSV files |
| Z11 (report) | All report sections | Puts them together |
| Day 7 tasks | Z11, A10 | Slides use the final report and released code |

**Parallel work:** GA and CSP code are written at the same time (Day 1 to Day 3). They only meet in the integration test and the experiments. The Implementation Guide says "do not start the GA until the CSP passes its brute-force check". We respect this by making **GA tuning and the comparison** wait for GATE 2. GA coding does not wait.

### 11.4 Halfway Mark

**When:** end of Day 3. **Checked by:** Ali (A6), with all four present.

| # | Must be true on `dev` | Evidence |
| - | --------------------- | -------- |
| 1 | `model.py`, `instance.py` (loader + generator) and `data/*.json` are merged | Z1 to Z6 ✅ |
| 2 | Simulator is merged and **GATE 1** passed | N1 to N3 ✅ |
| 3 | CSP has all four switches and **GATE 2** passed (matches brute force for n ≤ 5) | A1 to A5 ✅ |
| 4 | GA and Hill Climbing run through the shared simulator and their tests pass | S1 to S4 ✅ |
| 5 | `metrics.py` and the integration test pass | N4, N5 ✅ |
| 6 | Experiment harness smoke run produced a CSV with the agreed columns | S5 ✅ |
| 7 | `python main.py --algo csp`, `--algo ga` and `--algo hc` all run on the demo house | Z6 ✅ |
| 8 | `python -m pytest` passes on a fresh clone of `dev` | A6 ✅ |
| 9 | Interfaces in Section 11.1 are frozen | Team agreement |

**If the halfway mark is missed**, cut scope in this order:

1. Drop all Could Haves.
2. Drop SH-02 (NumPy simulator) and SH-08 (GA repair).
3. Keep the 20 s budget for all n (drop SH-06).
4. Reduce GA/HC seeds from 10 to 5 per instance. State this in the report.

---

## 12. Milestones

Day 1 is the first working day. Write the real dates here: Day 1 = `____`, Day 7 = `____`.

| Day | Focus | Done when | Gate |
| --- | ----- | --------- | ---- |
| Day 1 | Repo setup, interface agreement, stubs, data model, data files; start simulator, loader, CSP and GA code | Stubs and `model.py` on `dev`; simulator draft ready | – |
| Day 2 | Simulator tests, generator, MRV + forward checking, greedy seeds, Hill Climbing | Simulator tests pass | **GATE 1:** simulator unit tests pass |
| Day 3 | Least-cost ordering, branch-and-bound, unit tests, metrics, integration test, `main.py`, harness smoke run | CSP equals brute force for n ≤ 5; everything merged | **GATE 2:** CSP matches brute force · **HALFWAY MARK** |
| Day 4 | GA tuning, plots code, ablation script, simulator speed-up, real house data; start the full sweep in the evening | Sweep and ablation running | – |
| Day 5 | Finish runs; result tables; final figures; example day; report drafts | All runs saved to CSV | **GATE 3:** all runs saved to CSV |
| Day 6 | Final report sections, final regression, release `dev` → `main`, report assembly | `main` tagged `v1.0`; full report draft | – |
| Day 7 | Slides, live demo, viva rehearsal, submission | Submitted | – |

---

## 13. Testing Plan

Mark each test ✅ Pass or ❌ Fail when it is run. ⬜ = not run yet.

### 13.1 Simulator tests (`tests/test_simulator.py`, Noor)

| Test ID | Test Description | Steps | Expected Result | Pass/Fail |
| ------- | ---------------- | ----- | --------------- | --------- |
| TC-SIM-01 | Base cost with nothing else | No tasks, no outages, no solar; simulate | Cost = base energy × price (plus the first battery top-up if `soc0 < 1`); SOC stays at 100 % after the first top-up | ⬜ |
| TC-SIM-02 | Battery drain in an outage | One outage, only base load | SOC drops by exactly base W × 0.5 h / η per outage slot | ⬜ |
| TC-SIM-03 | Inverter overload | 1,200 W AC in an outage slot, 1,000 W inverter | `over_inverter_w == 200` and `feasible == False` | ⬜ |
| TC-SIM-04 | Monotonicity | Random partial schedules; add one task | Cost never goes down; violations never go down | ⬜ |
| TC-SIM-05 | Precedence check | Washer starts before the pump ends | `order_violations == 1` | ⬜ |
| TC-SIM-06 | Grid limit | Grid-on slot with load above `grid_cap_w` | `over_grid_w > 0`, `feasible == False` | ⬜ |
| TC-SIM-07 | Minimum SOC | Long outage with heavy essential load | SOC never below `soc_min`; shortfall in `unserved_wh` | ⬜ |
| TC-SIM-08 | Surplus solar | Solar above load at midday | Battery charges; SOC never above 1.0 | ⬜ |

### 13.2 Input and generator tests (`tests/test_instance.py`, Zoha)

| Test ID | Test Description | Steps | Expected Result | Pass/Fail |
| ------- | ---------------- | ----- | --------------- | --------- |
| TC-INS-01 | Clock to slot | `clock_to_slot("06:00")`, `("00:00")`, `("24:00")` | 12, 0, 48 | ⬜ |
| TC-INS-02 | Fridge expansion | Load the demo house | 12 fridge tasks, all `essential == True` | ⬜ |
| TC-INS-03 | AC runs | AC with `runs: 2` | 2 AC tasks and a precedence pair `ac#1` → `ac#2` | ⬜ |
| TC-INS-04 | Washer after pump | Load the demo house | Precedence pair (pump, washer) exists | ⬜ |
| TC-INS-05 | Domains | Every task in the demo house | Domain non-empty and inside 0 … 47 | ⬜ |
| TC-INS-06 | Seeded generator | `generate(8, 1)` twice; `generate(8, 2)` | First two identical; third different | ⬜ |
| TC-INS-07 | Generator content | `generate(n, seed)` for n = 4 … 20 | Fridge always included; n appliances | ⬜ |
| TC-INS-08 | Bad input | Window shorter than run; unknown `after`; time `"06:15"` | `ValueError` with a clear message | ⬜ |

### 13.3 CSP tests (`tests/test_csp.py`, Ali)

| Test ID | Test Description | Steps | Expected Result | Pass/Fail |
| ------- | ---------------- | ----- | --------------- | --------- |
| TC-CSP-01 | Small feasible instance | Hand-made 3-task instance | `status == "complete"`, schedule has zero violations | ⬜ |
| TC-CSP-02 | Brute-force optimum (GATE 2) | Generated instances with n ≤ 5; compare to brute-force enumeration | Same optimal cost; same infeasible verdicts | ⬜ |
| TC-CSP-03 | Proven infeasible | AC whose whole window is inside an outage, 1,000 W inverter | `status == "complete"`, `assign is None` | ⬜ |
| TC-CSP-04 | Timeout | Large instance, `time_limit=0.5` | `status == "timeout"`; returns within the limit plus a small margin | ⬜ |
| TC-CSP-05 | Switches agree | All switch combinations with `bnb=True` | Same optimal cost for every combination | ⬜ |
| TC-CSP-06 | Statistics | Any solved instance | `nodes > 0`, `evals > 0`, `first_solution_s ≤ runtime` | ⬜ |

### 13.4 GA and Hill Climbing tests (`tests/test_ga_hc.py`, Aisha)

| Test ID | Test Description | Steps | Expected Result | Pass/Fail |
| ------- | ---------------- | ----- | --------------- | --------- |
| TC-GA-01 | Genes stay legal | Run crossover and mutation many times | Every gene inside its task's domain | ⬜ |
| TC-GA-02 | Repeatable | `run_ga(inst, seed=3)` twice | Identical results | ⬜ |
| TC-GA-03 | Penalty | Feasible schedule; then one of each violation | Penalty 0; then > 0 for each violation type | ⬜ |
| TC-GA-04 | Elitism | Record best fitness per generation | Never gets worse | ⬜ |
| TC-GA-05 | Time limit | `time_limit=1` on a large instance | Stops within the limit plus a small margin | ⬜ |
| TC-HC-01 | Climb improves | Run one climb from a random start | Final fitness ≤ start fitness | ⬜ |
| TC-HC-02 | Budget and seed | `max_evals=500`, same seed twice | `evals ≤ 500`; identical results | ⬜ |

### 13.5 Edge cases

| Test ID | Test Description | Steps | Expected Result | Pass/Fail |
| ------- | ---------------- | ----- | --------------- | --------- |
| TC-EDGE-01 | Window equals run length | Task with window exactly its duration | Domain has exactly one value | ⬜ |
| TC-EDGE-02 | No outages | Empty timetable | No inverter or battery violations possible | ⬜ |
| TC-EDGE-03 | Load exactly at inverter limit | 1,000 W total load in an outage, 1,000 W inverter | Allowed (constraint is ≤); no over-inverter violation | ⬜ |
| TC-EDGE-04 | End of day | Task that ends at slot 48 (`latest_end = 48`) | Simulated correctly; no index error | ⬜ |

### 13.6 Metrics, experiments and integration tests

| Test ID | Test Description | Steps | Expected Result | Pass/Fail |
| ------- | ---------------- | ----- | --------------- | --------- |
| TC-EXP-01 | Harness smoke run | n = 4 and 6, 2 instances, 5 s budget | CSV has exactly the agreed columns; one row per run | ⬜ |
| TC-EXP-02 | Metrics | Hand-made CSV with known values | Feasibility rate, gap and means equal hand-calculated values | ⬜ |
| TC-EXP-03 | Ablation smoke run | n = 4, all five variants | 5 rows per instance; `"all"` cost equals CSP optimum | ⬜ |
| TC-INT-01 | Same judge for all | One seeded instance; run CSP, GA, HC; re-simulate each schedule | Re-simulated cost and feasibility equal the reported values | ⬜ |
| TC-INT-02 | CSP is cheapest | Same instance; CSP completes | CSP cost ≤ cost of every feasible GA/HC result | ⬜ |
| TC-INT-03 | Main program | `python main.py --algo csp`, `ga`, `hc` | Each prints a schedule and cost; no error | ⬜ |

### 13.7 Complete system tests

| Test ID | Test Description | Steps | Expected Result | Pass/Fail |
| ------- | ---------------- | ----- | --------------- | --------- |
| TC-SYS-01 | Full sweep | Run `python -m src.experiments` | `runs.csv` has 140 × 21 = 2,940 rows (fewer only if seeds were reduced as per 11.4) | ⬜ |
| TC-SYS-02 | Example day | Run `main.py` on the real house | Fridge never cut (`unserved_wh == 0`); AC not in outage slots; figure saved | ⬜ |
| TC-SYS-03 | Fresh clone | Clone `dev`, new venv, `pip install -r requirements.txt`, `python -m pytest` | All tests pass | ⬜ |
| TC-SYS-04 | Reproducibility | Re-run 3 random rows of the sweep | Same cost, violations and feasibility (runtime may differ) | ⬜ |

---

## 14. Risks and Limitations

### 14.1 Risks

| ID | Risk | Effect | Plan |
| -- | ---- | ------ | ---- |
| R-01 | Only 7 days | Little time to recover from delays | Clear daily steps, halfway check, cut list in 11.4 |
| R-02 | A simulator bug | Every result is wrong | Simulator first, tested hardest (GATE 1); any later change marks dependent tests 🔄 |
| R-03 | Interfaces change after Day 1 | Other members' code breaks | Interface keepers approve; changes go through the process in the Git guide |
| R-04 | Full sweep takes too long | No results by Day 5 | 20 s budget, `multiprocessing.Pool`, start on Day 4 evening; reduce seeds if needed |
| R-05 | CSP too slow even for small n | Brute-force check and ablation delayed | Speed-ups SH-01; test with n ≤ 5 first |
| R-06 | GA tuned on the test instances | Unfair comparison | Separate tuning seeds (11.1.6) |
| R-07 | Different Python versions or machines | Different results or errors | Same Python minor version; all final runs on one machine |
| R-08 | Merge conflicts | Lost time, broken code | One owner per file; small PRs; pull `dev` often |
| R-09 | A member is unavailable for a day | Their tasks block others | The review partner knows the code and can take over urgent tasks |
| R-10 | Real tariff or timetable values not found | Demo uses placeholders | Keep the guide's placeholder values and say so in the report |

### 14.2 Limitations

- The battery follows a fixed rule. It does not choose when to charge or discharge.
- No battery ageing; efficiency is fixed.
- The timetable is assumed to be known and correct.
- The solar curve is a simple clear-sky model scaled by a weather factor.
- Time resolution is 30 minutes.
- AC runs are fixed blocks, not a comfort model.
- Tariff values are placeholders unless real DISCO rates are entered.
- The CSP is optimal only when it completes within the time limit.
- GA and Hill Climbing give no guarantee of feasibility or optimality.

---

## 15. Open Decisions

Each decision has a default. If nobody objects by the "Decide by" time, the default is used.

| ID | Decision | Default (proposal) | Owner | Decide by |
| -- | -------- | ------------------ | ----- | --------- |
| OD-01 | Time budget per run | 20 s for all runs (the guide's own suggestion); 60 s for n ≥ 12 only if time allows | Aisha, Ali | Day 3 PM |
| OD-02 | Sweep size if the smoke run shows it is too slow | Keep 10 instances per n; reduce GA/HC seeds from 10 to 5 | Aisha | Day 4 |
| OD-03 | Solar factor (1 kW vs no panel) | Full sweep with 1 kW; no-panel runs only for n ≤ 10 if time allows | Aisha, Zoha | Day 3 PM |
| OD-04 | Generator outages: guide §2.5 says k ∈ {3, 4, 5} one- or two-hour outages; §7.1 uses light (3 × 1 h) and heavy (4 × 2 h) | `pressure` sets the count and length; start times are random by seed | Zoha | Day 1 AM |
| OD-05 | Extra files not in the guide's layout (`src/__init__.py`, `metrics.py`, `ablation.py`, split test files) | Use them, so no two people edit the same file | All | Day 1 AM |
| OD-06 | Whose house is the "real house" | Decide in the Day 1 meeting | Zoha | Day 1 AM |
| OD-07 | GA repair step | Skip unless the GA is ahead of schedule on Day 4 | Aisha | Day 4 |
| OD-08 | Report and slide format (Word, Google Docs, LaTeX) and whether they go in the repo | Shared online document; final PDF added to `docs/` on Day 6 | Zoha | Day 1 AM |
| OD-09 | Which Could Have (if any) | None until GATE 3; then Simulated Annealing first | All | Day 5 PM |
| OD-10 | Python version | 3.11 or newer; same minor version for all four | Ali | Day 1 AM |
| OD-11 | Missing house values: `soc0`, `max_charge_w`, `base_w` | Zoha proposes values in the Day 1 meeting | Zoha | Day 1 AM |
| OD-12 | Fridge window detail: must the run only *start* inside its 2-hour window, or also *finish* inside it? | Start inside (as the guide says): the last legal start is the last slot of the window | Zoha, Noor | Day 1 AM |

---

## 16. Glossary

| Term | Meaning |
| ---- | ------- |
| Ablation study | Turning techniques on and off one by one to measure what each adds. |
| Assignment | A schedule: `{task_index: start_slot}`. Can be partial. |
| Backtracking | Assign variables one by one; undo the last choice when a constraint breaks. |
| Branch-and-bound | Search that keeps the best solution so far and prunes branches that cannot beat it. |
| Brute force | Trying every possible schedule. Only possible for very small n. |
| Chromosome | One GA individual: a list of start slots. |
| Crossover | Making children by mixing genes of two parents. |
| Degree heuristic | Prefer the variable involved in the most constraints. |
| DISCO | Electricity distribution company in Pakistan (e.g. LESCO in Lahore). |
| Domain | The legal start slots of a task. |
| Elitism | Copying the best individuals unchanged to the next generation. |
| Essential load | A load that must never cut out (the fridge). |
| Evaluation | One call to the fitness function (one simulation). |
| Feasibility rate | Percentage of runs that end with zero hard violations. |
| Fitness | The score the GA and Hill Climbing minimise: cost + λ × penalty. |
| Forward checking | After an assignment, remove values from other variables that can no longer work. |
| Gate | A check that must pass before the team moves on. |
| Grid limit (sanctioned load) | The most power the house may draw from the grid. |
| Hard constraint | A rule that must never be broken. |
| Hill Climbing | Local search that only accepts improving moves. |
| Instance | One complete problem input. |
| Inverter limit | The most power the UPS can supply at once. |
| λ (lambda) | Weight of the penalty in the fitness. |
| Least-cost value ordering | Trying the cheapest start slots first. |
| Load-shedding | Planned power cuts. |
| Local optimum | A solution no single move can improve, though better ones exist. |
| MRV | Minimum remaining values: choose the variable with the fewest legal values. |
| Mutation | A small random change to a chromosome. |
| Optimality gap | How far a cost is above the best known cost, as a fraction. |
| Peak / off-peak | Expensive and cheaper tariff hours. |
| Precedence | One task must finish before another starts. |
| Proven infeasible | The CSP finished the whole search and found no valid schedule. |
| Random restart | Starting Hill Climbing again from a new random schedule. |
| Seed | A number that fixes the random generator, so runs repeat exactly. |
| Simulated Annealing | Local search that sometimes accepts worse moves. |
| Slot | 30 minutes of the day; 48 per day. |
| SOC | State of charge of the battery (0 to 1). |
| Task | One run of one appliance. |
| Tournament selection | Pick k random individuals; the best becomes a parent. |
| TOU tariff | Time-of-use tariff: price depends on the hour. |
| UPS | Battery and inverter that power the house during outages. |
| Unserved energy | Energy needed during an outage that the battery could not supply. |
