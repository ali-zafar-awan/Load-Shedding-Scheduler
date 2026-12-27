# CSP Solver: Method, Testing and Ablation

## 1. The scheduling problem as a CSP

| CSP part | In this project |
| -------- | --------------- |
| Variables | One per task: the slot in which the task starts |
| Domains | The start slots allowed by the task's time window (the day has 48 half-hour slots) |
| Constraints | No unserved load in an outage, inverter limit in outages, grid limit when the grid is on, task order (washer after pump, second AC run after the first) |
| Objective | Lowest grid cost for the day, in Rs |

An appliance can give more than one task. The fridge gives 12 tasks, one for each 2-hour window, and the AC gives two. The demo house has five appliances but 17 tasks, and its domains allow about 1.35 × 10¹³ different schedules. Trying them all is not possible, so the solver has to rule out large groups of schedules at once.

## 2. How the solver works

The solver in `src/csp.py` uses backtracking. It gives one task a start slot, checks the partial schedule with the shared simulator, and undoes the choice if a rule is broken. The GA and Hill Climbing are scored by the same simulator, so all costs can be compared.

### 2.1 Why a partial schedule can be rejected early

Pruning is safe because of two properties of the simulator:

1. **Adding a task never repairs a broken schedule.** A new task only adds load. If the battery already runs out, or the inverter is already overloaded, more load cannot fix it.
2. **Adding a task never lowers the cost.** Extra load is paid for from the grid, either directly or later when the battery is recharged. Free solar power can make the extra cost zero, but not negative.

The first property lets the solver drop a branch as soon as a rule is broken. The second makes the cost of a partial schedule a lower bound on the cost of every schedule built from it. Test TC-SIM-04 checks both properties on 500 random partial schedules.

### 2.2 Search techniques

| Technique | What it does | Switch |
| --------- | ------------ | ------ |
| MRV | Picks the free task with the fewest start slots left. Ties go to the task with the most order links, then to the one with the highest power. | `mrv` |
| Forward checking | After each choice, removes the start slots of free tasks that would now break a rule. If a task has no slot left, the solver backtracks at once. | `fc` |
| Least-cost ordering | Tries the start slot with the lowest cost first. | `lcv` |
| Branch-and-bound | Keeps searching after the first schedule and cuts branches that cannot be cheaper than the best one found. | `bnb` |

In our code `lcv` means **least-cost value**. The textbook "least-constraining value" is a different rule: it picks the value that leaves the most choices for other variables. We order by cost so that the first schedule is already cheap, which gives branch-and-bound a good cost to compare with.

**A tighter bound.** The cost of the partial schedule alone is a weak bound, because it treats all remaining tasks as free. Our solver also adds the least that each remaining task must cost. It uses the cheapest start slot of the task and subtracts solar power that nobody uses yet. For an outage slot it uses the cheapest price at which the battery can be recharged later.

**Fewer simulator calls.** The load limits and the task order are quick to check, so they are checked before the simulator is called. Results from forward checking are saved and used again.

### 2.3 Reading the result

| Status | Schedule | Meaning |
| ------ | -------- | ------- |
| `complete` | found | With branch-and-bound on, this is the cheapest possible schedule |
| `complete` | none | Proven infeasible: no legal schedule exists for this house |
| `timeout` | found or none | The best schedule found in the time limit. It may not be the cheapest. |

## 3. Testing

### 3.1 Comparison with brute force

To check that the solver really finds the cheapest schedule, we compared it with a brute-force program that tries every schedule. We used 30 generated houses: 1 to 5 appliances, light and heavy outages, three seeds each.

| Appliances | Houses | Schedules per house | Infeasible houses | Same result as brute force |
| ---------- | ------ | ------------------- | ----------------- | -------------------------- |
| 1 | 6 | 3,072 | 0 | 6 of 6 |
| 2 | 6 | 1,792 to 2,880 | 0 | 6 of 6 |
| 3 | 6 | 2,016 to 2,880 | 0 | 6 of 6 |
| 4 | 6 | 2,016 to 5,760 | 1 | 6 of 6 |
| 5 | 6 | 3,840 to 5,760 | 1 | 6 of 6 |

