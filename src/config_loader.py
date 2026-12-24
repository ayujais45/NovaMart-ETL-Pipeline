
import json
import os
from pathlib import Path


# Find the main project directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def load_config():
    """
    Load pipeline configuration from config.json.
    """

    config_path = PROJECT_ROOT / "config" / "config.json"

    with open(config_path, "r", encoding="utf-8") as file:
        config = json.load(file)

    # Read database password from environment variable
    config["database"]["password"] = os.getenv(
        "MYSQL_PASSWORD", ""
    )

    # Convert configured file paths into absolute paths
    for key, file_path in config["source_files"].items():
        config["source_files"][key] = str(
            PROJECT_ROOT / file_path
        )

    config["second_batch"] = str(
        PROJECT_ROOT / config["second_batch"]
    )

    for key, file_path in config["output_files"].items():
        config["output_files"][key] = str(
            PROJECT_ROOT / file_path
        )

    return config


if __name__ == "__main__":
    settings = load_config()

    print("Configuration loaded successfully!")
    print("Batch:", settings["batch_name"])
    print("Database:", settings["database"]["database"])
    print("Source files:")

    for name, path in settings["source_files"].items():
        print(f"{name}: {path}")
