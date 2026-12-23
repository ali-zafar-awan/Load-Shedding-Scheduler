# Load-Shedding-Aware Solar/UPS Appliance Scheduler — Task Order & Dependencies

This file shows **who does what, in which order, and who is waiting for whom**. Task details (deliverables, hours) are in the [SRS, Section 11.2](SRS.md#112-individual-task-lists). Git steps are in the [Git Team Guide](GIT_GUIDE.md).

| Member | Area | Task IDs | SRS Reference |
| ------ | ---- | -------- | ------------- |
| Zoha Sohail | Area 1: Problem Model & Input Data | Z1 to Z12 | [SRS §11.2.1](SRS.md#1121-zoha-sohail) |
| Noor Fatima | Area 2: Shared Simulator | N1 to N10 | [SRS §11.2.2](SRS.md#1122-noor-fatima) |
| Ali Zafar Awan | Area 3: CSP Algorithm + Integration Lead | A1 to A11 | [SRS §11.2.3](SRS.md#1123-ali-zafar-awan) |
| Aisha Atif | Area 4: GA, Hill Climbing & Comparison | S1 to S11 | [SRS §11.2.4](SRS.md#1124-aisha-atif) |

The project lasts **at most 7 days**. Write the real dates here: Day 1 = `____`, Day 7 = `____`.

---

## How to Read This File

- Follow the steps **from top to bottom**.
- Tasks **within the same step** can be done **in parallel** by different people. (Only exception: in Step 1, everyone waits for A1 first.)
- A task can start only after **all** tasks in its **"Waits for"** column are complete (✅ and merged into `dev`).
- **"Nothing"** means the task can start immediately.
- If one person has two tasks in the same step, do them in the order listed.
- **When you finish a task, you update its icon yourself** (⬜ → ✅). See "Who updates the icons" below.

## Legend

| Icon | Meaning |
| ---- | ------- |
| ⬜ | Not started |
| 🔄 | Must be redone or re-tested (something it depends on changed) |
| ✅ | Completed and merged into `dev` |

**Who updates the icons:** each person updates the icon of **their own task** when they finish it. Example: when Zoha finishes Z1, Zoha changes `⬜ Z1` to `✅ Z1` in Section 1.

- Change the icon **on your own branch, before you merge into `dev`** ([Git Team Guide](GIT_GUIDE.md#step-4-when-your-task-is-finished-update-your-icon-then-update-from-dev), Step 4). It then turns ✅ at the same moment the task is merged into `dev`.
- Change **only your own task's row**. Never edit another person's icon (the one exception is marking 🔄, below).
- If you forgot and already merged, make one small commit on your branch that only changes the icon, and merge it into `dev`.

**When to use 🔄:** if a merged file changes after other tasks were built on it (for example `model.py` or `simulator.py`), every task that "waits for" it becomes 🔄. The person who changed the file marks those tasks 🔄 in the same merge. Each task's owner then re-runs their tests and switches it back to ✅.

---

## At a Glance

| When | Zoha | Noor | Ali | Aisha | Gate |
| ---- | ---- | ---- | --- | ----- | ---- |
| Day 1 AM | Z1, Z2 | N1 | A1 | S1 | – |
| Day 1 PM | Z3 | N2 | A2 | S2 | – |
| Day 2 | Z4 | N3 | A3 | S3 | **GATE 1** (N3) |
| Day 3 AM | Z5 | N4 | A4 | S4 | – |
| Day 3 PM | Z6 | N5 | A5 | S5 | **GATE 2** (A5) |
| End of Day 3 | | | A6 | | 🏁 **HALFWAY MARK** |
| Day 4 | Z7 | N6 | A7 | S6, S7 | – |
| Day 4 night – Day 5 AM | Z8 | N7 | A8 | S8 | **GATE 3** (S8, A8) |
| Day 5 PM | Z9 | N8 | A9 | S9 | – |
| Day 6 AM | Z10 | N9 | release prep | S10 | – |
| Day 6 PM | Z11 | release check | A10 | release check | Release `v1.0` |
| Day 7 | Z12 | N10 | A11 | S11 | Submission |

---

## Section 1: Step-by-Step Execution Order

### Step 1 — Repo Setup and Interface Agreement (Day 1 Morning)

> ⚠️ **DO THIS ON DAY ONE.** This step unblocks everyone. Start with a **30-minute meeting of all four members**. Read [SRS §11.1](SRS.md#111-interfaces-to-agree-on-day-1) together, agree on every name, signature and file format, and settle the Day 1 decisions in [SRS §15](SRS.md#15-open-decisions) (OD-04, OD-05, OD-06, OD-08, OD-10, OD-11, OD-12). After the meeting, Ali does **A1** first. As soon as A1 is on GitHub, Z1, Z2, N1 and S1 start at the same time.

| Task | Who | What | Waits for |
| ---- | --- | ---- | --------- |
| ✅ A1 | Ali | Create repo structure, `src/__init__.py`, `requirements.txt`, `.gitignore`; first commit on `main`; create `dev` and the branches `zoha`, `noor`, `ali`, `aisha`; `src/csp.py` stub | Nothing |
| ⬜ Z1 | Zoha | `src/model.py`: `SLOTS`, `DT_H`, `Task`, `Battery`, `Instance` | A1 |
| ⬜ Z2 | Zoha | `data/house.json`, `timetable.json`, `tariff.json`, `appliances.json` | A1 |
| ⬜ N1 | Noor | `src/simulator.py` stub: `SimResult` and function signatures | A1 |
| ✅ S1 | Aisha | `src/ga.py` stub and `CSV_COLUMNS` in `src/experiments.py` | A1 |

**End of step:** all stubs merged into `dev`. Everyone pulls `dev`. From now on, everyone can `import` everyone else's module.

### Step 2 — Foundation Code (Day 1 Afternoon)

| Task | Who | What | Waits for |
| ---- | --- | ---- | --------- |
| ⬜ Z3 | Zoha | Loader: `clock_to_slot()`, `solar_profile()`, `load_instance()`; appliances → tasks | Z1, Z2 |
| ⬜ N2 | Noor | Full simulator: load profile, energy flow, cost, violations, precedence check | Z1, N1 |
| ⬜ A2 | Ali | Plain backtracking, `consistent()`, timeout, statistics | A1, Z1, N1 |
| ✅ S2 | Aisha | GA core: chromosome, fitness, selection, crossover, mutation, elitism, stopping | Z1, N1, S1 |

**Integration point:** Ali and Aisha code against Noor's **stub** in this step. They test against the real simulator once N2 is merged (expected by the end of Day 1).

### Step 3 — Module Features (Day 2)

| Task | Who | What | Waits for |
| ---- | --- | ---- | --------- |
| ⬜ Z4 | Zoha | `generate(n, seed, pressure, panel_kw)`: seeded random houses | Z3 |
| ⬜ N3 | Noor | `tests/test_simulator.py` incl. monotonicity. **GATE 1: simulator unit tests pass** | N2 |
| ⬜ A3 | Ali | MRV with degree tie-break, and forward checking | A2, N2 |
| ⬜ S3 | Aisha | `greedy_seeds()` and `src/hill_climb.py` | S2, N2 |

**Integration point:** after GATE 1, the simulator is the fixed judge. Any later change to it needs a yes from Noor and Ali, and marks dependent tasks 🔄.

### Step 4 — Finish Modules and Unit Tests (Day 3 Morning)

| Task | Who | What | Waits for |
| ---- | --- | ---- | --------- |
| ⬜ Z5 | Zoha | `tests/test_instance.py` | Z4 |
| ⬜ N4 | Noor | `src/metrics.py` + `tests/test_metrics.py` (built on the agreed CSV columns, tested with a hand-made CSV) | S1 |
| ⬜ A4 | Ali | Least-cost value ordering, branch-and-bound, speed-ups | A3 |
| ⬜ S4 | Aisha | `tests/test_ga_hc.py` | S3, Z4 |

### Step 5 — CSP Gate and First Integration (Day 3 Afternoon)

| Task | Who | What | Waits for |
| ---- | --- | ---- | --------- |
| ⬜ A5 | Ali | `tests/test_csp.py` with brute-force check. **GATE 2: CSP matches brute force for n ≤ 5** | A4, Z4, N3 |
| ⬜ N5 | Noor | `tests/test_integration.py`: all three solvers on one instance, re-simulated | A4, S3, Z4, N3 |
| ⬜ Z6 | Zoha | `main.py`: run one house, print schedule, `plot_example_day()` | Z3, A4, S3, N3 |
| ⬜ S5 | Aisha | `src/experiments.py` harness + smoke run | Z4, A4, S3 |

**Integration point:** this is the first time all modules run together. Expect small interface mismatches. Fix them today, not tomorrow.

---

## 🏁 HALFWAY MARK — End of Day 3

> **Everything above this line must be ✅ before the team moves on.** Ali runs the check with all four members present. Full checklist: [SRS §11.4](SRS.md#114-halfway-mark).

| Task | Who | What | Waits for |
| ---- | --- | ---- | --------- |
| ⬜ A6 | Ali | Halfway integration check: all work merged into `dev`, `python -m pytest` green on a fresh clone of `dev`, `main.py` runs all three algorithms, harness smoke CSV correct; interfaces frozen | All tasks in Steps 1–5 |

**If the halfway mark is missed:** use the cut list in [SRS §11.4](SRS.md#114-halfway-mark). Do not start Step 6 with broken tests.

---

### Step 6 — Tuning, Ablation, Plots and Real Data (Day 4)

| Task | Who | What | Waits for |
| ---- | --- | ---- | --------- |
| ⬜ Z7 | Zoha | Real house values in `data/*.json` (wattages, timetable, DISCO rates) | Z6 |
| ⬜ N6 | Noor | NumPy speed-up of the simulator + regression test (Should Have) | N3, A6 |
| ⬜ A7 | Ali | `src/ablation.py` (five CSP variants) + smoke run | A5, Z4 |
| ⬜ S6 | Aisha | GA tuning on 5 separate tuning instances; fix parameters | A6 |
| ⬜ S7 | Aisha | `src/plots.py` (four plots) using the smoke-run CSV | S5, N4 |

> **N6 deadline:** if N6 is not merged by **Day 4, 6 pm**, the team skips it. The sweep then runs on the plain simulator. Do not hold up Step 7.

### Step 7 — Run Experiments and Draft Report (Day 4 Night to Day 5 Morning)

Start both long runs on **Day 4 evening** on **one machine** (the same machine for all runs). While the machine works, Zoha and Noor write.

| Task | Who | What | Waits for |
| ---- | --- | ---- | --------- |
| ⬜ S8 | Aisha | Full sweep → `results/runs.csv`. **GATE 3: all runs saved to CSV** | S5, S6, N6 (or the skip decision) |
| ⬜ A8 | Ali | Full ablation → `results/ablation.csv` | A7, N6 (or the skip decision) |
| ⬜ Z8 | Zoha | Report draft: overview, problem statement, input/data | Z7 |
| ⬜ N7 | Noor | Report draft: simulator logic, battery policy, monotone properties, metrics | N6 (or the skip decision) |

### Step 8 — Results, Figures and Tables (Day 5 Afternoon)

| Task | Who | What | Waits for |
| ---- | --- | ---- | --------- |
| ⬜ S9 | Aisha | Final figures from real CSVs; comparison and crossover point | S7, S8, A8 |
| ⬜ N8 | Noor | Result tables → `results/summary.csv` | N4, S8, A8 |
| ⬜ Z9 | Zoha | Example day on the real house → `results/figures/example_day.png` | Z7, N6, S6 |
| ⬜ A9 | Ali | Report: CSP methodology, testing, ablation, search trace | A5, A8 |

### Step 9 — Final Sections and Final Regression (Day 6 Morning)

| Task | Who | What | Waits for |
| ---- | --- | ---- | --------- |
| ⬜ S10 | Aisha | Report: GA, Hill Climbing, algorithm comparison | S9, N8 |
| ⬜ N9 | Noor | Final regression on `dev`: all tests, `main.py`, re-run 3 sweep rows | S9, N8, Z9, A8 |
| ⬜ Z10 | Zoha | Live demo plan, backup screenshot, test run on a teammate's laptop | Z9 |

Ali uses this time to check `dev` and prepare the release checklist.

### Step 10 — Release and Report Assembly (Day 6 Afternoon)

| Task | Who | What | Waits for |
| ---- | --- | ---- | --------- |
| ⬜ A10 | Ali | **Release:** all four say OK on the release checklist; Ali merges `dev` into `main`; tag `v1.0` | N9 |
| ⬜ Z11 | Zoha | Assemble the full report (Implementation Guide §8.3 structure) | Z8, N7, N8, A9, S10, Z9 |

Noor and Aisha run the release checklist on their own laptops (part of A10) and read the report draft as Zoha assembles it.

### Step 11 — Slides, Demo, Viva and Submission (Day 7)

Every member presents their own area **and** must be able to answer all viva questions in [SRS §10.2](SRS.md#102-viva-questions-everyone-should-answer). The day ends with a **full team rehearsal**.

| Task | Who | What | Waits for |
| ---- | --- | ---- | --------- |
| ⬜ Z12 | Zoha | Slides: introduction, problem, model; runs the live demo | Z10, Z11, A10 |
| ⬜ N10 | Noor | Slides: simulator and metrics; checks every number in report and slides against the CSVs | Z11 |
| ⬜ A11 | Ali | Slides: CSP and ablation; uploads the final submission | A10, Z11 |
| ⬜ S11 | Aisha | Slides: GA, Hill Climbing and comparison | Z11 |

---

## Section 2: Each Person's Own Order

### Zoha Sohail (Area 1: Problem Model & Input Data)

| # | Task ID | Task | Day | Needs from a Teammate |
| - | ------- | ---- | --- | --------------------- |
| 1 | Z1 | `src/model.py` data classes | Day 1 AM | **Ali (A1)** |
| 2 | Z2 | Four JSON input files | Day 1 AM | **Ali (A1)** |
| 3 | Z3 | Loader in `instance.py` | Day 1 PM | Nothing |
| 4 | Z4 | Seeded generator `generate()` | Day 2 | Nothing |
| 5 | Z5 | `tests/test_instance.py` | Day 3 AM | Nothing |
| 6 | Z6 | `main.py` + `plot_example_day()` | Day 3 PM | **Noor (N3)**, **Ali (A4)**, **Aisha (S3)** |
| 7 | Z7 | Real house data | Day 4 | Nothing |
| 8 | Z8 | Report draft: overview, problem, input/data | Day 5 AM | Nothing |
| 9 | Z9 | Example-day run and figure | Day 5 PM | **Noor (N6)**, **Aisha (S6)** |
| 10 | Z10 | Live demo plan | Day 6 AM | Nothing |
| 11 | Z11 | Assemble the full report | Day 6 PM | **Noor (N7, N8)**, **Ali (A9)**, **Aisha (S10)** |
| 12 | Z12 | Slides and live demo | Day 7 | **Ali (A10)** |

### Noor Fatima (Area 2: Shared Simulator)

| # | Task ID | Task | Day | Needs from a Teammate |
| - | ------- | ---- | --- | --------------------- |
| 1 | N1 | `simulator.py` stub | Day 1 AM | **Ali (A1)** |
| 2 | N2 | Full simulator | Day 1 PM | **Zoha (Z1)** |
| 3 | N3 | Simulator tests (GATE 1) | Day 2 | Nothing |
| 4 | N4 | `metrics.py` + tests | Day 3 AM | **Aisha (S1)** |
| 5 | N5 | Integration test | Day 3 PM | **Ali (A4)**, **Aisha (S3)**, **Zoha (Z4)** |
| 6 | N6 | NumPy speed-up + regression test | Day 4 | **Ali (A6)** |
| 7 | N7 | Report draft: simulator and metrics | Day 5 AM | Nothing |
| 8 | N8 | Result tables | Day 5 PM | **Aisha (S8)**, **Ali (A8)** |
| 9 | N9 | Final regression on `dev` | Day 6 AM | **Aisha (S9)**, **Zoha (Z9)**, **Ali (A8)** |
| 10 | N10 | Slides; number check | Day 7 | **Zoha (Z11)** |

### Ali Zafar Awan (Area 3: CSP Algorithm + Integration Lead)

| # | Task ID | Task | Day | Needs from a Teammate |
| - | ------- | ---- | --- | --------------------- |
| 1 | A1 | Repo setup + `csp.py` stub | Day 1 AM | Nothing |
| 2 | A2 | Plain backtracking | Day 1 PM | **Zoha (Z1)**, **Noor (N1)** |
| 3 | A3 | MRV + degree, forward checking | Day 2 | **Noor (N2)** |
| 4 | A4 | Least-cost ordering, branch-and-bound, speed-ups | Day 3 AM | Nothing |
| 5 | A5 | CSP tests + brute force (GATE 2) | Day 3 PM | **Zoha (Z4)**, **Noor (N3)** |
| 6 | A6 | Halfway integration check | End of Day 3 | **Everyone's Steps 1–5 tasks** |
| 7 | A7 | `ablation.py` | Day 4 | **Zoha (Z4)** |
| 8 | A8 | Full ablation run | Day 4 night – Day 5 AM | **Noor (N6)** or the skip decision |
| 9 | A9 | Report: CSP section | Day 5 PM | Nothing |
| 10 | A10 | Release `dev` → `main`, tag `v1.0` | Day 6 PM | **Noor (N9)**; OK from Zoha, Noor and Aisha |
| 11 | A11 | Slides; final submission | Day 7 | **Zoha (Z11)** |

### Aisha Atif (Area 4: GA, Hill Climbing & Comparison)

| # | Task ID | Task | Day | Needs from a Teammate |
| - | ------- | ---- | --- | --------------------- |
| 1 | S1 | `ga.py` stub + `CSV_COLUMNS` | Day 1 AM | **Ali (A1)** |
| 2 | S2 | GA core | Day 1 PM | **Zoha (Z1)**, **Noor (N1)** |
| 3 | S3 | Greedy seeds + Hill Climbing | Day 2 | **Noor (N2)** |
| 4 | S4 | GA/HC tests | Day 3 AM | **Zoha (Z4)** |
| 5 | S5 | Experiment harness + smoke run | Day 3 PM | **Zoha (Z4)**, **Ali (A4)** |
| 6 | S6 | GA tuning | Day 4 | **Ali (A6)** |
| 7 | S7 | `plots.py` | Day 4 | **Noor (N4)** |
| 8 | S8 | Full sweep (GATE 3) | Day 4 night – Day 5 AM | **Noor (N6)** or the skip decision |
| 9 | S9 | Final figures + comparison | Day 5 PM | **Ali (A8)** |
| 10 | S10 | Report: GA, HC, comparison | Day 6 AM | **Noor (N8)** |
| 11 | S11 | Slides | Day 7 | **Zoha (Z11)** |

---

## Section 3: Who Is Waiting for Whom

| If This Is Late... | These People/Tasks Are Blocked |
| ------------------ | ------------------------------ |
| A1 (repo setup) | Nobody can push. Everyone's Step 1 work stays on their laptop. |
| Z1 (`model.py`) | **Everyone:** Z3, N2, A2, S2, and so the whole project |
| Z2 (JSON files) | Zoha: Z3 |
| N1 (simulator stub) | Noor: N2 · Ali: A2 · Aisha: S2 |
| S1 (GA stub, CSV columns) | Aisha: S2 · Noor: N4 |
| N2 (simulator) | Noor: N3 · Ali: A3 · Aisha: S3 |
| Z3 (loader) | Zoha: Z4, Z6 |
| N3 (GATE 1) | Ali: A5 · Noor: N5, N6 · Zoha: Z6 |
| Z4 (generator) | Zoha: Z5 · Aisha: S4, S5 · Ali: A5, A7 · Noor: N5 |
| A3 (MRV, forward checking) | Ali: A4, and through it the CSP gate |
| S3 (seeds, Hill Climbing) | Aisha: S4, S5 · Noor: N5 · Zoha: Z6 |
| A4 (full CSP) | Ali: A5 · Noor: N5 · Zoha: Z6 · Aisha: S5 |
| N4 (`metrics.py`) | Aisha: S7 · Noor: N8 |
| A5 (GATE 2) | Ali: A6 (halfway), A7 |
| Any Step 1–5 task | Ali: A6 (halfway) → Aisha: S6 · Noor: N6 |
| Z6 (`main.py`) | Zoha: Z7 → Z8, Z9 |
| S5 (harness) | Aisha: S7, S8 |
| S6 (GA tuning) | Aisha: S8 · Zoha: Z9 |
| N6 (speed-up) | Aisha: S8 · Ali: A8 · Noor: N7 · Zoha: Z9. **Skip it at Day 4, 6 pm if late.** |
| A7 (ablation script) | Ali: A8 |
| S7 (plots) | Aisha: S9 |
| S8 (GATE 3, sweep) | Aisha: S9 · Noor: N8 → S10, N9 → A10 |
| A8 (ablation run) | Aisha: S9 · Noor: N8 · Ali: A9 |
| S9 (final figures) | Aisha: S10 · Noor: N9 |
| N8 (tables) | Aisha: S10 · Noor: N9 · Zoha: Z11 |
| Z9 (example day) | Zoha: Z10, Z11 · Noor: N9 |
| N9 (final regression) | Ali: A10 (release) |
| Z8, N7, A9, S10 (report sections) | Zoha: Z11 (report assembly) |
| Z11 (full report) | **Everyone's Day 7 tasks:** Z12, N10, A11, S11 |
| A10 (release) | Zoha: Z12 (demo from `main`) · Ali: A11 (submission) |

### Critical Chain

The longest chain of waiting in the project. A delay **anywhere on this chain** delays the final submission.

**Z1 → N2 → A3 → A4 → A5 → A6 → S6 → S8 → S9 → S10 → Z11 → Day 7 (Z12, N10, A11, S11)**

```mermaid
flowchart LR
    Z1["Z1<br/>model.py"] --> N2["N2<br/>simulator"]
    N2 --> A3["A3<br/>MRV + FC"]
    A3 --> A4["A4<br/>least-cost + bound"]
    A4 --> A5["A5<br/>GATE 2"]
    A5 --> A6["A6<br/>HALFWAY"]
    A6 --> S6["S6<br/>GA tuning"]
    S6 --> S8["S8<br/>GATE 3 sweep"]
    S8 --> S9["S9<br/>figures"]
    S9 --> S10["S10<br/>report section"]
    S10 --> Z11["Z11<br/>full report"]
    Z11 --> D7["Day 7<br/>slides, demo, viva"]
```

**Review this chain at the start of every day** (the project is only one week long, so a weekly review is too late). Use a **10-minute stand-up**:

1. Each member says: what I finished, what I am doing today, what is blocking me.
2. Ali checks every task on the critical chain. Is it on time?
3. If a chain task is late, the team helps its owner first. The buddy partner (Zoha ↔ Noor, Ali ↔ Aisha) is the first helper.
4. Ali checks that the ⬜ / 🔄 / ✅ icons in this file match what is really merged in `dev`, and reminds anyone who forgot to update their own icon.
