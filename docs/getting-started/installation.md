---
description: "Install Python Task Manager and prepare a local development environment."
---

# Installation

## Requirements

- Python 3.11 or newer.
- A terminal: PowerShell, Command Prompt, macOS Terminal, or a Linux shell.
- Git, if you are cloning the repository.

The current CLI uses only the Python standard library. You do not need to install third-party packages.

## Get the source

Clone the repository:

```bash
git clone https://github.com/RajeswariPattaswamy/python-task-manager.git
cd python-task-manager
```

Alternatively, download the repository ZIP from GitHub and extract it.

## Create a virtual environment

A virtual environment is useful for isolating future development dependencies, even though the current application has no third-party runtime dependencies.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Windows Command Prompt

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## Verify Python

```bash
python --version
```

Confirm that the version is 3.11 or newer.

## Next step

Continue to the [quickstart](quickstart.md) to launch the task manager.
