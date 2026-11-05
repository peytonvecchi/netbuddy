# netaudit: Learning Notes

A reference for what we've built and learned so far.

## Project goal

Build `netaudit`, a network config backup and compliance checker, as a real Python application (not a script). It pulls configs from virtual Cisco IOU devices in GNS3, stores them in Git, and checks them against compliance rules.

**Roadmap:**
1. Backup + compliance (current phase)
2. Config generation with Jinja2
3. Source of truth with NetBox
4. Modern APIs (RESTCONF, gNMI; eAPI only applies to Arista). Needs an API-capable virtual platform, since IOU has none of these.
5. CI/CD with GitHub Actions

**Best practices we're following:** `src/` layout, `pyproject.toml`, a real CLI, separation of concerns, typed models (Pydantic), tests with mocked devices, config kept out of code, logging instead of `print`, linting and type checking.

---

## Our environment

| Item | Value |
|---|---|
| Host shell | Linux (prompt `peyton@PC`) |
| Project path | `/home/peyton/Workspace/code/netaudit` |
| Python | 3.11+ inside `.venv` |
| Lab | GNS3 with virtual Cisco IOU devices |
| Netmiko `device_type` | `cisco_ios` (SSH) |
| Config command | `show running-config` |

**Still to fill in:** node count, topology sketch, how the host reaches the nodes (management network), and where credentials will live.

