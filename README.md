# Playwright Test Automation Framework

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

## Architecture

The framework is divided into configuration, orchestration, testing and automation layers. Each component has a clear responsibility, from loading execution settings and coordinating pytest runs to managing browser interactions through Playwright and Page Objects.

```mermaid
flowchart TB
    User["User / CLI Arguments"]

    subgraph Configuration["Configuration Layer"]
        RunConfig["config/runs/default.toml"]
        EnvConfig["config/environments.toml"]
        Loader["ConfigLoader"]
        RunConfig --> Loader
        EnvConfig --> Loader
    end

    subgraph Orchestration["Execution Orchestration"]
        CLI["CLI<br/>automation"]
        Preflight["Preflight Execution"]
        MainRun["Main Test Execution"]
        CLI --> Preflight
        Preflight -->|Passed| MainRun
    end

    subgraph Testing["Test Layer — pytest"]
        PreflightTest["test_preflight.py"]
        LoginTest["test_login.py"]
        Fixtures["conftest.py<br/>Shared Fixtures"]
        TestData["JSON Test Data<br/>Login Scenarios & Expected Messages"]
    end

    subgraph Automation["Automation Layer"]
        HomePage["HomePage"]
        LoginPage["LoginPage"]
        PW["Playwright API<br/>Page"]
    end

    Browser["Browser<br/>Chromium"]
    SUT["Harbourfield Bank<br/>System Under Test"]
    Results["Test Results / Exit Code"]

    User --> CLI
    CLI --> Loader
    Loader -->|pytest arguments| CLI

    Preflight --> PreflightTest
    MainRun --> LoginTest

    Fixtures -.->|Shared resources| PreflightTest
    Fixtures -.->|Expected messages| LoginTest
    TestData --> LoginTest

    LoginTest --> HomePage
    LoginTest --> LoginPage
    HomePage --> PW
    LoginPage --> PW

    PreflightTest --> PW
    PW --> Browser
    Browser --> SUT

    PreflightTest --> Results
    LoginTest --> Results
    Results --> CLI
```

## Execution Flow

The CLI loads and validates the configuration, then runs a preflight check against the target application. If successful, the main test suite executes using JSON test data, shared fixtures and Page Objects. Pytest collects the results and returns the execution status to the CLI.

```mermaid
sequenceDiagram
    actor User
    participant CLI
    participant Config as ConfigLoader
    participant Files as TOML Config
    participant Pytest
    participant Fixtures as pytest-playwright
    participant Test as Test Modules
    participant PO as Page Objects
    participant PW as Playwright
    participant SUT as Harbourfield Bank

    User->>CLI: Run with profile and environment
    CLI->>Config: load(run_config, environment)
    Config->>Files: Read run profile and environment
    Files-->>Config: Execution settings and base URL
    Config->>Config: Validate settings and build pytest arguments
    Config-->>CLI: Preflight and main test arguments

    CLI->>Pytest: Execute preflight
    Pytest->>Fixtures: Request browser page
    Fixtures-->>Pytest: Provide Page fixture
    Pytest->>Test: Run preflight test
    Test->>PW: Navigate to base URL
    PW->>SUT: Open application
    SUT-->>PW: Return application page
    Test->>PW: Verify title and homepage content
    PW-->>Pytest: Assertion results

    alt Preflight failed
        Pytest-->>CLI: Failure exit code
        CLI-->>User: Abort main test execution
    else Preflight passed
        Pytest-->>CLI: Success exit code
        CLI->>Pytest: Execute main test suite
        Pytest->>Test: Collect and run login tests
        Test->>Test: Load JSON scenarios
        Test->>Fixtures: Request expected messages
        Fixtures-->>Test: Provide expected messages

        loop Each login scenario
            Pytest->>Fixtures: Request browser page
            Fixtures-->>Test: Provide Page fixture
            Test->>PO: Perform login interaction
            PO->>PW: Fill fields and submit form
            PW->>SUT: Interact with application
            SUT-->>PW: Return application response
            PW-->>PO: Browser interaction result
            PO-->>Test: Complete interaction
            Test->>PW: Assert expected behaviour
        end

        Pytest-->>CLI: Test results and exit code
        CLI-->>User: Report execution outcome
    end
```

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

## Unit Tests

The framework includes unit tests for validating its internal components independently of the target application. Currently, these tests focus on `ConfigLoader`, verifying that configuration files are loaded correctly, execution settings are translated into pytest arguments, and invalid configurations are handled appropriately.

Run the unit tests using:

```bash
uv run pytest tests/unit/ -v
```

## Environment Notes

- Python dependencies are managed through uv and locked for reproducibility.
- Playwright browser binaries are installed separately and stored outside the repository.
- `.venv` is excluded from version control; `pyproject.toml` and `uv.lock` are committed.
- Additional browsers, Docker execution and CI setup will be documented as implemented.