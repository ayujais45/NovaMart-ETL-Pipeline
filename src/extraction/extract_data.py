
import pandas as pd
from pathlib import Path


def extract_data(file_path):
    """
    Extract data from a CSV file and return a DataFrame.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Source file not found: {path}"
        )

    data = pd.read_csv(path)

    print(
        f"Extracted {len(data)} records from {path.name}"
    )

    return data


def extract_all_sources(config):
    """
    Extract all source datasets using config.json.
    """

    extracted_data = {}

    for source_name, file_path in config["source_files"].items():
        extracted_data[source_name] = extract_data(file_path)

    return extracted_data
