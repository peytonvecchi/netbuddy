# 2026-11-14 - Rename netaudit to netbuddy
## Objective:
Rename `netaudit` to `netbuddy` and update the project to match.

## Progress:
- Renamed the project from `netaudit` to `netbuddy`.
- Fixed the errors caused by the rename.
- Rebuilt the virtual environment and installed the `netbuddy` package.
- Verified that `netbuddy` works and that no file contents still reference `netaudit`.
  - Ran `grep -r netaudit . --exclude-dir=.venv --exclude-dir=.git` for verification.
- Configs updated: `pyproject.toml` (project name and entry point).

## Learned:

### Concepts:
- Does `pip install -e ".[dev]"` work without a `src/netbuddy/` directory?
  - Yes. `pip install -e` doesn't require `src/`. It requires that the build backend can find your package.
  - Hatchling builds its search path from the project `name`, and checks a few default places, including `src/<name>/` and `<name>/` at the project root.
- What does `__init__.py` do?
  - It marks a folder as a regular package. Its presence tells Python "this folder is importable, so treat `netbuddy` as a package."

### Commands:
- `which pip`
  - `which` is a command that searches for another command and prints where it lives. It reads the `PATH` variable and doesn't run the thing it finds.
  - `pip` is the argument: the name of the command to look up.
- `python3 -m venv .venv`
  - `python3` runs the Python interpreter.
  - `-m` means "run a module as a program." Python looks up the module by name instead of running a file you point to.
    - Without `-m`, you give a path, and Python runs that exact file.
    - With `-m`, Python searches its import path (`sys.path`) by name, the way `import` does.
    - `-m` matters for tools that aren't a file in your folder. `venv` and `pip` live inside Python's installation or a virtual environment, so you don't know their file paths. You just name them, and Python finds them.
  - `venv` is the module, part of Python's standard library. It builds virtual environments.
  - `.venv` is the folder to create. The leading dot makes it a hidden folder on Linux.
- `pip install -e ".[dev]"`
  - `pip` is Python's package installer.
  - `install` is the pip subcommand for installing something.
  - `-e` is short for editable. Instead of copying your code into `site-packages`, pip writes a `.pth` link pointing at `src/`, so edits take effect immediately.
  - `.` is the current folder. It means "install the project I'm standing in," and pip reads `pyproject.toml` there. That's why you run it from the project root.
  - `[dev]` selects the optional dependency group named `dev` in `pyproject.toml`. Without it, only the runtime dependencies are installed.
  - The quotes around `".[dev]"` stop shells like zsh from reading the square brackets as a pattern.
  - Put together: install the project in this folder as an editable link, plus its developer tools.
- `grep -r netaudit . --exclude-dir=.venv --exclude-dir=.git`
  - `grep` searches text for a pattern and prints the matching lines.
  - `-r` means recursive: search every file in every subfolder.
  - `netaudit` is the pattern to look for.
  - `.` is where to search: the current folder.
  - `--exclude-dir=.venv` skips the virtual environment, which holds lots of generated files.
  - `--exclude-dir=.git` skips Git's internal folder.

## Troubleshooting:
- Symptom: Running `netbuddy backup` returned `netbuddy: command not found`.
- Cause: Renaming the project folder broke the virtual environment. Its `activate` script still held the old `netaudit` path, so `$VIRTUAL_ENV` pointed to a folder that no longer existed, the shell fell back to the system `pip`, and no `netbuddy` command had been installed. A second cause appeared during the reinstall: `[project] name` in `pyproject.toml` still said `netaudit`.
- Fix:
  1. I asked AI whether uninstalling `netaudit` and installing `netbuddy` with pip would fix the issue. AI said yes.
  2. I ran `pip uninstall netaudit` and got `error: externally-managed-environment`.
  3. AI said the `pip` in that command was my system `pip`, not my virtual environment's `pip`.
     - I ran `which pip` to confirm. It returned `/usr/bin/pip`, my system `pip`.
  4. I had activated my virtual environment with `source .venv/bin/activate`, so I asked AI how this could happen. It said an active prompt doesn't prove the venv works.
     - AI told me to run `echo $VIRTUAL_ENV` and `pwd` with the venv active, from my `netbuddy` project folder.
     - `$VIRTUAL_ENV` was still set to `/Workspace/code/netaudit/.venv`, which no longer exists because I renamed the project folder.
     - `pwd` printed `/Workspace/code/netbuddy`.
     - This confirmed that `$VIRTUAL_ENV` pointed to a path that no longer existed.
  5. AI said to rebuild the virtual environment. It's disposable, since everything in it comes from `pyproject.toml`.
  6. I ran `deactivate`, `rm -rf .venv`, `python3 -m venv .venv`, and `source .venv/bin/activate`.
  7. I ran `which pip`, and it now points to `/Workspace/code/netbuddy/.venv/bin/pip`.
  8. Since the old `netaudit` virtual environment was destroyed, I no longer needed to run `pip uninstall netaudit`.
  9. I ran `pip install -e ".[dev]"`. The rebuilt `.venv` was empty, and this command reads `pyproject.toml`, installs the dependencies, links `src/netbuddy/`, and generates the `netbuddy` command.
  10. The install failed with `error: subprocess-exited-with-error`, and `Preparing editable metadata (pyproject.toml) did not run successfully`.
  11. I opened `pyproject.toml` and saw that `[project] name` was still `netaudit` instead of `netbuddy`.
  12. After changing it to `netbuddy`, the install worked. Hatchling builds its search path from `name`, so `netaudit` made it look for `src/netaudit/`, which no longer existed.
- Verified: `netbuddy backup` → prints `backup: not implemented yet`, which is the intended behavior

## Next Objective:
Pick up where `netaudit` left off