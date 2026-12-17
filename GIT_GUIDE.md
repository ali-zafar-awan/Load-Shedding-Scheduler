# Git Team Guide — Load-Shedding-Aware Solar/UPS Appliance Scheduler

This guide explains how our group of four works on one repo without breaking each other's code.

- Repo: <https://github.com/ali-zafar-awan/Load-Shedding-Scheduler>
- What to build: [SRS](docs/SRS.md)
- Who does what, and in which order: [Task Order & Dependencies](docs/TASK_ORDER.md)

---

## How it works

We have **6 branches**:

| Branch | Who uses it | What it is for |
| ------ | ----------- | -------------- |
| `main` | **Only Ali**, once, at the final release | The stable, final, working version |
| `dev` | Everyone merges into it | The shared version where all our work comes together |
| `zoha` | Zoha | Zoha's own work (model, data, `main.py`) |
| `noor` | Noor | Noor's own work (simulator, metrics, integration test) |
| `ali` | Ali | Ali's own work (CSP, ablation) |
| `aisha` | Aisha | Aisha's own work (GA, Hill Climbing, experiments, plots) |

- You **write code only on your own branch**.
- When a task is finished and tested, you **merge your branch into `dev`** and push.
- Others then **bring `dev` into their branch** to get your work.
- At the end, Ali **merges `dev` into `main`** for the final submission.

```
main    ●──────────────────────────────────────────●  v1.0 (Day 6, Ali)
         \                                        /
dev       ●──────●─────────●─────────●───────────●
                 ↑         ↑         ↑
               merge     merge     merge
                 |         |         |
zoha / noor /  ●──●──●   ●──●──●   ●──●──●
ali / aisha
```

Work always flows **your branch → `dev` → `main`**. Never write code directly on `dev` or `main`.

---

## One-time setup (everyone)

### 1. Install the tools

