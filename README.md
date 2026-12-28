# VinGrade

A web app for courses where several graders mark the same student presentation. Graders mark independently, and the instructor gives each group one final mark with feedback.

COMP5320 Advanced Software Engineering, team project, Track A.

## Start here

1. Accept the GitHub invitation, then clone the repository:
   ```bash
   git clone https://github.com/phnam05/vingrade.git
   cd vingrade
   ```
2. Read [the project guide](docs/project-guide.md): deadlines, roles and rules.
3. Open your task in [tasks/](tasks/README.md).
4. Open this folder in your AI coding agent and say:
   > Read AGENTS.md, then tasks/<your task file>. Explain the task to me in simple words and show me your plan. Don't change anything until I approve it.

## How a task goes from start to finish

```bash
git switch main
git pull
git switch -c <branch name from your task>
# work in small steps, and commit after each one
git add <files>
git commit -m "Say what changed"
git push -u origin <branch name>
```

Then open a pull request on GitHub, paste in your check results, and ask the reviewer named in the task. **Never push to `main`.** Merge only after the reviewer approves.

## Running the app

There is no code yet. Task 03 adds the project skeleton and its commands.
