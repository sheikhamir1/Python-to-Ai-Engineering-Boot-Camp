# 🌟 Git Best Practices

> _Good Git habits make it easier for your team (and your future self) to understand and build on your work._

---

## 📝 Commit Often

Make small, frequent commits to capture your progress. This makes it easier to track changes and find bugs.

**Example:**

```bash
git add .
git commit -m "Add user authentication logic"
```

---

## 💬 Write Clear Commit Messages

Use descriptive messages that explain _why_ a change was made, not just _what_ changed. Good commit messages help you and your team understand the history of the project.

- **Be specific:** Say what and why, not just "Update" or "Fix".
- **Use the imperative mood:** Phrase it as a command. For example, _"Add login validation"_ instead of _"Added login validation"_.

**Example:**

```bash
git commit -m "Fix bug in user login validation"

```

---

## 🌿 Use Branches

Create branches for features, fixes, and experiments to keep your main branch stable. This way, you can work on new ideas without affecting the main codebase.

- **Why?** Branches let you test and develop independently, making collaboration safer.
- **Name branches clearly:** Use descriptive prefixes like `feature/login-form` or `bugfix/user-auth`.

**Example:**

```bash
git checkout -b feature/login-form

```

---

## 🔄 Pull Before You Push

Always pull before pushing. This updates your local branch with changes from others, helps you avoid conflicts, and ensures your push will succeed.

- **Why?** If someone else has pushed changes since your last pull, your push may be rejected or cause conflicts. Pulling first lets you fix any issues locally.

**Example:**

```bash
git pull origin main
git push origin main

```

---

## 👀 Review Changes Before Committing

Use status and diff commands to review your changes before you commit. This helps you catch mistakes early.

**Example:**

```bash
git status
git diff

```

---

## 🗜️ Keep Repositories Small

Avoid adding large files or unnecessary dependencies. This keeps your repository fast and easy to clone.

> **💡 Tip:** For large files (like videos, compiled binaries, or datasets), use **Git LFS** (Large File Storage) instead of adding them directly to your standard repository.

---

## 🙈 Use `.gitignore`

Exclude files that shouldn't be tracked (like build artifacts, log files, or secrets) by adding them to a `.gitignore` file.

> **⚠️ Note:** `.gitignore` only prevents _new_ files from being tracked. Files already tracked by Git will remain in the repository until you remove them with `git rm --cached <file>`.

**Example:**

```gitignore
# Dependencies
node_modules/

# Log files
*.log

# Environment variables and secrets
.env

```

---

## 🏷️ Tag Releases

Use tags to mark release points (like `v1.0`) so you can easily find and reference important versions. This helps you keep track of your project's history and make it easier to roll back to previous versions if needed.

**Example:**

```bash
git tag v1.0
git push origin v1.0

```
