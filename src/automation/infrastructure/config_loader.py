
"""
Configuration loader for the Playwright automation framework.

Reads the selected run profile and target environment from TOML files,
validates their settings and translates them into pytest arguments.

Prepares two separate execution configurations:
- Pre-flight arguments for checking application availability.
- Main test arguments for executing the selected tests, including
  the configured parallelism.

Does not execute tests; execution is handled by the CLI entry point.
"""

from pathlib import Path
from urllib.parse import urlsplit
import tomllib


class ConfigurationError(ValueError):
    """Raised when framework configuration is invalid."""


class ConfigLoader:

    """
    Loads and prepares pytest execution arguments from framework configuration.
    Supports different run profiles and target environments without requiring
    changes to the framework's execution code.
    """

    SUPPORTED_BROWSERS = {"chromium", "chrome", "edge", "firefox"}

    def __init__(self, config_dir: Path | None = None):
        """Initialize the loader with the framework configuration directory."""
        project_root = Path(__file__).resolve().parents[3]
        self.config_dir = config_dir or project_root / "config"

    def load(
        self,
        run_config_name: str,
        environment_name: str,
    ) -> tuple[list[str], list[str]]:
        
        """
        Load, resolve and validate the selected run profile and environment.
        Returns separate pytest argument lists for pre-flight and main
        test execution.
        """
        
        run_config = self._read_toml(
            self.config_dir / "runs" / run_config_name
        )
        environments = self._read_toml(
            self.config_dir / "environments.toml"
        )

        try:
            execution = run_config["execution"]
            preflight = run_config["tests"]["preflight"]
            tests = run_config["tests"]["include"]
            base_url = environments[environment_name]["url"]

        except (KeyError, TypeError) as exc:
            raise ConfigurationError(
                f"Missing or invalid configuration setting: {exc}"
            ) from exc

        self._validate_settings(execution, preflight, tests, base_url)

        preflight_args = self._build_pytest_args(
            execution, [preflight], base_url, include_workers=False
        )

        test_args = self._build_pytest_args(
            execution, tests, base_url, include_workers=True
        )

        return preflight_args, test_args

    @staticmethod
    def _read_toml(path: Path) -> dict:
        """Read a TOML file and report missing or malformed configuration."""
        if not path.is_file():
            raise ConfigurationError(f"Configuration file not found: {path}")

        try:
            with path.open("rb") as file:
                return tomllib.load(file)
        except tomllib.TOMLDecodeError as exc:
            raise ConfigurationError(
                f"Invalid TOML file: {path.name}"
            ) from exc

    def _validate_settings(
        self,
        execution: dict,
        preflight: str,
        tests: list[str],
        base_url: str,
    ) -> None:
        """Validate environment, browser, execution settings and test selection."""

        required_settings = {
            "browser",
            "headed",
            "slow_motion_ms",
            "workers",
        }

        missing_settings = required_settings - execution.keys()

        if missing_settings:
            raise ConfigurationError(
                f"Missing required execution settings: {', '.join(sorted(missing_settings))}"
            )

        parsed_url = urlsplit(base_url)

        if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
            raise ConfigurationError("Invalid environment URL.")

        if execution["browser"] not in self.SUPPORTED_BROWSERS:
            raise ConfigurationError(
                f"Unsupported browser: {execution['browser']}"
            )

        if type(execution["headed"]) is not bool:
            raise ConfigurationError("'headed' must be true or false.")

        if type(execution["slow_motion_ms"]) is not int or execution["slow_motion_ms"] < 0:
            raise ConfigurationError("'slow_motion_ms' must be non-negative.")

        if type(execution["workers"]) is not int or execution["workers"] < 1:
            raise ConfigurationError("'workers' must be at least 1.")

        if not isinstance(preflight, str) or not preflight:
            raise ConfigurationError("A pre-flight test file must be specified.")

        if not isinstance(tests, list) or not tests:
            raise ConfigurationError("At least one test file must be specified.")

    @staticmethod
    def _build_pytest_args(
        execution: dict,
        tests: list[str],
        base_url: str,
        include_workers: bool,
    ) -> list[str]:
        """Translate execution settings and test selection into pytest arguments."""
        browser = execution["browser"]
        pytest_browser = (
            browser if browser in {"chromium", "firefox"} else "chromium"
        )

        args = [
            *tests,
            f"--base-url={base_url}",
            f"--browser={pytest_browser}",
            f"--slowmo={execution['slow_motion_ms']}",
        ]

        if browser in {"chrome", "edge"}:
            channel = "chrome" if browser == "chrome" else "msedge"
            args.append(f"--browser-channel={channel}")

        if execution["headed"]:
            args.append("--headed")

        if include_workers and execution["workers"] > 1:
            args.extend(["-n", str(execution["workers"])])

        return args
