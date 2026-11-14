# 2026-11-14
## Objective: Iterate on netbuddy


## Progress:
-  

## Learned:

### Concepts:
- Q: Would `pip install -e` command work even without structuring my project with a `src/netbuddy` directory
  - A: [ANSWER HERE]

### Code:
1. `which pip`
  - `which` A command that searches for another command and prints where it lives. It reads the `PATH` variable and doesn't run the thing it finds
  - `pip` The argument: the name of the command to look up
2.  `python3 -m venv .venv`
  - `python3` Runs the Python interpreter
  - `-m` Means "run a module as a program". Python looks up the module by name and runs it, instead of running a file you point to
     - Without `-m`: you give a path, and Python runs that exact file.
     - With `-m`: Python searches its import path (`sys.path`) by name, the way `import` does.
     - `-m` Matters for tools that aren't a file in your folder. `venv` and `pip` live inside Python's installation or a virtual environment, so you don't know their file paths. You just name them, and Python finds them.
  - `venv` is the module, part of Python's standard library. It builds the virtual environments.
  - `.venv` The argument to venv: the folder to create. The leading dot makes it a hidden folder on Linux
3. `pip install -e ".[dev]"` 
  - `pip` Python's package installer
  - `install` The pip subcommand for installing something
  - `-e` Short for editable. Instead of copying your code into `site-packages`, pip writes a `.pth` link pointing at `src/`, so edits take effect immediately
  - `.` The current folder. It means "install the project I'm standing in", and pip reads `pyproject.toml` there. That's why you run it from the root of the project.
  - `[dev]` Selects the optional dependency group named `dev` in `pyproject.toml`. Without it, we would only install the runtime dependencies
  - The quotes around `".[dev]"`. Shells like zsh read square brackets as a pattern, so the quotes pass the text to pip unchanged.
  - **Put together:** install the project in this folder as an editable link, plus its developer tools

## Troubleshooting:
- Symptom: running `netaudit backup` returns `netaudit: command not found`
- Cause: I updated pyproject.toml to use the command `netbuddy` instead of `netaudit`
- Resolution Steps:
  1. I asked AI if uninstalling `netaudit` and installing `netbuddy` with pip would fix the issue. AI said yes
  2. I ran `pip uninstall netaudit` and got another error: `error: externally-managed-environment`
  3. I asked AI about this error and it said that the `pip` in `pip uninstall netaudit` was referencing my system `pip` and not my virtual environment `pip`
     - I ran `which pip` to confirm if `pip uninstall netaudit` was referencing my system `pip`
     - `which pip` returned `/usr/bin/pip`, which is my system pip
  4. I asked AI how this could be the case, since activated my virtual environment with `source .venv/bin/activate` and it said an active prompt doesn't prove the venv is working
     - AI told me to run `echo $VIRTUAL_ENV` and `pwd` while my virtual environment was active and while I was in my netbuddy project folder
     - I ran `echo $VIRTUAL_ENV` and found that `$VIRTUAL_ENV` was still pointed to `/Workspace/code/netaudit/.venv`, which does not exist since I renamed `netaudit` to `netbuddy`
     - I ran `pwd` and it printed my current path `/Workspace/code/netbuddy`
     - I confirmed with AI that my `$VIRTUAL_ENV` variable was pointing to a path that no longer existed
  5. AI then said to rebuild the virtual environment (it's disposable, since everything in it comes from my `pyproject.toml` file)
  6. AI gave me the following code to run to rebuild the virtual environment
     ```
     deactivate
     rm -rf .venv
     python3 -m venv .venv
     source .venv/bin/activate
     which pip
     ```
  7. I ran the commands and then ran `which pip` to prove the `pip` I'm using now points to `Workspace/code/netbuddy/.venv/bin/pip`. It does.
  8. Since the old `netaudit` virtual environment was destroyed, I no longer need to run `pip uninstall netaudit`.
  9. I can run `pip install -e ".[dev]"` to install my `netbuddy` Python package.
     - We are running this command because the rebuilt `.venv` is empty. This command reads the renamed `pyproject.toml`, installs the dependencies, links `src/netbuddy/`, and generates the new `netbuddy` command. 
- Verified:

## Next Objective: