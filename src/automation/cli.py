
"""
Command-line entry point for the Playwright automation framework.

Connects the framework's configuration and test execution components:
- Accepts the requested run profile and target environment.
- Uses ConfigLoader to resolve configuration and prepare pytest arguments.
- Executes a pre-flight check before starting the main test run.

The pre-flight check ensures the target application is available and behaving
as expected before potentially large test suites are executed.
"""

import argparse

import pytest

from automation.infrastructure.config_loader import (
    ConfigLoader,
    ConfigurationError,
)


def execute_tests(
    preflight_args: list[str],
    test_args: list[str],
) -> int:
    
    """
    Execute the pre-flight check before the main test suite.
    Aborts execution if the pre-flight check fails. Otherwise, starts
    the main test run and returns pytest's exit code.
    """

    preflight_result = pytest.main(preflight_args)

    if preflight_result != pytest.ExitCode.OK:
        print("\nPre-flight check failed. Aborting test execution.")
        return int(preflight_result)

    print("\nPre-flight check passed. Starting main test execution.\n")

    return int(pytest.main(test_args))


def main() -> int:

    """
    Parse CLI arguments, load execution configuration and start test execution.
    Configuration errors are reported before pytest is invoked.
    """

    parser = argparse.ArgumentParser(
        description="Run the test automation framework."
    )

    parser.add_argument(
        "--run-config",
        required=True,
        help="Run configuration filename.",
    )

    parser.add_argument(
        "--environment",
        required=True,
        help="Target environment defined in environments.toml.",
    )

    args = parser.parse_args()

    try:
        preflight_args, test_args = ConfigLoader().load(
            run_config_name=args.run_config,
            environment_name=args.environment,
        )
    except ConfigurationError as exc:
        parser.error(str(exc))

    return execute_tests(preflight_args, test_args)


if __name__ == "__main__":
    raise SystemExit(main())
