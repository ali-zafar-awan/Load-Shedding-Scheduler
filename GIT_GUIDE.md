# Git Team Guide — Load-Shedding-Aware Solar/UPS Appliance Scheduler

This guide explains how our group of four works on one repo without breaking each other's code.

- Repo: <https://github.com/ali-zafar-awan/Load-Shedding-Scheduler>
- What to build: [SRS](docs/SRS.md)
- Who does what, and in which order: [Task Order & Dependencies](docs/TASK_ORDER.md)

---

## How it works

We use three kinds of branches:

| Branch | What it is | Who writes to it |
| ------ | ---------- | ---------------- |
| `main` | The stable, final, working version | **Only Ali**, by merging `dev` through a release Pull Request that all four approve |
| `dev` | The shared development and integration branch | **Nobody directly.** Work arrives only through reviewed Pull Requests |
| `feature/<name>-<module>` | Your personal branch for one module | You |

```
main     ●──────────────────────────────────────────────●  v1.0 (Day 6)
          \                                            ↑
           \                              release PR (Ali, approved by all)
            \                                          |
dev          ●────────●───────────●──────────●─────────●
                      ↑           ↑          ↑
                   PR + review  PR + review  PR + review
                      |           |          |
feature/...     ●──●──●     ●──●──●    ●──●──●
```

Work flows **feature branch → `dev` → `main`**. Never the other way round, and never skip `dev`.

### Our branches and reviewers

| Person | Area | Feature branches | Tasks on that branch | Reviewer |
| ------ | ---- | ---------------- | -------------------- | -------- |
| Zoha Sohail | Problem Model & Input Data | `feature/zoha-model-data` | Z1 to Z5 | Noor |
| | | `feature/zoha-demo` | Z6, Z7, Z9 | Noor |
| Noor Fatima | Shared Simulator | `feature/noor-simulator` | N1, N2, N3, N6 | Zoha |
| | | `feature/noor-metrics` | N4, N8 | Zoha |
| | | `feature/noor-integration-tests` | N5 | Zoha |
| Ali Zafar Awan | CSP Algorithm + **Integration Lead** | `feature/ali-csp` | A2 to A5 | Aisha |
| | | `feature/ali-ablation` | A7, A8 | Aisha |
| Aisha Atif | GA, Hill Climbing & Comparison | `feature/aisha-ga-hc` | S1 to S4, S6 | Ali |
| | | `feature/aisha-experiments` | S5, S8 | Ali |
| | | `feature/aisha-plots` | S7, S9 | Ali |

