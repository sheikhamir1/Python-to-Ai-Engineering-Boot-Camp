# the complete Git Command Cheat Sheet.

### ⚙️ Initial Setup & Configuration

| Command                                        | Description                                                                         |
| ---------------------------------------------- | ----------------------------------------------------------------------------------- |
| `git --version`                                | Check the installed Git version and verify it works.                                |
| `git init`                                     | Initialize a brand new Git repository.                                              |
| `git config --global user.name "Name"`         | Set your global Git username.                                                       |
| `git config --global user.email "Email"`       | Set your global Git email address.                                                  |
| `git config --list`                            | List all current Git configurations.                                                |
| `git config --system` / `--global` / `--local` | Target settings for all users on the system, the current user, or the current repo. |
| `git config --show-origin --list`              | List configurations alongside the exact file they are coming from.                  |
| `git config --show-origin --get-all <setting>` | See all active values for a specific setting and where they originate.              |
| `git config --local --unset <setting>`         | Remove a specific local configuration override.                                     |
| `git config --global core.autocrlf true`       | Set Git to handle Windows line endings (CRLF).                                      |
| `git config --global core.autocrlf input`      | Set Git to handle Unix/macOS line endings (LF).                                     |
| `git config alias.<shortcut> <cmd>`            | Create a custom shortcut (e.g., `git config alias.st status`).                      |
| `man git-config`                               | Open the manual to see all possible config options.                                 |
| `git --no-pager config --list`                 | Run a command once without opening the pager.                                       |
| `git config --global pager.config false`       | Permanently disable the pager specifically for config outputs.                      |
| `q`                                            | Press this key to exit the Git pager (e.g., when stuck in a list).                  |

---

### 🌐 Remote & Cloning

| Command                       | Description                                          |
| ----------------------------- | ---------------------------------------------------- |
| `git clone <url>`             | Clone an existing remote repository to your machine. |
| `git remote add <name> <url>` | Connect a local repo to a remote server.             |

---

### 📥 Syncing (Fetch, Pull, Push)

| Command                             | Description                                                                           |
| ----------------------------------- | ------------------------------------------------------------------------------------- |
| `git fetch origin main`             | Download changes from the remote without merging them into your local files.          |
| `git pull` / `git pull origin main` | Fetch changes and immediately merge them into your current branch.                    |
| `git pull --rebase`                 | Fetch changes and rebase your current branch on top of them.                          |
| `git push`                          | Push the current branch to its tracked remote branch.                                 |
| `git push origin main`              | Push the `main` branch to the `origin` remote.                                        |
| `git push -u origin <name>`         | Push a new branch for the first time and set it to track the remote branch.           |
| `git push --force-with-lease`       | A safer version of force-pushing that prevents accidentally overwriting others' work. |

---

### 📝 Staging & File Management

| Command                       | Description                                                                  |
| ----------------------------- | ---------------------------------------------------------------------------- |
| `git status`                  | See what is currently staged, modified, or untracked.                        |
| `git add <file>`              | Stage a specific file for the next commit.                                   |
| `git add .`                   | Stage all untracked files and unstaged changes in the current directory.     |
| `git add --all` (or `-A`)     | Stage all current changes in the repository.                                 |
| `git add -p`                  | Choose specific parts (chunks) of a file to stage interactively.             |
| `git mv <old> <new>`          | Move or rename a file (and stage the change).                                |
| `git rm <file>`               | Delete a file (and stage the deletion).                                      |
| `git rm --cached <file>`      | Tell Git to stop tracking a file _without_ deleting it from your hard drive. |
| `git restore --staged <file>` | Unstage a file (remove it from the staging area).                            |
| `git reset <file>`            | Unstage a single file.                                                       |
| `git reset`                   | Unstage everything.                                                          |

---

### 💾 Committing

| Command                                 | Description                                                                   |
| --------------------------------------- | ----------------------------------------------------------------------------- |
| `git commit`                            | Make a commit (opens your default text editor to write the message).          |
| `git commit -m "message"`               | Commit staged changes with a descriptive message.                             |
| `git commit -a -m "message"`            | Automatically stage all tracked files and commit them.                        |
| `git commit --allow-empty -m "message"` | Create an empty commit (often used to start a project).                       |
| `git commit --amend`                    | Change the message of your last commit, or add files you forgot to include.   |
| `git commit --amend --no-edit`          | Quickly add staged changes to the very last commit and keep the same message. |
| `git commit --no-edit`                  | Use the previous commit message without opening a text editor.                |

---

### 🌿 Branching & Merging

| Command                                     | Description                                                                        |
| ------------------------------------------- | ---------------------------------------------------------------------------------- |
| `git branch`                                | List all your local branches.                                                      |
| `git branch --sort=-committerdate`          | List branches ordered by the most recent commits.                                  |
| `git switch <name>` / `git checkout <name>` | Switch to an existing branch.                                                      |
| `git switch -c <name>` / `git checkout -b`  | Create a new branch and switch to it immediately.                                  |
| `git branch -m master main`                 | Rename an existing `master` branch to `main`.                                      |
| `git branch -m main`                        | Rename your _currently active_ branch to `main`.                                   |
| `git branch -d <name>`                      | Delete a branch safely.                                                            |
| `git branch -D <name>`                      | Force delete a branch (even if unmerged).                                          |
| `git merge <branch>`                        | Merge another branch into your current active branch.                              |
| `git merge --squash <branch>`               | Combine all changes from a branch into a single uncommitted change on your branch. |
| `git rebase <branch>`                       | Replay your current branch's commits on top of another branch.                     |
| `git cherry-pick <commit>`                  | Copy one specific commit from anywhere and apply it to your current branch.        |

