# Playwright Automation Framework

A modular, cross-browser web test automation framework built with Python, Playwright and pytest. Designed to demonstrate modern QA automation practices, from maintainable test architecture and reliable browser testing to CI/CD integration, cloud execution and test reporting. The project serves both as a practical automation solution and a hands-on exploration of building production-oriented test infrastructure.

The framework uses [Harbourfield Bank](https://github.com/slechtd/harbourfield-bank), a custom, frontend-only banking application, as its **System Under Test (SUT)**. This provides a controlled and predictable environment for developing, executing and demonstrating end-to-end browser automation tests.

# Development Environment

## Tech Stack

- **Playwright** – Browser automation.
- **Python 3.13** – Programming language and runtime.
- **uv** – Python version, virtual environment and dependency management.
- **Hatchling** – Package build backend.
- **Ruff** – Linting and formatting.
- **pytest** – Test discovery, execution and fixtures.

**Principles:** Isolated dependencies, reproducible environments and consistent tooling.

## Setup

**Prerequisites:** Git, Visual Studio Code (Python extension) and uv.

### Install uv

macOS / Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Clone the repository

```bash
git clone <repository-url>
cd playwright_automation
```

### Install Python, dependencies and Chromium

```bash
uv python install 3.13
uv sync
uv run playwright install chromium
```

### Configure VS Code

Select the project virtual environment as the Python interpreter:

- macOS / Linux: `.venv/bin/python`
- Windows: `.venv\Scripts\python.exe`

## Execution

Run the framework using the CLI:

```bash
uv run automation --run-config default.toml --environment development
```

- `--run-config`: Selects a test run config from `config/runs/`.
- `--environment`: Selects a target environment defined in `config/environments.toml`.

Run configs define execution settings and the test files to execute. Environment configurations define the target application URL.

## Environment Notes

- Python dependencies are managed through uv and locked for reproducibility.
- Playwright browser binaries are installed separately and stored outside the repository.
- `.venv` is excluded from version control; `pyproject.toml` and `uv.lock` are committed.
- Additional browsers, Docker execution and CI setup will be documented as implemented.