**What the IOU/GNS3 lab means for the design:**
- **Device model needs a platform field.** Netmiko selects behavior by `device_type`, so every device record carries one (`cisco_ios` for IOU).
- **Collector:** SSH through Netmiko. Netmiko turns off paging for `cisco_ios` sessions, so `show running-config` returns the full config.
- **Rules are written against IOS syntax.** Examples: `ntp server ...`, `snmp-server community ...`, `ip ssh version 2`, `banner motd ...`.
- **Test fixtures are IOS configs.** Save real `show running-config` output from a lab node as `tests/fixtures/ios_running_config.txt`.
- **SSH is not on by default in IOS.** Each node needs a hostname, a domain name, an RSA key (`crypto key generate rsa`), a local user, and `transport input ssh` on the vty lines before Netmiko can connect.
- **Host-to-node reachability depends on GNS3 networking.** A cloud or NAT node (or the GNS3 VM's network) bridges your host to the lab. Confirm you can SSH to each node by hand before writing collector code.
- **Phase 4 caveat:** IOU does not support eAPI (Arista-only), RESTCONF, or gNMI. Reaching Phase 4 will need a different virtual platform (for example CSR1000v or Cat8000v) or a revised phase.

---

## Key vocabulary

| Term | Meaning |
|---|---|
| **Module** | A single `.py` file. `import collector` imports a module. |
| **Package** | A folder of modules with an `__init__.py`. Our whole app is a package. |
| **Virtual environment** | A private copy of Python plus its own installed packages, isolated per project. |
| **Entry point** | A command that runs a specific function/object in your package. |
| **Stub** | A placeholder function that exists but doesn't do real work yet. |
| **Editable install** | An install that links to your source instead of copying it. |
| **Decorator** | A `@something` line above a function that registers or modifies it. |
| **TOML** | A plain-text config format (Tom's Obvious, Minimal Language). |

---

## Step-by-step: what we did

### 1. Environment setup

```bash
mkdir netaudit && cd netaudit
git init
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
echo ".venv/" > .gitignore
git status
```

- `&&` runs the second command **only if the first succeeded**. A `;` or a new line runs it regardless.
- `git init` creates a hidden `.git/` folder that tracks history.
- `python3 -m venv .venv` creates the isolated environment.
- `source .venv/bin/activate` changes your `PATH` so `python` and `pip` point inside `.venv`. You'll see `(.venv)` in your prompt. Close the terminal and you must activate again.
- `.venv/` goes in `.gitignore` because it's regenerable and shouldn't be committed.

### 2. Folder structure

```bash
mkdir -p src/netaudit tests docs
touch src/netaudit/__init__.py
```

```
netaudit/
├── .gitignore
├── pyproject.toml
├── src/
│   └── netaudit/
│       ├── __init__.py
│       └── cli.py
├── tests/
└── docs/
```

- `netaudit/` (top level) is the **project root**. `src/netaudit/` is the **package**. Same name, different roles.
- `src/` holds shippable code. `tests/` and `docs/` sit **beside** it so users who install the package don't receive them.
- Tests living outside `src/` also means they must `import netaudit` like a real user, so a broken install gets caught by your own tests.
- `__init__.py` marks a folder as a regular package. (Modern Python can import folders without it, called namespace packages, but regular packages are the standard for applications.)

### 3. `pyproject.toml`

Lives in the **project root**, beside `src/`.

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

| Block | Purpose |
|---|---|
| `[build-system]` | Tells pip to use hatchling to build the package. |
| `[project]` | Name, version, minimum Python, and runtime dependencies. |
| `[project.optional-dependencies]` | Extras for developers only. Installed with `.[dev]`. |
| `[project.scripts]` | Creates a terminal command from a Python object. |

**Why the file exists:** it records what the project is called, what Python version it needs, what packages it depends on, and how to build it and expose a command. A teammate can run one install command instead of following manual instructions.

**TOML facts:**
- TOML is a general format, not Python-only (Rust uses `Cargo.toml`, for example).
- Python standardized on `pyproject.toml` around 2021. Older projects use `setup.py` or `setup.cfg`.
- Python 3.11+ can parse it with the built-in `tomllib` (open the file in binary mode: `open("pyproject.toml", "rb")`).
- Compared with JSON (no comments) and YAML (indentation gotchas), TOML is stricter and simpler, which suits rarely-changed config. We'll still use YAML later for inventory and rules.

### 4. The entry point line

```
netaudit = "netaudit.cli:app"
   |            |     |   |
   |            |     |   +-- the variable `app` inside that file
   |            |     +------ the module cli (src/netaudit/cli.py)
   |            +------------ the package netaudit (src/netaudit/)
   +------------------------- the command name you type in the terminal
```

- The left side (`netaudit`) is just a label you choose. Change it to `na` and the command becomes `na`.
- The quoted string follows the pattern `package.module:object`. The dot separates folders/files, the colon separates the file from the object inside it.

### 5. `cli.py`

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

- `typer` is the **library**. `app` is one **object** created from it.
- `@app.command()` registers the function below it as a command on `app`. The name before `.command()` decides which object gets the function (`@admin_app.command()` would register on `admin_app`).
- The function name becomes the command name by default. You can set it explicitly with `@app.command("pull")`.
- The docstring becomes the `--help` text. The `help=` string on `Typer(...)` becomes the app-level description.
- `typer.echo()` is a function at the library level (printing doesn't depend on a particular app). `command` is a method on `app` (registration does). `print()` also works for now. Later, output should go through one place (`reporting.py`).
- **Stubs first:** get the command structure working before any real logic exists.

### 6. Install

```bash
pip install -e ".[dev]"
```

| Part | Meaning |
|---|---|
| `pip install` | Install into the active virtual environment. |
| `-e` | Editable: link to `src/` instead of copying. Edits are live immediately. |
| `.` | The project in the current folder. Pip reads `pyproject.toml` there. |
| `[dev]` | Also install the `dev` optional group. |
| Quotes | Stop shells like zsh from misreading the square brackets. |

**What pip does, in order:**
1. Reads `pyproject.toml`.
2. Installs hatchling to build the package.
3. Installs typer, pydantic, and the dev tools.
4. Creates the editable link to `src/`.
5. Generates the `netaudit` launcher script.

**Why install at all?** Python can only import what it can find. Installing makes `import netaudit` work from anywhere, creates the `netaudit` command, and pulls in dependencies.

**Is `-e` essential?** No, it's a development convenience. Without it pip copies your code into `site-packages`, and edits require a reinstall. For a finished tool others install, plain `pip install .` is fine.

---

## How Python finds `src/` (the `.pth` mechanism)

Nothing searches `src/` at runtime. The path is recorded at install time.

```
pyproject.toml  ->  hatchling finds src/netaudit/
                ->  pip writes the path into a .pth file in site-packages
                ->  Python reads the .pth at startup, adds the path to sys.path
                ->  `import netaudit` searches src/ and succeeds
```

Inspect it yourself:

```bash
ls .venv/lib/python*/site-packages | grep -i netaudit
cat .venv/lib/python*/site-packages/__editable__*netaudit*.pth
python -c "import sys; print('\n'.join(sys.path))"
```

- The `.pth` file makes the whole `src/` folder searchable. It doesn't know about `netaudit.cli` specifically.
- That's why adding a new file like `src/netaudit/models.py` needs **no reinstall**.
- Some build backends use an import hook instead of a `.pth` path line. If `cat` shows something that isn't a plain path, that's why.

---

## What happens when you type `netaudit backup`

```
shell finds .venv/bin/netaudit  (on PATH while the venv is active)
  -> script runs: from netaudit.cli import app
  -> Python searches sys.path, which includes src/ (via the .pth file)
  -> finds src/netaudit/cli.py, loads it, gets the `app` object
  -> sys.exit(app()) hands control to Typer
  -> Typer reads "backup" from the command line, runs backup()
  -> prints "backup: not implemented yet"
```

**The generated launcher** (`cat .venv/bin/netaudit`):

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

- The shebang line runs the script with the `.venv` Python.
- `from netaudit.cli import app` is `"netaudit.cli:app"` rewritten as an import. Pip generated it. You wrote none of it.
- `sys.exit(app())` runs Typer and exits with its status code. **Exit codes will matter later** when CI needs to know whether a check passed or failed.
- The `sys.argv[0]` line only tidies the program name on Windows.
- The command disappears when you deactivate the venv because `.venv/bin` leaves your `PATH`.

---

## Debugging: the bug we hit

```
ModuleNotFoundError: No module named 'netaudit.cli'
```

**How to read it:** the error named `netaudit.cli`, not `netaudit`. So Python found the package but not the `cli` module inside it. The install and the command worked. The file just wasn't where Python expected.

**Cause:** `cli.py` was saved outside `src/netaudit/`.

**Fix:** move it (`mv cli.py src/netaudit/cli.py`). No reinstall needed, because the install is editable.

**Lesson:** read the error before asking. Check `ls src/netaudit` for wrong folder, wrong name, or wrong extension (`cli.py.txt`, `Cli.py`).

---

## Git notes

- Check `git status` before `git add -A`, so you notice unwanted files (like `.venv`) before they're staged.
- Commit messages: short, imperative, completing "This commit will...". Examples: `Add backup command`, `Fix import path`. Avoid `stuff` or `update`.
- First commit used: `Initial package skeleton with CLI stubs` ("Initial" = first commit, "package skeleton" = folders + `pyproject.toml` + `__init__.py`, "CLI stubs" = placeholder commands).

---

## Quick reference

| I want to... | Command |
|---|---|
| Activate the environment | `source .venv/bin/activate` |
| Install the project for development | `pip install -e ".[dev]"` |
| See available commands | `netaudit --help` |
| Run a command | `netaudit backup` |
| Check where a command lives | `which netaudit` |
| See Python's search path | `python -c "import sys; print('\n'.join(sys.path))"` |
| Check what Git sees | `git status` |

---

## Where we are and what's next

**Done:**
- Environment, project skeleton, `pyproject.toml`, installable package
- Working CLI with `backup` and `check` stubs
- Understanding of entry points, editable installs, and the `.pth` mechanism

**Next: Step 11, design `models.py`.**
The Pydantic objects every module shares. First question to answer: *what does the app need to know about a device before it can connect and pull its config?*
For our lab, think about: a name, a management address, a platform (`device_type`), a port, and where the username and password come from. Credentials should not be stored on the device model in plain text.

**Planned module layout (from the earlier design):**

```
src/netaudit/
├── cli.py          # thin: wires modules together
├── config.py       # loads inventory, credentials, settings
├── models.py       # Pydantic models (device, config, rule, result)
├── collectors/     # base.py (interface), ssh.py (implementation)
├── rules/          # engine.py, checks.py (never touch the network)
├── storage/        # git_store.py (commit only on change)
└── reporting.py    # terminal output, later JSON for CI
```

**Design principle to keep in mind:** the rules engine should only ever see a config as data. If collection is separated from everything else, Phase 4 can swap SSH for eAPI without touching the rules.

---

## Questions to revisit

- Where should credentials live instead of in the repo?
- What should `check` exit with when a rule fails? (Think about CI.)
- How will tests run on a machine with no lab? (Saved IOS configs in `tests/fixtures/`, with Netmiko mocked.)
- How does my host reach the GNS3 nodes, and will those management addresses stay the same after the project is reopened?
- Which platform will replace IOU when we reach Phase 4?
- Try the `tomllib` snippet on your own `pyproject.toml` and print `data["project"]["scripts"]`.