The CSP gave the same cost as brute force on all 28 feasible houses, and both found the same two houses infeasible. Brute force tried 96,368 schedules in total. The CSP needed 12,941 simulator calls.

There is one limit to this test. The 12 fridge tasks alone have about 12.6 million combinations, which is too many for brute force. We therefore fixed most fridge runs at a random legal slot, so that each house had at most 6,000 schedules. All other tasks kept their full time window.

### 3.2 Other tests

| Test | What it checks |
| ---- | -------------- |
| TC-CSP-01 | A small hand-made house gets a schedule with no violations |
| TC-CSP-03 | An AC whose whole window is an outage is reported as proven infeasible |
| TC-CSP-04 | The solver stops at its time limit and says so |
| TC-CSP-05 | With branch-and-bound on, all 8 combinations of the other three switches give the same cost |
| TC-CSP-06 | The search statistics are filled in and make sense |

All of these tests pass.

## 4. Search trace on the demo house

The demo house has a fridge, water pump, iron, AC and washing machine, with outages at 06:00, 10:00, 15:00, 19:00 and 23:00 (one hour each). All four techniques were on.

### 4.1 The first schedule

| Step | Task chosen | Slots left | Start | Why this task, and what happened |
| ---- | ----------- | ---------- | ----- | -------------------------------- |
| 1 | Fridge, 22:00 window | 3 | 23:00 | Fewest start slots, because the run must end by midnight. Forward checking then cut each AC run from 21 start slots to 9: the AC needs 1,200 W and the inverter gives 1,000 W, so it cannot run in an outage. |
| 2 | Iron | 4 | 08:30 | Tied with the other fridge runs at 4 slots. It has the highest power of these. |
| 3–13 | Other 11 fridge runs | 4 each | 00:00 to 21:00 | After the 10:00 fridge run was placed in the 10:00 outage, the pump lost 3 of its 29 slots. Pump, fridge and base load together need 1,050 W. |
| 14 | AC, first run | 9 | 12:00 | The second run must come later, so it went from 9 slots to 6. |
| 15 | AC, second run | 6 | 21:00 | First slot after the evening price peak. |
| 16 | Washer | 21 | 10:00 | The pump must finish before the washer starts, so the pump went from 26 slots to 9. |
| 17 | Pump | 9 | 09:00 | First full schedule: Rs 343.79. |

The solver found this first schedule without backtracking, at node 18.

### 4.2 Improving it

Branch-and-bound then kept searching for cheaper schedules:

| Node | Cost (Rs) | Main change |
| ---- | --------- | ----------- |
| 18 | 343.79 | First schedule |
| 20 | 335.45 | Pump to 11:00, washer to 14:30 |
| 350 | 334.83 | Washer to 14:00, one fridge run moved |
| 759 | 331.45 | One fridge run moved |
| 3,049 | 329.63 | Pump to 09:30, washer to 11:00, three fridge runs moved |
| 3,442 | 327.35 | First AC run to 12:30, pump to 10:00, washer to 11:30, two fridge runs moved |
| 3,485 | 323.98 | One fridge run moved to 14:30 |

The best schedule was found at node 3,485. The solver used the other 7,164 of its 10,649 nodes to prove that nothing cheaper exists. The whole search took about 8 seconds and 717,211 simulator calls.

### 4.3 The final schedule

| Task | Start |
| ---- | ----- |
| Iron | 08:30 |
| Pump | 10:00 |
| Washer | 11:30 |
| AC | 12:30 and 21:00 |
| Fridge | 00:00, 02:00, 04:00, 07:30, 09:00, 11:00, 12:00, 14:30, 16:00, 18:00, 21:00, 23:00 |

Both AC runs avoid the outages and the 17:00 to 21:00 price peak. The pump, washer and first AC run are placed in solar hours. The pump runs during the 10:00 outage: with the base load it needs 900 W, which is under the inverter limit.

