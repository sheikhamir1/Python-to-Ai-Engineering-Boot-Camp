# 📦 The Ultimate Guide to Git Stash

## 🤔 What is Git Stash? Why Use It?

Sometimes you are in the middle of working on a feature, and suddenly you need to quickly switch tasks or fix an urgent bug. The problem? You're not ready to commit your half-finished work, but Git won't let you switch branches with uncommitted changes.

`git stash` is your lifesaver. It lets you safely save your uncommitted changes and returns you to a clean working directory. You can then switch branches, fix the bug, and come back to restore your stashed changes later!

### 🎯 Common Use Cases

- 🔀 **Switch branches safely:** Save your work-in-progress before jumping to another branch.
- 🚑 **Handle emergencies:** Stash your work to fix an urgent bug in production, then restore your unfinished feature.
- 🛡️ **Keep your WIP safe:** Avoid making messy, half-baked commits just to save your progress.

---

## ⚡ Key Commands Cheat Sheet

| Command                   | Description                                        |
| ------------------------- | -------------------------------------------------- |
| `git stash`               | Stash your current changes                         |
| `git stash push -m "msg"` | Stash your changes with a descriptive message      |
| `git stash list`          | List all saved stashes                             |
| `git stash show`          | Show a summary of changes in the latest stash      |
| `git stash apply`         | Apply the latest stash (keeps it in the list)      |
| `git stash pop`           | Apply the latest stash AND remove it from the list |
| `git stash branch <name>` | Create a new branch directly from a stash          |

---

## 🛠️ Working with Stashes

### 📥 Stash Your Changes

To save your current changes (both staged and unstaged tracked files) and clean your working directory, simply run:

```bash
git stash

```

_Output:_

```text
Saved working directory and index state WIP on main: 1234567 Add new feature

```

> **Note:** By default, untracked files (new files you haven't `git add`ed yet) are **not** stashed. To stash everything, including untracked files, use `git stash -u` (or `--include-untracked`).

### 📝 Stash with a Message

If you use stash frequently, it's easy to forget what you saved. Always add a message!

```bash
git stash push -m "WIP: homepage redesign"

```

---

---

## 🥞 Understanding the "Stash Stack"

Each time you run `git stash`, your changes are saved on top of a **stack** (like a stack of plates). The most recent stash is always on top. You can interact with the top stash, or pick a specific one from the pile.

### 🔍 List All Stashes

See everything you have saved in your stack:

```bash
git stash list

```

_Output:_

```text
stash@{0}: On main: WIP: homepage redesign
stash@{1}: WIP on main: 1234567 Add new feature

```

### 👁️ Show Stash Details

To see a summary of what files were changed in the latest stash (`stash@{0}`):

```bash
git stash show

```

To see the **exact lines** of code that changed (the full diff):

```bash
git stash show -p

```

---

## ♻️ Restoring Your Work

When you are ready to continue working, you have a few ways to bring your code back.

### 1. Pop the Stash (Apply + Delete)

This is the most common command. It restores your most recent stashed changes and immediately removes that stash from the stack.

```bash
git stash pop

```

### 2. Apply the Stash (Apply and Keep)

If you want to apply the changes but keep the stash in your stack (useful if you want to apply the same changes to multiple branches), use `apply`:

```bash
git stash apply

```

### 3. Apply a Specific Stash

If you want an older stash from your stack, you can target it by its index number:

```bash
git stash apply stash@{1}

```

---

## 🗑️ Cleaning Up

### Drop a Specific Stash

Delete a specific stash from your list when you no longer need it:

```bash
git stash drop stash@{0}

```

### Clear All Stashes ⚠️

Delete **all** your stashes at once. _Be careful! This cannot be easily undone!_

```bash
git stash clear

```

---

## 🌿 Branch from a Stash

Sometimes you stash some work, and later realize it's turning into a massive feature that deserves its own branch. You can create a new branch and apply a stash to it simultaneously:

```bash
git stash branch new-feature stash@{0}

```

_This command creates the `new-feature` branch, checks it out, applies `stash@{0}`, and then drops the stash._

---

## 🌟 Best Practices for Stashing

- ✅ **Be Descriptive:** Always use clear messages (`git stash push -m "WIP: feature name"`) so you know what is in your stack.
- ✅ **Keep it Temporary:** Don't use stashes as long-term storage. Commit your work when possible!
- ✅ **Clean up:** Check your `git stash list` regularly and drop or clear old stashes you no longer need.

---

## 🚑 Troubleshooting

| Issue                                   | Solution                                                                                                                                  |
| --------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| ❌ **Lost your changes?**               | Try running `git stash list` to find it, then use `git stash apply stash@{n}` to recover your work.                                       |
| ❌ **Stash didn't apply cleanly?**      | You likely have **merge conflicts**. Git will mark the conflicts in your files. You must resolve them manually, just like a branch merge. |
| ❌ **Untracked files are missing?**     | Standard `git stash` ignores untracked files. Next time, remember to use `git stash -u` to include them!                                  |
| ❌ **Accidentally cleared everything?** | Unfortunately, `git stash clear` is permanent and very difficult to recover. Always double-check before running it!                       |
