# Shared Simulator and Evaluation Metrics

## 1. Role of the simulator

All three solvers (CSP, Genetic Algorithm and Hill Climbing) only propose start times. One shared simulator decides what a schedule costs and whether it breaks a hard constraint, so every algorithm is judged by the same rules.

The day has 48 slots of 30 minutes. The input is an instance and a schedule {task_index: start_slot}, which may be partial. The output is SimResult: cost, unserved energy, inverter and grid excess, number of violated slots, battery state of charge (SOC) and load per slot.

## 2. Battery policy

The battery follows a fixed rule; the solvers do not control it. In each slot the load is the base load plus all running appliances, and solar serves it first.

- **Grid on:** the grid covers the remaining load. The battery charges from surplus solar, then from the grid, up to its maximum charging power. Grid energy is billed at the price of that slot.
- **Outage:** the battery covers the remaining load down to its minimum SOC. Any shortfall is recorded as unserved energy. Surplus solar charges the battery.

The round-trip efficiency is split equally between charging and discharging (the square root of the efficiency each way).

A slot is violated if the load exceeds the inverter limit during an outage, the load exceeds the grid limit while the grid is on, or some load cannot be supplied. Precedence violations (for example, the washer starting before the pump finishes) are counted separately.

## 3. Two monotone properties

Adding a task can only increase the load in some slots.

**The battery is never fuller.** Both cases start the day at the same battery level. In every slot, a higher load leaves less surplus solar and drains at least as much, and a battery that starts a slot lower cannot end it higher. By induction, this holds for all 48 slots.

**Feasibility is monotone.** Inverter and grid excess depend on the load, so they cannot fall. With a battery that is never fuller, unserved energy cannot fall either. A violated partial schedule therefore stays violated, and the CSP can safely prune it.

**Cost is monotone.** With the grid on, grid power equals the load minus solar plus charging power, or zero if that is negative. A higher load raises the first part, and a lower battery needs at least as much charging. Prices are not negative, so cost cannot fall. The cost of a partial schedule is therefore a lower bound for branch-and-bound.

These properties are also tested on random schedules.

## 4. Evaluation metrics

| Metric | Definition |
| ------ | ---------- |
| Feasibility rate | Percentage of runs with no hard violation |
| Violations | Mean violated slots plus broken precedences per run; mean unserved energy where recorded |
| Cost | Rs per day, over feasible runs only |
| Optimality gap | (cost - best known) / best known. Best known is the CSP cost if it completed, otherwise the lowest feasible cost found |
| Runtime | Wall-clock seconds per run |
| Effort | Nodes expanded (CSP) or fitness evaluations (GA, Hill Climbing) |
| Proven infeasible | Instances where the CSP completed and found no schedule |

## 5. Testing and speed-up

Unit tests cover battery drain, the inverter and grid limits, minimum SOC, solar charging, precedence and monotonicity.

The plan was to speed up the simulator with NumPy. In timing tests NumPy was slower for arrays of only 48 values, so the loop was optimised in plain Python instead. This made the simulator about twice as fast. A regression test compares the old and new versions on 200 random schedules with a tolerance of 1e-6.