- A1 (repo setup) is the **only** commit made directly on `main`, before branch protection is switched on.
- Ali updates the status icons in [TASK_ORDER.md](docs/TASK_ORDER.md) through a small daily PR from `feature/ali-task-status`.
- **Extra reviewers for shared files:** a PR that changes `src/model.py` or the `data/*.json` keys also needs Zoha. A PR that changes `simulator.py` or `SimResult` also needs Noor. Ali must be told about both (see [Changing a shared interface](#changing-a-shared-interface)).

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

### 6. Open it in VS Code

```bash
code .
```

Open the built-in terminal with **Ctrl + `** (backtick). Run all commands below there, from the project root.

---

## Repo setup (Ali only, task A1, Day 1 morning)

Do this once, before anyone else starts pushing.

```bash
cd Load-Shedding-Scheduler
mkdir -p data src tests results docs
touch src/__init__.py
# create requirements.txt, .gitignore (see below) and the src/csp.py stub
git add .
git status                           # check: no .venv, no __pycache__
git commit -m "A1: project skeleton, requirements and docs"
git push -u origin main
git switch -c dev
git push -u origin dev
```

`requirements.txt`:

```text
numpy
pandas
matplotlib
pytest
```

Then on GitHub:

1. **Settings → Collaborators → Add people:** add Zoha, Noor and Aisha.
2. **Settings → General → Default branch:** change it to `dev`. New Pull Requests will then target `dev` automatically.
3. **Settings → General → Pull Requests:** keep **Allow merge commits**. Untick **Allow squash merging** and **Allow rebase merging**. (We keep using the same branch for several tasks, and squash merges cause repeated conflicts in that case.)
4. **Settings → Branches → Add branch protection rule** (or **Rules → Rulesets**):
   - For `main`: require a pull request before merging, require 1 approval, block force pushes.
   - For `dev`: require a pull request before merging, require 1 approval.

> If GitHub does not allow protection rules (private repo on a free account), **the rules still apply by team agreement**. Nobody pushes to `main` or `dev` directly.

### `.gitignore`

```gitignore
# Python
__pycache__/
*.py[cod]
.pytest_cache/
*.egg-info/

# Virtual environments
.venv/
venv/
env/

# Editors and OS
.vscode/
.idea/
.DS_Store
Thumbs.db

# Jupyter
.ipynb_checkpoints/

# Secrets
.env

# Scratch output (final results are committed on purpose)
results/smoke/
results/scratch/
*.log
```

Final results **are** deliverables and **are** committed: `results/runs.csv`, `results/ablation.csv`, `results/summary.csv` and `results/figures/*.png`. Test runs and smoke runs go into `results/smoke/` or `results/scratch/`, which Git ignores.

---

## Development workflow (every task)

Use this for every task in [TASK_ORDER.md](docs/TASK_ORDER.md). The example is Noor working on N2. Use **your own** branch name and task ID.

### Step 1: Pull the latest `dev`

```bash
git status                           # should say "nothing to commit, working tree clean"
git switch dev
git pull
```

### Step 2: Create or switch to your feature branch

First time for this module (creates the branch from `dev`):

```bash
git switch -c feature/noor-simulator
```

Later tasks on the same module:

```bash
git switch feature/noor-simulator
git merge dev                        # bring your teammates' latest work into your branch
```

Check your branch before you edit anything: `git branch` (the `*` marks your branch), or look at the **bottom-left corner** of VS Code.

### Step 3: Implement your assigned task

- Edit **only the files you own** (see the folder table in [SRS §9.3](docs/SRS.md#93-project-folder-structure)).
- Need a change in someone else's file? Ask them. Do not edit it yourself.
- Use the exact names and signatures from [SRS §11.1](docs/SRS.md#111-interfaces-to-agree-on-day-1).

### Step 4: Test your changes locally

```bash
python -m pytest                     # all tests must pass, not only yours
python main.py --algo csp            # once main.py exists: check the program still runs
```

### Step 5: Commit with a meaningful message

Add your files by name. This avoids committing files you did not mean to.

```bash
git status                           # see what changed
git add src/simulator.py tests/test_simulator.py
git commit -m "N2: add slot-by-slot energy flow and cost"
```

Commit message format: **`<TASK-ID>: <what you did>`**

| Good | Bad |
| ---- | --- |
| `A3: add MRV with degree tie-break` | `update` |
| `S2: add tournament selection and uniform crossover` | `fixed stuff` |
| `Z3: expand fridge into 12 duty-cycle tasks` | `changes` |

Commit every small finished piece, not once at the end of the day.

### Step 6: Push your feature branch

```bash
git push -u origin feature/noor-simulator     # first push of this branch
git push                                      # every push after that
```

### Step 7: Create a Pull Request into `dev` (NOT `main`)

**On GitHub:**

1. Open the repo. Click **Compare & pull request** next to your branch.
2. Check the top line: **base: `dev`** ← **compare: `feature/noor-simulator`**. If base says `main`, change it to `dev`.
3. Title: `N2: simulator energy flow and cost`.
4. Fill in the description (template below).
5. On the right, under **Reviewers**, pick your reviewer (see the table above).
6. Click **Create pull request**.

**Or with the GitHub CLI** (optional):

```bash
gh pr create --base dev --title "N2: simulator energy flow and cost" --reviewer <reviewer-github-username>
```

**PR description template:**

```markdown
## Task
N2 (see docs/TASK_ORDER.md)

## What changed
- ...

## How I tested
- `python -m pytest`: all passed (paste the last line of the output)

## Interface change?
No / Yes: <what changed>, approved by <owner>
```

### Step 8: A teammate reviews

The reviewer:

```bash
git fetch
git switch feature/noor-simulator
python -m pytest
git switch dev                       # go back when done
```

Then on GitHub, open the PR → **Files changed** → add comments → **Review changes** → **Approve** or **Request changes**.

**Reviewer checklist:**

- [ ] The PR targets `dev`.
- [ ] Only the author's own files changed, or the change was agreed.
- [ ] `python -m pytest` passes on your machine.
- [ ] Names, signatures and file formats match [SRS §11.1](docs/SRS.md#111-interfaces-to-agree-on-day-1).
- [ ] No `.venv/`, `__pycache__/`, smoke results, passwords or keys in the PR.
- [ ] The code is readable: clear names, short docstrings.

**Review within 3 hours** during working time. In a 7-day project, a PR waiting overnight blocks someone.

### Step 9: Fix review comments and conflicts

Make the changes on the same branch. Then commit and push. The PR updates by itself.

```bash
git add src/simulator.py
git commit -m "N2: handle partial schedules (review fix)"
git push
```

If GitHub says **"This branch has conflicts"**:

```bash
git switch dev
git pull
git switch feature/noor-simulator
git merge dev                        # fix conflicts here (see below)
python -m pytest
git push
```

### Step 10: Merge into `dev` only after approval

When the PR has **at least one approval** and tests pass:

1. Click **Merge pull request** → **Create a merge commit** → **Confirm merge**.
2. Tell the group chat: "N2 is merged into `dev`."
3. Keep your branch if your next task uses the same module. Delete it when the module is finished (GitHub shows a **Delete branch** button).

### Step 11: Pull `dev` before your next dependent task

Before you start a task that waits for a teammate's work, bring their merged work into your branch:

```bash
git switch dev
git pull
git switch feature/ali-csp
git merge dev
python -m pytest
```

Example: Ali waits for **N2** before **A3**. When Noor says N2 is merged, Ali runs these commands and then starts A3.

---

## Important rules

1. **Nobody pushes directly to `main`.** Only Ali merges `dev` into `main`, through the release PR.
2. **Nobody pushes feature work directly to `dev`.** All work goes through a Pull Request.
3. **Every PR needs at least one teammate's approval.** You cannot approve your own PR.
4. **Test before creating a PR.** `python -m pytest` must pass. Never push code that does not run.
5. **Do not commit** temporary files, generated scratch output, large or unneeded datasets, virtual environments, or credentials. Keep `.gitignore` up to date.
6. **Keep commits small and meaningful**, with the task ID in the message.
7. **One PR = one task** (or two small tasks of the same module). Small PRs are reviewed faster.
8. **Coordinate before changing shared interfaces or core files** (next section).
9. **Edit only your own files.** Two people editing the same file causes most conflicts.
10. **Run `git status` before every `git switch`.** Uncommitted changes can block the switch or follow you to the wrong branch.
11. **Resolve merge conflicts carefully.** If unsure, ask the person who wrote the other version.
12. **Run long experiments on one machine only**, and commit their results from one branch (`feature/aisha-experiments` for `runs.csv`, `feature/ali-ablation` for `ablation.csv`).

---

## Changing a shared interface

Shared interfaces are the things other people's code depends on:

| Interface | Owner |
| --------- | ----- |
| `Task`, `Battery`, `Instance`, `SLOTS`, `DT_H` in `src/model.py`; keys in `data/*.json`; `generate()` signature | Zoha |
| `simulate()`, `SimResult`, `order_violations()`, `total_violations()` | Noor |
| `solve_csp()` result keys; `ablation.csv` columns | Ali |
| `evaluate()`, `run_ga()`, `run_hill_climb()` result keys; `runs.csv` columns | Aisha |

To change one:

1. **Ask first** in the group chat: what changes, why, and whose code is affected.
2. Get a **yes from the owner and from Ali**.
3. Make the change in a PR. In the same PR, update [SRS §11.1](docs/SRS.md#111-interfaces-to-agree-on-day-1).
4. After it is merged, **everyone pulls `dev`** (Step 11). Ali marks the affected tasks 🔄 in [TASK_ORDER.md](docs/TASK_ORDER.md). Their owners re-run their tests.

After the **Halfway Mark** (end of Day 3), interface changes need **all four** to agree.

---

## Integration and final release

### How modules are integrated into `dev`

- Every merged PR is a small integration step. Before merging, the author brings the latest `dev` into their branch (Step 9) and runs all tests. This keeps `dev` working at all times.
- Planned integration points (see [TASK_ORDER.md](docs/TASK_ORDER.md)):

| When | What is integrated | Check |
| ---- | ------------------ | ----- |
| End of Step 1 (Day 1 AM) | All stubs (`model.py`, simulator, CSP, GA) | Everyone can `import` every module |
| Day 2 | Simulator | **GATE 1:** simulator tests pass |
| Day 3 PM | CSP, GA, HC, generator, `main.py`, harness | **GATE 2** + `tests/test_integration.py` |
| End of Day 3 | Everything so far | 🏁 **Halfway check (A6)** |
| Day 5 AM | Experiment results | **GATE 3:** all runs saved to CSV |
| Day 6 | Final results, figures, fixes | Final regression (N9) + release (A10) |

### Who is responsible

**Ali is the Integration Lead.** Ali:

- sets up the repo and branch rules (A1);
- pulls `dev` every morning and runs `python -m pytest`; if `dev` is broken, finds the PR that broke it and asks its author to fix it first;
- helps with conflicts that touch more than one area;
- runs the halfway check (A6) and the release (A10);
- keeps the status icons in [TASK_ORDER.md](docs/TASK_ORDER.md) up to date.

### How integration testing is done

1. **Unit tests** for every module (`tests/test_*.py`). Each owner writes their own.
2. **Integration test** (`tests/test_integration.py`, N5): runs CSP, GA and HC on the same seeded instance, then re-simulates each schedule and checks that the reported cost and feasibility match.
3. **Main program check:** `python main.py --algo csp`, `--algo ga` and `--algo hc` all run on the demo house.
4. **Smoke run** of the experiment harness (S5) and the ablation (A7) on small settings, before the long runs.
5. **Final regression** (N9): all of the above on a fresh clone, plus re-running 3 random rows of the sweep to confirm the same numbers.

### How `dev` is verified before merging into `main`

Ali opens the release PR (**base: `main`** ← **compare: `dev`**, title `Release v1.0`) and pastes this checklist. Each reviewer ticks it on their own machine.

- [ ] Every task up to Step 10 in [TASK_ORDER.md](docs/TASK_ORDER.md) is ✅.
- [ ] Fresh clone of `dev` → new `.venv` → `pip install -r requirements.txt` → `python -m pytest`: all pass.
- [ ] `python main.py --algo csp`, `ga` and `hc` run on the demo house.
- [ ] `results/runs.csv`, `results/ablation.csv`, `results/summary.csv` and the five figures are in the repo.
- [ ] N9 final regression results are posted in the PR.
- [ ] No `.venv/`, `__pycache__/`, smoke results, passwords or keys in the repo.
- [ ] [SRS](docs/SRS.md) and [TASK_ORDER](docs/TASK_ORDER.md) match what was built.

### Who approves the final release

**All three other members (Zoha, Noor and Aisha) must approve the release PR.** Then Ali merges it and tags the release:

```bash
# Ali, after all three approvals and "Merge pull request" -> "Create a merge commit" on GitHub
git switch main
git pull
git tag -a v1.0 -m "Final submission"
git push origin v1.0
```

If a bug is found after the release: fix it on your feature branch → PR into `dev` → review → Ali makes a new release PR → tag `v1.1`.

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
| GitHub refuses my push to `main` or `dev` | Good, the protection works. Push to your feature branch and open a PR. |
| I committed on `dev` by mistake (**not pushed yet**) | `git switch -c feature/<name>-<module>` (your commits move to the new branch), then `git switch dev` and `git reset --hard origin/dev` (puts your local `dev` back). |
| I want to undo my last commit (**not pushed yet**) | `git reset --soft HEAD~1` (your changes stay in the files). |
| I want to throw away my changes to one file | `git restore <file>` |
| I pushed something to the wrong branch | Stop and tell Ali. Do not try to rewrite history yourself. |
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
| Create a new branch from the current one | `git switch -c feature/<name>-<module>` |
| Download the newest changes | `git pull` |
| Bring `dev` into your branch | `git merge dev` |
| Stage a file | `git add <file>` |
| Save a snapshot | `git commit -m "TASK-ID: message"` |
| Upload a new branch | `git push -u origin <branch>` |
| Upload your commits | `git push` |
| Create a PR into `dev` (CLI) | `gh pr create --base dev` |
| Run all tests | `python -m pytest` |
| Undo uncommitted changes in a file | `git restore <file>` |
| See recent commits | `git log --oneline -10` |

## Using the VS Code buttons instead of commands

The **Source Control** icon (left sidebar, third icon) can do the same things:

- **Stage** changes: click `+` next to a file
- **Commit**: type a message, click **Commit**
- **Push / Pull**: click **Sync Changes** or the `...` menu
- **Switch branch**: click the branch name at the bottom-left

The terminal commands above are clearer and work the same for everyone, so use them when something goes wrong. Pull Requests and reviews are always done on the GitHub website (or with `gh`).
