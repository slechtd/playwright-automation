
import pytest
from automation.infrastructure.config_loader import (
    ConfigLoader,
    ConfigurationError,
)

def test_load_valid_configuration(tmp_path):

    """
    Verify that ConfigLoader successfully loads valid run and environment
    configurations and translates their settings into the expected pytest
    arguments.

    This ensures that execution settings, target environment URL and test
    selections are correctly interpreted and that separate argument lists
    are generated for preflight and main test execution.

    The test uses temporary TOML files to provide controlled input,
    independently of the framework's actual configuration files.
    """

    # Arrange
    config_dir = tmp_path / "config"
    runs_dir = config_dir / "runs"
    runs_dir.mkdir(parents=True)

    (runs_dir / "default.toml").write_text(
        """
        [execution]
        browser = "chromium"
        headed = true
        slow_motion_ms = 500
        workers = 1

        [tests]
        preflight = "tests/test_preflight.py"
        include = ["tests/test_login.py"]
        """
    )

    (config_dir / "environments.toml").write_text(
        """
        [development]
        url = "https://example.com/"
        """
    )

    loader = ConfigLoader(config_dir=config_dir)

    # Act
    preflight_args, test_args = loader.load("default.toml", "development")

    # Assert
    assert preflight_args == [
        "tests/test_preflight.py",
        "--base-url=https://example.com/",
        "--browser=chromium",
        "--slowmo=500",
        "--headed",
    ]

    assert test_args == [
        "tests/test_login.py",
        "--base-url=https://example.com/",
        "--browser=chromium",
        "--slowmo=500",
        "--headed",
    ]


def test_load_missing_run_config(tmp_path):

    """
    Verify that ConfigLoader raises ConfigurationError when the selected
    run configuration file does not exist.

    This ensures that missing configuration files are handled gracefully
    and reported through the framework's custom exception rather than
    exposing an underlying filesystem error.
    """

    # Arrange
    loader = ConfigLoader(config_dir=tmp_path)

    # Act & Assert
    with pytest.raises(ConfigurationError, match="Configuration file not found"):
        loader.load("nonexistent.toml", "development")


def test_load_unknown_environment(tmp_path):

    """
    Verify that ConfigLoader raises ConfigurationError when the selected
    environment is not defined in environments.toml.

    This ensures that the framework cannot proceed with an undefined
    target environment and reports the configuration problem explicitly.
    """

    # Arrange
    config_dir = tmp_path / "config"
    runs_dir = config_dir / "runs"
    runs_dir.mkdir(parents=True)

    (runs_dir / "default.toml").write_text(
        """
        [execution]
        browser = "chromium"
        headed = true
        slow_motion_ms = 500
        workers = 1

        [tests]
        preflight = "tests/test_preflight.py"
        include = ["tests/test_login.py"]
        """
    )

    (config_dir / "environments.toml").write_text(
        """
        [development]
        url = "https://example.com/"
        """
    )

    loader = ConfigLoader(config_dir=config_dir)

    # Act & Assert
    with pytest.raises(ConfigurationError, match="Missing or invalid configuration setting"):
        loader.load("default.toml", "production")


def test_load_unsupported_browser(tmp_path):
    
    """
    Verify that ConfigLoader raises ConfigurationError when the selected
    browser is not supported by the framework.

    This ensures that invalid browser selections are rejected during
    configuration loading, before pytest attempts browser execution.
    """

    # Arrange
    config_dir = tmp_path / "config"
    runs_dir = config_dir / "runs"
    runs_dir.mkdir(parents=True)

    (runs_dir / "default.toml").write_text(
        """
        [execution]
        browser = "safari"
        headed = true
        slow_motion_ms = 500
        workers = 1

        [tests]
        preflight = "tests/test_preflight.py"
        include = ["tests/test_login.py"]
        """
    )

    (config_dir / "environments.toml").write_text(
        """
        [development]
        url = "https://example.com/"
        """
    )

    loader = ConfigLoader(config_dir=config_dir)

    # Act & Assert
    with pytest.raises(ConfigurationError, match="Unsupported browser"):
        loader.load("default.toml", "development")


def test_load_missing_execution_setting(tmp_path):

    """
    Verify that ConfigLoader raises ConfigurationError when a required
    execution setting is missing from the run configuration.

    This ensures that incomplete configurations are rejected with a
    meaningful framework-level exception instead of exposing an
    underlying KeyError.
    """

    # Arrange
    config_dir = tmp_path / "config"
    runs_dir = config_dir / "runs"
    runs_dir.mkdir(parents=True)

    (runs_dir / "default.toml").write_text(
        """
        [execution]
        browser = "chromium"
        headed = true
        slow_motion_ms = 500

        [tests]
        preflight = "tests/test_preflight.py"
        include = ["tests/test_login.py"]
        """
    )

    (config_dir / "environments.toml").write_text(
        """
        [development]
        url = "https://example.com/"
        """
    )

    loader = ConfigLoader(config_dir=config_dir)

    # Act & Assert
    with pytest.raises(ConfigurationError):
        loader.load("default.toml", "development")