The last fridge run is inside the 23:00 outage. This is a result of our model: the day ends at midnight, so the energy taken from the battery in that hour is never recharged or paid for. In a real house that cost would move to the next day.

## 5. Ablation study

### 5.1 Setup

We ran the solver in five ways on the same 100 houses: 4, 6, 8, 10 and 12 appliances, light and heavy outages, 10 houses each. Every run had a limit of 20 seconds. The data is in `results/ablation.csv`.

| Variant | MRV | Forward checking | Least-cost ordering | Branch-and-bound |
| ------- | --- | ---------------- | ------------------- | ---------------- |
| plain | | | | |
| mrv | ✔ | | | |
| fc | | ✔ | | |
| mrv_fc | ✔ | ✔ | | |
| all | ✔ | ✔ | ✔ | ✔ |

The five variants do not all have the same job. The first four stop at the first legal schedule. Only "all" looks for the cheapest one. We therefore split the results into houses with no legal schedule (11) and houses with one (89).

### 5.2 Houses with no legal schedule

Here all five variants have to do the same thing: prove that no schedule exists.

| Variant | Houses proven (of 11) | Mean nodes | Mean time (s) |
| ------- | --------------------- | ---------- | ------------- |
| plain | 0 | 501,850 | 20.00 |
| mrv | 1 | 364,106 | 18.18 |
| fc | 3 | 12,275 | 14.55 |
| mrv_fc | 11 | 3.4 | 0.02 |
| all | 11 | 3.4 | 0.02 |

Neither technique is enough alone, but together they proved all 11 houses infeasible with at most 7 nodes each. Forward checking finds the task that is running out of slots, and MRV picks that task next, so the dead end shows up near the start of the search. Without MRV, the solver first tries many combinations of tasks that have nothing to do with the problem.

This confirms our hypothesis that MRV with forward checking cuts the number of nodes by orders of magnitude. The real difference is larger than the table shows, because plain backtracking was stopped at 20 seconds on all 11 houses.

### 5.3 Houses with a legal schedule

| Variant | Timeouts (of 89) | Mean nodes | Mean time (s) | Mean cost (Rs) |
| ------- | ---------------- | ---------- | ------------- | -------------- |
| plain | 0 | 20.7 | 0.001 | 441.76 |
| mrv | 0 | 20.7 | 0.001 | 442.22 |
| fc | 0 | 20.7 | 0.041 | 441.76 |
| mrv_fc | 0 | 20.7 | 0.047 | 442.22 |
| all | 60 | 10,781 | 13.98 | 380.98 |

On these houses the first four variants never had to backtrack. MRV and forward checking did not save any nodes, and forward checking made the search slower because it calls the simulator many more times. Finding some legal schedule is easy here. Finding the cheapest one is the hard part.

Least-cost ordering and branch-and-bound lowered the cost by 15.3% per house on average compared with plain backtracking (from 1.1% to 32.9%). The price is search time. "All" finished on 29 of the 89 houses, so only those 29 costs are proven to be the lowest possible. The other 60 are the best found in 20 seconds.

| Appliances | Feasible houses | Proven optimal in 20 s |
| ---------- | --------------- | ---------------------- |
| 4 | 20 | 13 |
| 6 | 18 | 10 |
| 8 | 17 | 4 |
| 10 | 15 | 0 |
| 12 | 19 | 2 |

### 5.4 Reading the ablation figure

The figure `ablation_nodes.png` shows the mean number of nodes over all 100 houses. Two things in it can be misread:

- "All" is above MRV + forward checking because it keeps searching for the cheapest schedule.
- The lines for plain, mrv and fc go down at 12 appliances because only one house of that size is infeasible, compared with five at 10 appliances. The infeasible houses cause almost all of the nodes in these three variants.

### 5.5 Limits

- Node counts of runs that timed out depend on the speed of the computer. We used an Intel Core i7-12700H and ran 20 searches at the same time.
- Least-cost ordering and branch-and-bound were only tested together, so we cannot say how much each one adds.
- Eleven infeasible houses is a small sample.
