# Git Team Guide for Load-Shedding Scheduler

This guide explains how our group of four works together on one repo without breaking each other's code.

## How it works

- `main` is the final, working version. **Nobody writes code on `main`.** It is updated only at the end, when the whole team agrees the project is finished.
- `dev` is the shared version where everyone's work comes together. **Nobody writes code on `dev` either.** You only merge into it.
- Each person has their own branch (a personal copy of the code to work on):

| Person | Branch |
|--------|--------|
| Zoha Sohail | `zoha` |
| Noor Fatima | `noor` |
| Ali Zafar Awan | `ali` |
| Aisha Atif | `aisha` |

- You work on your branch, then merge your finished work into `dev`. Others then pull it into their own branches.

```
main         ──●───────────────────────────────●──▶   (only at the end)
                \                             /
dev              ●────────●────────●─────────●──▶
                  \      /  \      /
your branch        ●──●──●    ●──●─●
```

What to build is in the [SRS](SRS.md). Who does what, and in which order, is in [TASK_ORDER.md](TASK_ORDER.md).

---

## One-time setup

### 1. Install the tools
- [Git](https://git-scm.com/downloads)
- [VS Code](https://code.visualstudio.com/) with the **Python** extension
- [Python 3.11 or newer](https://www.python.org/downloads/) (all four of us use the same version)

### 2. Tell Git who you are
Open a terminal and run:

```bash
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
```

Use the same email as your GitHub account.

### 3. Clone the repo
Pick a folder where you keep projects, then:

```bash
git clone https://github.com/ali-zafar-awan/Load-Shedding-Scheduler.git
cd Load-Shedding-Scheduler
```

GitHub may ask you to sign in the first time.

### 4. Install the Python libraries

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Run `source .venv/bin/activate` again every time you open a new terminal.

### 5. Open it in VS Code

```bash
code .
```

Or: VS Code → **File → Open Folder** → select the cloned folder.

Open the built-in terminal with **Ctrl + `** (backtick). Run all commands below there.

### 6. Switch to your own branch

```bash
git fetch
git switch <your-branch>           # use YOUR branch name: zoha, noor, ali or aisha
git branch                # the * shows the branch you are on
```

VS Code also shows the current branch in the **bottom-left corner**. Always check it before you start coding.

---

## Daily workflow

In the commands below, replace `<your-branch>` with **your own** branch name (`zoha`, `noor`, `ali` or `aisha`).

### Step 1: Before you start work, get the latest code

```bash
git status                # should say "nothing to commit, working tree clean"
git switch dev
git pull                  # download the newest dev
git switch <your-branch>  # back to your branch
git merge dev             # bring everyone's latest work into your branch
```

### Step 2: Do your work

Do your task from [TASK_ORDER.md](TASK_ORDER.md) on your branch. Run the tests:

```bash
python -m pytest
```

### Step 3: Save your work (commit) and upload it (push)

```bash
git add .
git commit -m "Z3: expand fridge into 12 tasks"
git push
```

> The first time, Git may ask you to use `git push -u origin <your-branch>`. Run exactly what it suggests.

Start every commit message with your task ID (`Z3`, `N2`, `A4`, `S1`...). Commit often (every small finished piece), not once at the end of the day.

### Step 4: When your task is finished, update your icon, then update from dev

First, mark your task as done. Open `docs/TASK_ORDER.md`, find your task's row in Section 1 and change `⬜` to `✅` (for example `⬜ Z3` → `✅ Z3`). Change **only your own task's row**. Then commit it:

```bash
git add docs/TASK_ORDER.md
git commit -m "Z3: mark Z3 done in TASK_ORDER"
```

Someone else may have merged into `dev` while you worked, so update from `dev` again:

```bash
git switch dev
git pull
git switch <your-branch>
git merge dev
python -m pytest          # make sure everything still works
git push
```

If Git reports a **conflict**, see the section below before continuing.

### Step 5: Merge your work into dev

```bash
git switch dev
git pull                  # once more, in case dev changed in the last minutes
git merge <your-branch>
git push
git switch <your-branch>  # go back to your branch
```

> Tell the group chat before you do this. **Only one person merges into `dev` at a time.**

### Step 6: Tell the others

Post in the group chat, for example: "Z3 is in dev." Anyone waiting for your task (see [TASK_ORDER.md](TASK_ORDER.md)) starts their next task with **Step 1** so they receive your work.

---

## Fixing a merge conflict

A conflict happens when two people changed the same lines of the same file. Git stops and asks you to decide.

1. Run `git status`. Files marked `both modified` have conflicts.
2. Open the file in VS Code. You'll see:

```
<<<<<<< HEAD
your version of the code
=======
the other person's version
>>>>>>> dev
```

3. VS Code shows buttons above it: **Accept Current**, **Accept Incoming**, **Accept Both**. Choose the correct result (or edit by hand), and make sure no `<<<<<<<`, `=======`, `>>>>>>>` lines remain.
4. Save the file, then:

```bash
git add .
git commit -m "Resolve merge conflict with dev"
```

5. Run `python -m pytest` to confirm everything works before you push.

If you're unsure which version is correct, **ask the teammate who wrote the other part** instead of guessing.

**Conflict in `docs/TASK_ORDER.md`?** This is normal when two people update icons on rows next to each other (for example Z1 and Z2). Keep **both** changes: your icon and the other person's icon. In VS Code, edit by hand so that each row has its newest icon. Never put back a `⬜` that someone else changed to `✅`.

---

## Rules

1. **Never code on `main` or `dev`.** Use `dev` only to `pull` and `merge`. Don't touch `main`.
2. **Check your branch** (bottom-left of VS Code, or `git branch`) before editing.
3. **Run `git status` before every `git switch`.** Uncommitted changes can block the switch or follow you to the wrong branch.
4. **Pull from `dev` before you start and before you merge.**
5. **Never push code that doesn't run.** `python -m pytest` must pass.
6. **Edit only your own files.** Two people editing the same file causes most conflicts. The owner of each file is in [SRS §9.3](SRS.md#93-project-folder-structure). **Exception:** everyone edits `docs/TASK_ORDER.md`, but only the icons of their own tasks (Step 4).
7. **Ask in the group chat before changing a shared name** (data classes, function names, CSV columns in [SRS §11.1](SRS.md#111-interfaces-to-agree-on-day-1)). Other people's code depends on them.
8. **Don't commit** `.venv/`, `__pycache__/`, test output or passwords.
9. **Write clear commit messages** with your task ID: "A3: add MRV", not "update" or "fix".

---

## Quick command reference

| What you want | Command |
|---------------|---------|
| Download the repo | `git clone https://github.com/ali-zafar-awan/Load-Shedding-Scheduler.git` |
| See which branch you're on | `git branch` |
| See what changed | `git status` |
| Get remote branch list | `git fetch` |
| Switch branch | `git switch <branch>` |
| Download newest changes | `git pull` |
| Bring `dev` into your branch | `git merge dev` |
| Stage all changes | `git add .` |
| Save a snapshot | `git commit -m "Z3: message"` |
| Upload your commits | `git push` |
| Merge your branch into current branch | `git merge <branch>` |
| Run all tests | `python -m pytest` |
| Undo uncommitted changes in a file | `git restore <file>` |

## Using the VS Code buttons instead of commands

The **Source Control** icon (left sidebar, third icon) can do the same things:

- **Stage** changes: click `+` next to a file
- **Commit**: type a message, click **Commit**
- **Push / Pull**: click **Sync Changes** or the `...` menu
- **Switch branch**: click the branch name at the bottom-left

The terminal commands above are clearer and work the same for everyone, so use them when something goes wrong.