- [Git](https://git-scm.com/downloads)
- [Python 3.11 or newer](https://www.python.org/downloads/). All four of us use the **same minor version** (for example, all 3.12).
- [VS Code](https://code.visualstudio.com/) with the **Python** extension

### 2. Tell Git who you are

```bash
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
```

Use the same email as your GitHub account.

### 3. Accept the invite

Ali adds you as a collaborator on GitHub. Open the invite email (or <https://github.com/notifications>) and click **Accept**. Without this you cannot push.

### 4. Clone the repo

```bash
git clone https://github.com/ali-zafar-awan/Load-Shedding-Scheduler.git
cd Load-Shedding-Scheduler
```

GitHub may ask you to sign in the first time.

### 5. Create the Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest                     # should run without errors
```

Activate the environment (`source .venv/bin/activate`) every time you open a new terminal. In VS Code, pick it with **Ctrl + Shift + P → Python: Select Interpreter → .venv**.

### 6. Switch to your own branch

```bash
git fetch
git switch zoha                      # use YOUR branch: zoha, noor, ali or aisha
git branch                           # the * shows the branch you are on
```

VS Code also shows the current branch in the **bottom-left corner**. Always check it before you start coding.

---

## Repo setup (Ali only, task A1, Day 1 morning)

Do this once, before anyone else starts.

1. Create the folders and starter files:

```bash
cd Load-Shedding-Scheduler
mkdir -p data src tests results docs
touch src/__init__.py
# create requirements.txt, .gitignore (see below) and the src/csp.py stub
git add .
git status                           # check: no .venv, no __pycache__
git commit -m "A1: project skeleton, requirements and docs"
git push -u origin main
```

2. Create the other 5 branches and upload them:

```bash
git switch -c dev   && git push -u origin dev
git switch -c zoha  && git push -u origin zoha
git switch dev
git switch -c noor  && git push -u origin noor
git switch dev
git switch -c ali   && git push -u origin ali
git switch dev
git switch -c aisha && git push -u origin aisha
git switch ali
```

3. On GitHub: **Settings → Collaborators → Add people**, and add Zoha, Noor and Aisha.

`requirements.txt`:

```text
numpy
pandas
matplotlib
pytest
```

`.gitignore`:

```gitignore
# Python
__pycache__/
*.py[cod]
.pytest_cache/

# Virtual environments
.venv/
venv/

# Editors and OS
.vscode/
.idea/
.DS_Store
Thumbs.db

# Secrets
.env

# Scratch output (final results are committed on purpose)
results/smoke/
results/scratch/
*.log
```

Final results **are** committed: `results/runs.csv`, `results/ablation.csv`, `results/summary.csv` and `results/figures/*.png`. Test runs go into `results/smoke/` or `results/scratch/`, which Git ignores.

---

## Daily workflow

The example uses Noor's branch. Use **your own** branch name.

### Step 1: Before you start, get everyone's latest work

```bash
git status                           # should say "nothing to commit, working tree clean"
git switch dev
git pull                             # download the newest dev
git switch noor                      # back to YOUR branch
git merge dev                        # bring everyone's latest work into your branch
```

### Step 2: Do your task

- Work on the task from [TASK_ORDER.md](docs/TASK_ORDER.md).
- Edit **only your own files** (see the owner column in [SRS §9.3](docs/SRS.md#93-project-folder-structure)).
- Use the exact names and signatures from [SRS §11.1](docs/SRS.md#111-interfaces-to-agree-on-day-1).

### Step 3: Test

```bash
python -m pytest                     # all tests must pass, not only yours
```

### Step 4: Save your work (commit) and upload it (push)

```bash
git add src/simulator.py tests/test_simulator.py     # add your files by name
git commit -m "N2: add slot-by-slot energy flow and cost"
git push
```

> The first time, Git may ask you to use `git push -u origin noor`. Run exactly what it suggests.

Commit message format: **`<task ID>: <what you did>`**

| Good | Bad |
| ---- | --- |
| `A3: add MRV with degree tie-break` | `update` |
| `S2: add tournament selection and uniform crossover` | `fixed stuff` |
| `Z3: expand fridge into 12 duty-cycle tasks` | `changes` |

Commit every small finished piece, not once at the end of the day.

### Step 5: When your task is finished, merge it into `dev`

> Tell the group chat first: "Merging N2 into dev." **Only one person merges into `dev` at a time.**

```bash
git switch dev
git pull                             # get the newest dev first
git merge noor                       # add your work to dev
python -m pytest                     # make sure dev still works
git push                             # upload dev
git switch noor                      # go back to your branch
```

If Git reports a **conflict**, see [Fixing a merge conflict](#fixing-a-merge-conflict). If tests fail on `dev`, fix them **before** you push.

### Step 6: Tell the others

Post in the group chat: "N2 is in `dev`." Teammates who were waiting for it (see [TASK_ORDER.md](docs/TASK_ORDER.md)) now run **Step 1** to get it.

Example: Ali waits for **N2** before starting **A3**. When Noor posts that N2 is in `dev`, Ali runs Step 1 and then starts A3.

---

## Rules

1. **Never code on `main` or `dev`.** Use them only to `pull` and `merge`.
2. **Only Ali touches `main`**, once, at the final release, after all four agree.
3. **Check your branch** (bottom-left of VS Code, or `git branch`) before editing.
4. **Run `git status` before every `git switch`.** Uncommitted changes can block the switch or follow you to the wrong branch.
5. **Pull `dev` before you start and before you merge.**
6. **Test before you merge into `dev`.** Never push code that does not run.
7. **One person merges into `dev` at a time.** Say so in the group chat.
8. **Edit only your own files.** Two people editing the same file causes most conflicts.
9. **Ask before changing a shared interface** (next section).
10. **Do not commit** `.venv/`, `__pycache__/`, scratch results, passwords or keys.
11. **Write clear commit messages** with the task ID: `A3: add MRV`, not `update`.

---

## Changing a shared interface

Shared interfaces are the things other people's code depends on:

| Interface | Owner |
| --------- | ----- |
| `Task`, `Battery`, `Instance`, `SLOTS`, `DT_H` in `src/model.py`; keys in `data/*.json`; `generate()` | Zoha |
| `simulate()`, `SimResult`, `order_violations()`, `total_violations()` | Noor |
| `solve_csp()` result keys; `ablation.csv` columns | Ali |
| `evaluate()`, `run_ga()`, `run_hill_climb()` result keys; `runs.csv` columns | Aisha |

To change one:

1. **Ask first** in the group chat: what changes, why, and whose code is affected.
2. Get a **yes from the owner and from Ali**.
3. Make the change and update [SRS §11.1](docs/SRS.md#111-interfaces-to-agree-on-day-1) in the same commit.
4. Merge into `dev` and tell everyone. Everyone runs **Step 1**. Ali marks the affected tasks 🔄 in [TASK_ORDER.md](docs/TASK_ORDER.md), and their owners re-run their tests.

After the **Halfway Mark** (end of Day 3), interface changes need **all four** to agree.

---

## Integration and final release

### Who is responsible

**Ali is the Integration Lead.** Ali:

- sets up the repo and the 6 branches (A1);
- pulls `dev` every morning and runs `python -m pytest`; if `dev` is broken, finds who merged last and asks them to fix it first;
- helps with conflicts that touch more than one person's files;
- runs the halfway check (A6) and the final release (A10);
- updates the status icons in [TASK_ORDER.md](docs/TASK_ORDER.md) (on the `ali` branch).

### How modules come together in `dev`

Every time someone merges into `dev` (Step 5), that is a small integration step. The planned checkpoints:

| When | What is in `dev` | Check |
| ---- | ---------------- | ----- |
| End of Day 1 morning | All starter files (`model.py`, simulator, CSP and GA stubs) | Everyone can `import` every module |
| Day 2 | Simulator | **GATE 1:** simulator tests pass |
| Day 3 afternoon | CSP, GA, Hill Climbing, generator, `main.py`, experiment harness | **GATE 2** + `tests/test_integration.py` |
| End of Day 3 | Everything so far | 🏁 **Halfway check (A6)** |
| Day 5 morning | Experiment results | **GATE 3:** all runs saved to CSV |
| Day 6 | Final results, figures and fixes | Final check (N9) + release (A10) |

### How integration testing is done

1. **Unit tests**: each owner writes tests for their own module (`tests/test_*.py`).
2. **Integration test** (`tests/test_integration.py`, N5): runs CSP, GA and Hill Climbing on the same instance and checks the simulator agrees with each result.
3. **Main program check**: `python main.py --algo csp`, `--algo ga` and `--algo hc` all run.
4. **Final check** (N9): all of the above on a fresh clone of `dev`.

### Final release: `dev` → `main` (Ali, task A10)

Before the release, each member checks this list on their own laptop and says **"OK"** in the group chat:

- [ ] Every task up to Step 10 in [TASK_ORDER.md](docs/TASK_ORDER.md) is ✅.
- [ ] Fresh clone of `dev` → new `.venv` → `pip install -r requirements.txt` → `python -m pytest`: all pass.
- [ ] `python main.py --algo csp`, `ga` and `hc` run.
- [ ] `results/runs.csv`, `results/ablation.csv`, `results/summary.csv` and the five figures are in `dev`.
- [ ] No `.venv/`, `__pycache__/`, scratch results, passwords or keys in the repo.

When **all four** have said OK, Ali releases:

```bash
git switch dev
git pull
git switch main
git pull
git merge dev
python -m pytest
git push
git tag -a v1.0 -m "Final submission"
git push origin v1.0
```

If a bug is found after the release: fix it on your branch → merge into `dev` → Ali merges `dev` into `main` again and tags `v1.1`.

---

## Fixing a merge conflict

A conflict happens when two people changed the same lines of the same file. Git stops and asks you to decide.

1. Run `git status`. Files marked `both modified` have conflicts.
2. Open the file in VS Code. You will see:

```
<<<<<<< HEAD
your version of the code
=======
the other person's version
>>>>>>> dev
```

3. VS Code shows buttons above it: **Accept Current**, **Accept Incoming**, **Accept Both**. Choose the correct result (or edit by hand). Make sure no `<<<<<<<`, `=======` or `>>>>>>>` lines remain.
4. Save the file, then:

```bash
git add <the-file>
git commit -m "Resolve merge conflict with dev"
python -m pytest                     # make sure everything still works
git push
```

If you are not sure which version is correct, **ask the teammate who wrote the other part** instead of guessing.

---

## If something goes wrong

| Problem | What to do |
| ------- | ---------- |
| I made changes on `dev` or `main` by mistake (**not committed**) | `git stash`, then `git switch <your-branch>`, then `git stash pop`. Your changes move to your branch. |
| I want to undo my last commit (**not pushed yet**) | `git reset --soft HEAD~1` (your changes stay in the files). |
| I want to throw away my changes to one file | `git restore <file>` |
| I pushed something broken to `dev` | Tell the group chat at once, fix it on your branch, and merge again. |
| I committed a password, token or key | Tell Ali at once and change that password or key. Deleting the file later is not enough. |
| `git switch` says my changes would be overwritten | Commit your work first (`git add` + `git commit`), then switch. |
| Tests pass for me but fail for a teammate | Check that you both have the same Python version, an activated `.venv`, and the latest `dev`. |

---

## Quick command reference

| What you want | Command |
| ------------- | ------- |
| Download the repo | `git clone https://github.com/ali-zafar-awan/Load-Shedding-Scheduler.git` |
| See which branch you are on | `git branch` |
| See what changed | `git status` |
| Get the list of remote branches | `git fetch` |
| Switch branch | `git switch <branch>` |
| Download the newest changes | `git pull` |
| Bring `dev` into your branch | `git merge dev` |
| Add your branch to `dev` (while on `dev`) | `git merge <your-branch>` |
| Stage a file | `git add <file>` |
| Save a snapshot | `git commit -m "N2: message"` |
| Upload your commits | `git push` |
| Run all tests | `python -m pytest` |
| Undo uncommitted changes in a file | `git restore <file>` |
| See recent commits | `git log --oneline -10` |

## Using the VS Code buttons instead of commands

The **Source Control** icon (left sidebar, third icon) can do the same things:

- **Stage** changes: click `+` next to a file
- **Commit**: type a message, click **Commit**
- **Push / Pull**: click **Sync Changes** or the `...` menu
- **Switch branch**: click the branch name at the bottom-left

The terminal commands above are clearer and work the same for everyone, so use them when something goes wrong.