---

### 📦 Stashing (Temporary Saves)

| Command                     | Description                                                                           |
| --------------------------- | ------------------------------------------------------------------------------------- |
| `git stash`                 | Save current changes (staged/unstaged tracked files) and clean the working directory. |
| `git stash push -m "msg"`   | Save changes with a descriptive message.                                              |
| `git stash -u`              | Stash untracked files (new files) along with tracked files.                           |
| `git stash list`            | See a list of all saved stashes.                                                      |
| `git stash show`            | View a summary of files changed in the latest stash.                                  |
| `git stash show -p`         | View the full diff (exact lines of code changed) in the latest stash.                 |
| `git stash apply`           | Restore latest stashed changes, but **keep** the stash in the stack.                  |
| `git stash apply stash@{n}` | Restore a specific stash from your list.                                              |
| `git stash pop`             | Restore the latest stash and **remove** it from the stack.                            |
| `git stash branch <name>`   | Create a new branch and apply a stash directly to it.                                 |
| `git stash drop stash@{n}`  | Delete a specific stash from your stack.                                              |
| `git stash clear`           | Delete **all** stashes at once (**Permanent action**).                                |

---

### 🏷️ Tag Management

| Command                                  | Description                                                                            |
| ---------------------------------------- | -------------------------------------------------------------------------------------- |
| `git tag`                                | List all existing tags in your repository.                                             |
| `git tag <tagname>`                      | Create a **lightweight tag** (a simple, temporary bookmark that points to a commit).   |
| `git tag -a <tagname> -m "message"`      | Create an **annotated tag** (saves as a full object with name, date, and message).     |
| `git tag <tagname> <commit-hash>`        | Tag a **specific older commit** by providing its hash.                                 |
| `git show <tagname>`                     | Show detailed information about a specific tag (creator, date, message, and commit).   |
| `git push origin <tagname>`              | Explicitly push a single, specific tag to the remote repository.                       |
| `git push --tags`                        | Explicitly push all local tags to the remote repository at once.                       |
| `git tag -d <tagname>`                   | Delete a tag locally.                                                                  |
| `git push origin --delete tag <tagname>` | Delete a tag from the remote repository.                                               |
| `git tag -f <tagname> <new-hash>`        | Force an existing tag to move to a new commit locally (useful for mistakes).           |
| `git push --force origin <tagname>`      | Force-push to overwrite an existing remote tag **(Warning: Overwrites for everyone)**. |

---

### 🔍 Diffs (Viewing Changes)

| Command                      | Description                                                         |
| ---------------------------- | ------------------------------------------------------------------- |
| `git diff`                   | View unstaged changes in your working directory.                    |
| `git diff --staged`          | View just the staged changes (what will be committed).              |
| `git diff HEAD`              | View all changes (staged and unstaged) compared to the last commit. |
| `git diff <commit> <commit>` | Compare two specific commits.                                       |
| `git diff <commit> <file>`   | See how a specific file has changed since a specific commit.        |
| `git show <commit>`          | Show the diff between a specific commit and its parent.             |
| `git diff <commit> --stat`   | Show a brief summary/stats of changes instead of the full diff.     |

---

### 🕰️ History & Archaeology

| Command                    | Description                                                        |
| -------------------------- | ------------------------------------------------------------------ |
| `git log`                  | View the repository's commit history.                              |
| `git log --oneline`        | View a compact, one-line-per-commit history.                       |
| `git log --graph <branch>` | View history with a text-based graph of branches and merges.       |
| `git log <file>`           | Show every commit that modified a specific file.                   |
| `git log --follow <file>`  | Show file history, including its history before it was renamed.    |
| `git log -G <text>`        | Find every commit that added or removed a specific string of text. |
| `git blame <file>`         | See who last changed each individual line of a file.               |

---

### 🗑️ Discarding Changes & Rewriting History

| Command                                      | Description                                                                                     |
| -------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `git restore <file>` / `git checkout <file>` | Delete unstaged changes to a single file.                                                       |
| `git restore --staged --worktree <file>`     | Delete all staged and unstaged changes to a single file.                                        |
| `git restore <file> --source <commit>`       | Restore an older version of a file from a specific commit.                                      |
| `git clean`                                  | Delete untracked files from your working directory.                                             |
| `git reset HEAD^`                            | "Undo" the most recent commit, keeping your files exactly as they are in the working directory. |
| `git reset --hard`                           | Delete **all** staged and unstaged changes entirely.                                            |
| `git reset --hard <commit>`                  | Hard reset your branch back to a specific commit ID.                                            |
| `git rebase -i HEAD~6`                       | Open an interactive rebase for the last 6 commits (allows squashing/combining).                 |
| `git reflog <branchname>`                    | View the local history of branch updates (crucial for finding lost commits).                    |
