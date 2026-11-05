# netaudit: Learning Notes

## Project

`netaudit`: a network config backup and compliance checker, built as a Python package (not a script). Lab: Cisco IOU devices in GNS3.

## Vocabulary

| Term | Meaning |
|---|---|
| **Module** | A single `.py` file. |
| **Package** | A folder of modules with an `__init__.py`. |
| **Virtual environment** | A private Python plus its own packages, isolated per project. |
| **Entry point** | A command that runs a specific object in your package. |
| **Stub** | A placeholder function that doesn't do real work yet. |
| **Editable install** | An install that links to your source instead of copying it. |
| **Decorator** | A `@something` line above a function that registers or modifies it. |
| **TOML** | A plain-text config format. |

## What we did

### 1. Environment

```bash
mkdir netaudit && cd netaudit
git init
python3 -m venv .venv
source .venv/bin/activate
echo ".venv/" > .gitignore
git status
```

- `&&` runs the second command only if the first succeeded.
- `activate` changes `PATH` so `python` and `pip` point inside `.venv`.
- `.venv/` is gitignored because it's regenerable.

### 2. Folders

```bash
mkdir -p src/netaudit tests docs
touch src/netaudit/__init__.py
```

- Project root `netaudit/` vs. package `src/netaudit/`: same name, different roles.
- `tests/` and `docs/` sit beside `src/` so they aren't shipped, and tests must `import netaudit` like a real user.
- `__init__.py` marks the folder as a package.

### 3. `pyproject.toml` (project root)

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "netaudit"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["typer>=0.12", "pydantic>=2"]

[project.optional-dependencies]
dev = ["pytest", "ruff", "mypy", "pre-commit"]

[project.scripts]
netaudit = "netaudit.cli:app"
```

- `[build-system]`: pip builds the package with hatchling.
- `[project]`: name, version, minimum Python, runtime dependencies.
- `[project.optional-dependencies]`: dev-only extras, installed with `.[dev]`.
- `[project.scripts]`: creates the terminal command.
- TOML is a general format (Rust uses `Cargo.toml` too). Python standardized on `pyproject.toml` around 2021. Python 3.11+ parses it with `tomllib` (open in binary mode).

### 4. The entry point line

```
netaudit = "netaudit.cli:app"
   |            |     |   |
   |            |     |   +-- the variable `app` in that file
   |            |     +------ the module cli (src/netaudit/cli.py)
   |            +------------ the package netaudit
   +------------------------- the command name you type
```

Pattern: `command = "package.module:object"`. The left side is just a label you choose.

### 4b. `cli.py` (`src/netaudit/cli.py`)

```python
import typer

app = typer.Typer(help="Network config backup and compliance checker.")


@app.command()
def backup() -> None:
    """Collect device configs and store them."""
    typer.echo("backup: not implemented yet")


@app.command()
def check() -> None:
    """Run compliance rules against stored configs."""
    typer.echo("check: not implemented yet")
```

- `typer` is the library; `app` is one object created from it.
- `@app.command()` registers the function on `app`. The name before `.command()` picks the object (`@admin_app.command()` registers on `admin_app`).
- The function name is the default command name; `@app.command("pull")` sets it explicitly.
- Docstrings become `--help` text; `help=` on `Typer(...)` describes the whole app.
- `typer.echo()` is a library-level function; `command` is a method on `app`. `print()` also works.
- Stubs first: get the command structure working before real logic.

### 5. Install

```bash
pip install -e ".[dev]"
```

- `-e`: editable, links to `src/` instead of copying.
- `.`: the project in the current folder (pip reads `pyproject.toml`).
- `[dev]`: also install the dev extras.
- Quotes stop zsh from misreading the brackets.
- Pip installs hatchling, then dependencies, then creates the editable link and the `netaudit` launcher.
- Installing makes `import netaudit` work from anywhere and creates the command. `-e` is a development convenience, not essential.

### 6. Verify

```bash
netaudit --help
netaudit backup
netaudit check
```

## How Python finds `src/`

Nothing searches `src/` at runtime. The path is recorded at install time:

```
pyproject.toml -> hatchling finds src/netaudit/
               -> pip writes the path into a .pth file in site-packages
               -> Python reads the .pth at startup and adds it to sys.path
               -> `import netaudit` searches src/ and succeeds
```

```bash
ls .venv/lib/python*/site-packages | grep -i netaudit
cat .venv/lib/python*/site-packages/__editable__*netaudit*.pth
python -c "import sys; print('\n'.join(sys.path))"
```

- The `.pth` makes the whole `src/` folder searchable, so new files like `models.py` need no reinstall.

## What happens when you type `netaudit backup`

```
shell finds .venv/bin/netaudit (on PATH while the venv is active)
  -> script runs: from netaudit.cli import app
  -> Python finds src/netaudit/cli.py via sys.path
  -> sys.exit(app()) hands control to Typer
  -> Typer runs backup()
```

The launcher (`cat .venv/bin/netaudit`) was generated by pip from `[project.scripts]`:

```python
#!/home/peyton/Workspace/code/netaudit/.venv/bin/python3
# -*- coding: utf-8 -*-
import re
import sys
from netaudit.cli import app
if __name__ == '__main__':
    sys.argv[0] = re.sub(r'(-script\.pyw|\.exe)?$', '', sys.argv[0])
    sys.exit(app())
```

- The shebang runs it with the `.venv` Python.
- `from netaudit.cli import app` is the entry point string rewritten as an import.
- `sys.exit(app())` runs Typer and exits with its status code.
- The command disappears when you deactivate the venv because `.venv/bin` leaves `PATH`.

## Bug we hit

```
ModuleNotFoundError: No module named 'netaudit.cli'
```

- The error named `netaudit.cli`, not `netaudit`: the package was found, the `cli` module wasn't.
- Cause: `cli.py` was saved outside `src/netaudit/`.
- Fix: `mv cli.py src/netaudit/cli.py`. No reinstall, because the install is editable.
- Check with `ls src/netaudit` for wrong folder, name, or extension.

## Git

- Run `git status` before `git add -A` to catch unwanted files.
- Commit messages: short, imperative ("Add backup command"). Ours: `Initial package skeleton with CLI stubs`.

## Quick reference

| I want to... | Command |
|---|---|
| Activate the environment | `source .venv/bin/activate` |
| Install for development | `pip install -e ".[dev]"` |
| See commands | `netaudit --help` |
| Run a command | `netaudit backup` |
| Find where a command lives | `which netaudit` |
| See Python's search path | `python -c "import sys; print('\n'.join(sys.path))"` |
